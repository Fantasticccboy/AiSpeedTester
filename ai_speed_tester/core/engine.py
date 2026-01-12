import time
import json
import httpx
from datetime import datetime
from PyQt5.QtCore import QThread, pyqtSignal
from core.database import SessionLocal
from core.models import AIModel, TestLog

class TestWorker(QThread):
    ttft_received = pyqtSignal(int, float)
    finished = pyqtSignal(int, dict)
    error_occurred = pyqtSignal(int, str)

    def __init__(self, model_id, role, prompt):
        super().__init__()
        self.model_id = model_id
        self.role = role
        self.prompt = prompt
        self.is_running = True

    def run(self):
        db = SessionLocal()
        start_datetime = datetime.now()
        start_perf = time.perf_counter()
        ttft, status_code, final_text, error_msg, payload = None, 0, "", None, {}

        try:
            model = db.query(AIModel).get(self.model_id)
            platform = model.platform
            from core.adapters import OpenAIAdapter, DoubaoAdapter
            adapter = DoubaoAdapter(platform) if platform.adapter_type == "doubao" else OpenAIAdapter(platform)
            
            # 默认这里可以改为动态读取是否开启 stream，目前根据你代码手动修改
            is_stream = True # 如果你手动在 Adapter 改了 False，这里也要对应
            payload = adapter.format_request(
                    model.name, self.role, self.prompt, 
                    stream=True, 
                    supports_thinking=model.supports_thinking, # 传入是否支持
                    enable_thinking=model.enable_thinking      # 传入是否开启
            )
            is_stream = payload.get("stream", True) # 自动识别 payload 里的设置
            
            headers = adapter.get_headers()

            print(f"\n[DEBUG] 开始请求: {model.name} | Stream: {is_stream}")

            with httpx.Client(timeout=60.0) as client:
                if is_stream:
                    # --- 流式处理逻辑 ---
                    with client.stream("POST", platform.base_url, json=payload, headers=headers) as response:
                        status_code = response.status_code
                        if status_code != 200: raise Exception(f"HTTP {status_code}: {response.read().decode()}")

                        for chunk in response.iter_lines():
                            if not self.is_running: break
                            line = chunk.decode('utf-8').strip() if isinstance(chunk, bytes) else chunk.strip()
                            if not line.startswith("data:"): continue
                            
                            json_str = line[5:].strip()
                            if json_str == "[DONE]": break
                            
                            try:
                                resp_json = json.loads(json_str)
                                result = adapter.parse_stream_chunk(resp_json)
                                if isinstance(result, tuple) and result[0] == "OVERWRITE":
                                    final_text = result[1]
                                elif result:
                                    if ttft is None:
                                        ttft = time.perf_counter() - start_perf
                                        self.ttft_received.emit(self.model_id, ttft)
                                    final_text += result
                            except: continue
                else:
                    # --- 非流式处理逻辑 ---
                    response = client.post(platform.base_url, json=payload, headers=headers)
                    status_code = response.status_code
                    print(f"[DEBUG] 非流式响应 RAW: {response.text}") # 打印原始日志
                    
                    if status_code != 200:
                        raise Exception(f"HTTP {status_code}: {response.text}")
                    
                    resp_json = response.json()
                    final_text = adapter.parse_full_response(resp_json)
                    # 非流式没有 TTFT，总耗时即是响应时间
                    ttft = time.perf_counter() - start_perf

            total_duration = time.perf_counter() - start_perf
            self._save_log_to_db(db, model, start_datetime, ttft, total_duration, status_code, final_text, error_msg, payload)
            self.finished.emit(self.model_id, {"duration": total_duration})

        except Exception as e:
            error_msg = str(e)
            print(f"[ERROR] 执行失败: {error_msg}")
            self._handle_error(db, error_msg, start_perf, start_datetime, status_code, final_text, payload)
        finally: db.close()

    def _save_log_to_db(self, db, model, start_dt, ttft, duration, code, text, error, payload):
        log = TestLog(model_id=model.id, start_time=start_dt, end_time=datetime.now(), ttft=ttft,
                      total_duration=duration, prompt_tokens=len(self.prompt), completion_tokens=len(text),
                      total_cost=(len(self.prompt)+len(text))/1000000.0 * float(model.price_per_m_tokens or 0),
                      request_payload=json.dumps(payload, ensure_ascii=False), response_text=text,
                      status_code=code, error_msg=error)
        db.add(log)
        model.last_duration = duration
        db.commit()

    def _handle_error(self, db, err_msg, start_perf, start_dt, code, text, payload):
        duration = time.perf_counter() - start_perf
        model = db.query(AIModel).get(self.model_id)
        if model:
            self._save_log_to_db(db, model, start_dt, None, duration, code, text, err_msg, payload)
        self.error_occurred.emit(self.model_id, err_msg)
