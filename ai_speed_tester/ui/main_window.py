import sys
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTableWidget, QTableWidgetItem, QPushButton, 
                             QHeaderView, QCheckBox, QTextEdit, QLabel, QMessageBox)
from PyQt5.QtCore import Qt
from core.database import SessionLocal
from core.models import AIModel, Platform, TestLog, AppConfig
from core.engine import TestWorker

# 导入管理弹窗和统计弹窗
from ui.widgets.platform_mgr import PlatformMgrDialog
from ui.widgets.model_mgr import ModelMgrDialog
from ui.widgets.log_list_view import ModelLogsDialog
from ui.widgets.chart_view import ChartDialog

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gemini Enterprise - AI 模型响应速度测试工具 ✨")
        self.resize(1200, 800)
        self.active_workers = {}  # 记录正在运行的线程 {model_id: worker}
        
        self.init_ui()
        self.load_settings()  # 启动时加载上次保存的 Role 和 Prompt
        self.load_models()    # 加载模型列表

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # --- 第一部分：公共参数配置 ---
        input_group = QVBoxLayout()
        input_group.addWidget(QLabel("<b>公共 Role (系统提示词):</b>"))
        self.role_input = QTextEdit()
        self.role_input.setMaximumHeight(80)
        input_group.addWidget(self.role_input)

        input_group.addWidget(QLabel("<b>公共 Prompt (测试输入):</b>"))
        self.prompt_input = QTextEdit()
        self.prompt_input.setMaximumHeight(120)
        input_group.addWidget(self.prompt_input)
        
        main_layout.addLayout(input_group)

        # --- 第二部分：操作工具栏 ---
        btn_layout = QHBoxLayout()
        
        self.btn_run = QPushButton("⚡ 执行勾选的模型")
        self.btn_run.setMinimumHeight(40)
        self.btn_run.setStyleSheet("background-color: #2ecc71; color: white; font-weight: bold; padding: 0 15px;")
        self.btn_run.clicked.connect(self.run_selected_tests)

        # --- 新增全选按钮 ---
        self.btn_select_all = QPushButton("全选")
        self.btn_select_all.setMinimumHeight(40)
        self.btn_select_all.setMinimumWidth(100)
        self.btn_select_all.clicked.connect(self.toggle_select_all)
        
        btn_layout.addWidget(self.btn_run)
        btn_layout.addWidget(self.btn_select_all) # 放在执行按钮旁边
        btn_layout.addStretch()
        
        self.btn_stats = QPushButton("📊 可视化统计对比")
        self.btn_stats.clicked.connect(self.show_statistics)
        self.btn_platform = QPushButton("🌐 平台管理")
        self.btn_platform.clicked.connect(self.open_platform_mgr)
        self.btn_model = QPushButton("🤖 模型管理")
        self.btn_model.clicked.connect(self.open_model_mgr)
        
        btn_layout.addWidget(self.btn_stats)
        btn_layout.addWidget(self.btn_platform)
        btn_layout.addWidget(self.btn_model)
        main_layout.addLayout(btn_layout)

        # --- 第三部分：模型列表表格 ---
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["选择", "模型名称", "所属平台", "执行总耗时", "操作"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        main_layout.addWidget(self.table)

        self.statusBar().showMessage("就绪")

    # --- 逻辑实现：全选/取消全选联动 ---
    def toggle_select_all(self):
        """处理全选按钮点击"""
        is_all_checked = self.btn_select_all.text() == "取消全选"
        target_state = Qt.Unchecked if is_all_checked else Qt.Checked
        
        for row in range(self.table.rowCount()):
            chk_widget = self.table.cellWidget(row, 0)
            if chk_widget:
                chk_box = chk_widget.findChild(QCheckBox)
                if chk_box:
                    chk_box.setCheckState(target_state)
        
        # 点击后同步更新按钮文字
        self.update_select_all_btn_text()

    def update_select_all_btn_text(self):
        """根据列表中 CheckBox 的勾选数量更新按钮文字"""
        total_rows = self.table.rowCount()
        if total_rows == 0:
            self.btn_select_all.setText("全选")
            return

        checked_count = 0
        for row in range(total_rows):
            chk_widget = self.table.cellWidget(row, 0)
            if chk_widget:
                chk_box = chk_widget.findChild(QCheckBox)
                if chk_box and chk_box.isChecked():
                    checked_count += 1
        
        if checked_count == total_rows:
            self.btn_select_all.setText("取消全选")
        else:
            self.btn_select_all.setText("全选")

    # --- 逻辑实现：基础功能 ---
    def load_settings(self):
        db = SessionLocal()
        try:
            config = db.query(AppConfig).first()
            if config:
                self.role_input.setPlainText(config.last_role or "")
                self.prompt_input.setPlainText(config.last_prompt or "")
        finally: db.close()

    def save_settings(self):
        db = SessionLocal()
        try:
            config = db.query(AppConfig).first()
            if not config:
                config = AppConfig()
                db.add(config)
            config.last_role = self.role_input.toPlainText()
            config.last_prompt = self.prompt_input.toPlainText()
            db.commit()
        finally: db.close()

    def load_models(self):
        self.table.setRowCount(0)
        db = SessionLocal()
        models = db.query(AIModel).all()
        for i, model in enumerate(models):
            self.table.insertRow(i)
            
            chk_widget = QWidget()
            chk_layout = QHBoxLayout(chk_widget)
            chk_box = QCheckBox()
            chk_box.setProperty("model_id", model.id)
            # 关键：当手动勾选时，触发按钮文字更新
            chk_box.stateChanged.connect(self.update_select_all_btn_text)
            
            chk_layout.addWidget(chk_box)
            chk_layout.setAlignment(Qt.AlignCenter)
            chk_layout.setContentsMargins(0,0,0,0)
            self.table.setCellWidget(i, 0, chk_widget)
            
            self.table.setItem(i, 1, QTableWidgetItem(model.name))
            self.table.setItem(i, 2, QTableWidgetItem(model.platform.name))
            time_str = f"{model.last_duration:.2f}s" if model.last_duration else "-"
            self.table.setItem(i, 3, QTableWidgetItem(time_str))
            
            log_btn = QPushButton("📋 查看结果")
            log_btn.clicked.connect(lambda _, m_id=model.id: self.open_log_history(m_id))
            self.table.setCellWidget(i, 4, log_btn)
        db.close()
        self.update_select_all_btn_text() # 加载完后再校对一遍按钮文字

    def run_selected_tests(self):
        self.save_settings()
        role = self.role_input.toPlainText()
        prompt = self.prompt_input.toPlainText()
        if not prompt:
            QMessageBox.warning(self, "提示", "请输入内容再测试")
            return

        for row in range(self.table.rowCount()):
            chk_widget = self.table.cellWidget(row, 0)
            chk_box = chk_widget.findChild(QCheckBox)
            if chk_box and chk_box.isChecked():
                model_id = chk_box.property("model_id")
                self.start_single_test(row, model_id, role, prompt)

    def start_single_test(self, row, model_id, role, prompt):
        self.table.setItem(row, 3, QTableWidgetItem("正在请求..."))
        worker = TestWorker(model_id, role, prompt)
        worker.ttft_received.connect(lambda m_id, val: self.on_ttft_update(row, val))
        worker.finished.connect(lambda m_id, res: self.on_test_finished(row, res))
        worker.error_occurred.connect(lambda m_id, err: self.on_test_error(row, err))
        self.active_workers[model_id] = worker
        worker.start()

    def on_ttft_update(self, row, ttft_val):
        self.table.setItem(row, 3, QTableWidgetItem(f"响应中({ttft_val:.2f}s)"))

    def on_test_finished(self, row, result):
        self.table.setItem(row, 3, QTableWidgetItem(f"{result['duration']:.2f}s"))

    def on_test_error(self, row, err_msg):
        self.table.setItem(row, 3, QTableWidgetItem(f"❌ 错误"))

    def open_log_history(self, model_id):
        dialog = ModelLogsDialog(model_id, self)
        dialog.exec_()
        self.load_models()

    def open_platform_mgr(self):
        dialog = PlatformMgrDialog(self)
        dialog.exec_()
        self.load_models()

    def open_model_mgr(self):
        dialog = ModelMgrDialog(self)
        dialog.exec_()
        self.load_models()

    def show_statistics(self):
        db = SessionLocal()
        models = db.query(AIModel).all()
        stats_data = []
        for m in models:
            if m.last_duration > 0:
                stats_data.append({'name': m.name, 'total': m.last_duration, 'ttft': m.logs[-1].ttft if m.logs else 0})
        db.close()
        if stats_data:
            dialog = ChartDialog(stats_data, self)
            dialog.exec_()
