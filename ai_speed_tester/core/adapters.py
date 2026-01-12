# core/adapters.py 完整代码
import json

class BaseAdapter:
    def __init__(self, platform_config):
        self.base_url = platform_config.base_url
        self.api_token = platform_config.api_token

    def get_headers(self):
        return {"Authorization": f"Bearer {self.api_token}", "Content-Type": "application/json"}

class OpenAIAdapter(BaseAdapter):
    def format_request(self, model_name, role, prompt, stream=True, supports_thinking=False, enable_thinking=False):
        payload = {
            "model": model_name,
            "messages": [{"role": "system", "content": role}, {"role": "user", "content": prompt}],
            "stream": stream
        }
        
        # --- 核心逻辑改进 ---
        # 只有当模型【支持】思考模式时，才入参 thinking 参数
        if supports_thinking:
            payload["thinking"] = {"type": "enabled" if enable_thinking else "disabled"}
            
        return payload

    def parse_stream_chunk(self, resp_json):
        choices = resp_json.get("choices", [])
        if choices:
            delta = choices[0].get("delta", {})
            return delta.get("content", "") or delta.get("reasoning_content", "")
        return ""

    def parse_full_response(self, resp_json):
        choices = resp_json.get("choices", [])
        if choices:
            msg = choices[0].get("message", {})
            return msg.get("content", "") or msg.get("reasoning_content", "")
        return ""

class DoubaoAdapter(BaseAdapter):
    def format_request(self, model_name, role, prompt, stream=True, **kwargs):
        return {
            "model": model_name, "stream": stream,
            "input": [{"role": "system", "content": [{"type": "input_text", "text": role}]},
                      {"role": "user", "content": [{"type": "input_text", "text": prompt}]}]
        }

    def parse_stream_chunk(self, resp_json):
        v_delta = resp_json.get("delta")
        if isinstance(v_delta, str): return v_delta
        if resp_json.get("type") == "response.output_text.done":
            return ("OVERWRITE", resp_json.get("text", ""))
        return ""

    def parse_full_response(self, resp_json):
        choices = resp_json.get("choices", [])
        if choices: return choices[0].get("message", {}).get("content", "")
        return resp_json.get("text", "")
