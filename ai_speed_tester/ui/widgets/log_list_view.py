from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QHBoxLayout, QLabel
from PyQt5.QtCore import Qt
from core.database import SessionLocal
from core.models import TestLog, AIModel

class ModelLogsDialog(QDialog):
    def __init__(self, model_id, parent=None):
        super().__init__(parent)
        self.model_id = model_id
        db = SessionLocal()
        self.model_name = db.query(AIModel).get(model_id).name
        db.close()
        
        self.setWindowTitle(f"历史执行日志 - {self.model_name}")
        self.resize(900, 550)
        self.init_ui()
        self.load_logs()

    def init_ui(self):
        layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["执行时间", "耗时", "状态", "计费", "操作"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

    def load_logs(self):
        self.table.setRowCount(0)
        db = SessionLocal()
        logs = db.query(TestLog).filter(TestLog.model_id == self.model_id).order_by(TestLog.start_time.desc()).all()
        for i, log in enumerate(logs):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(log.start_time.strftime("%m-%d %H:%M:%S")))
            self.table.setItem(i, 1, QTableWidgetItem(f"{log.total_duration:.2f}s"))
            
            status_item = QTableWidgetItem("成功" if log.status_code == 200 else "失败")
            if log.status_code != 200: status_item.setForeground(Qt.red)
            self.table.setItem(i, 2, status_item)
            
            self.table.setItem(i, 3, QTableWidgetItem(f"¥{log.total_cost:.5f}"))
            
            # 操作按钮
            btn_detail = QPushButton("🔍 查看详情")
            btn_detail.clicked.connect(lambda _, l=log: self.open_detail(l))
            self.table.setCellWidget(i, 4, btn_detail)
        db.close()

    def open_detail(self, log_data):
        from ui.widgets.log_viewer import LogViewDialog
        dialog = LogViewDialog(log_data, self)
        dialog.exec_()
