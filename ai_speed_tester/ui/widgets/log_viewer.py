import json
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QLabel, QPushButton, QHBoxLayout
from PyQt5.QtCore import Qt

class LogViewDialog(QDialog):
    def __init__(self, log_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("测试响应详情")
        self.resize(700, 600)
        self.log_data = log_data
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # 1. 安全格式化数值 (处理 None 情况)
        ttft_val = self.log_data.ttft
        ttft_str = f"{ttft_val:.3f}s" if ttft_val is not None else "N/A"
        
        duration_val = self.log_data.total_duration
        duration_str = f"{duration_val:.3f}s" if duration_val is not None else "N/A"
        
        cost_val = self.log_data.total_cost
        cost_str = f"¥{cost_val:.5f}" if cost_val is not None else "¥0.00000"

        # 2. 顶部状态信息
        status_color = "green" if self.log_data.status_code == 200 else "red"
        info_label = QLabel(
            f"<div style='line-height:150%'>"
            f"<b>状态码:</b> <span style='color:{status_color}'>{self.log_data.status_code}</span><br>"
            f"<b>首字耗时 (TTFT):</b> {ttft_str} | <b>总耗时:</b> {duration_str}<br>"
            f"<b>Token 消耗:</b> {self.log_data.prompt_tokens + self.log_data.completion_tokens} ({cost_str})"
            f"</div>"
        )
        layout.addWidget(info_label)

        # 3. 错误信息展示 (如果有)
        if self.log_data.error_msg:
            err_label = QLabel("<b>错误详情:</b>")
            layout.addWidget(err_label)
            self.error_display = QTextEdit()
            self.error_display.setReadOnly(True)
            self.error_display.setPlainText(self.log_data.error_msg)
            self.error_display.setStyleSheet("color: red; background-color: #fff0f0;")
            self.error_display.setMaximumHeight(100)
            layout.addWidget(self.error_display)

        # 4. 请求 Payload 展示
        layout.addWidget(QLabel("<b>请求参数 (Payload):</b>"))
        self.payload_display = QTextEdit()
        self.payload_display.setReadOnly(True)
        try:
            # 尝试美化 JSON
            parsed_payload = json.loads(self.log_data.request_payload)
            self.payload_display.setPlainText(json.dumps(parsed_payload, indent=4, ensure_ascii=False))
        except:
            self.payload_display.setPlainText(self.log_data.request_payload or "无参数")
        self.payload_display.setMaximumHeight(150)
        layout.addWidget(self.payload_display)

        # 5. 响应内容展示
        layout.addWidget(QLabel("<b>响应内容 (Response Text):</b>"))
        self.text_display = QTextEdit()
        self.text_display.setReadOnly(True)
        self.text_display.setPlainText(self.log_data.response_text or "（无响应内容）")
        layout.addWidget(self.text_display)

        # 关闭按钮
        self.btn_close = QPushButton("关闭")
        self.btn_close.clicked.connect(self.accept)
        layout.addWidget(self.btn_close)
