# ui/widgets/model_mgr.py 完整代码
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QPushButton, QHeaderView, 
                             QMessageBox, QComboBox, QLineEdit, QFormLayout, QDoubleSpinBox, QCheckBox)
from PyQt5.QtCore import Qt
from core.database import SessionLocal
from core.models import AIModel, Platform

class ModelEditDialog(QDialog):
    def __init__(self, model_obj=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("编辑模型配置")
        self.setMinimumWidth(450)
        self.model_obj = model_obj
        self.init_ui()
        if self.model_obj: self.load_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()

        self.name_input = QLineEdit()
        form_layout.addRow("模型名称:", self.name_input)

        self.platform_combo = QComboBox()
        self.load_platforms()
        form_layout.addRow("所属平台:", self.platform_combo)

        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 9999.99)
        self.price_input.setDecimals(4)
        form_layout.addRow("百万Token单价:", self.price_input)
        
        # --- 联动逻辑开始 ---
        self.support_thinking_chk = QCheckBox("支持思考模式 (硬件层面)")
        self.enable_thinking_chk = QCheckBox("执行时开启思考模式")
        
        # 初始状态下，“开启”勾选框不可用
        self.enable_thinking_chk.setEnabled(False)
        
        # 绑定点击事件：只有选中支持，才能点击开启
        self.support_thinking_chk.stateChanged.connect(self.on_support_changed)
        
        form_layout.addRow("功能支持:", self.support_thinking_chk)
        form_layout.addRow("选项配置:", self.enable_thinking_chk)

        layout.addLayout(form_layout)
        btns = QHBoxLayout()
        self.save_btn = QPushButton("保存")
        self.save_btn.clicked.connect(self.accept)
        btns.addWidget(self.save_btn)
        layout.addLayout(btns)

    def on_support_changed(self, state):
        """联动：不支持则强制关闭并禁用'开启'按钮"""
        is_supported = state == Qt.Checked
        self.enable_thinking_chk.setEnabled(is_supported)
        if not is_supported:
            self.enable_thinking_chk.setChecked(False)

    def load_platforms(self):
        db = SessionLocal()
        for p in db.query(Platform).all():
            self.platform_combo.addItem(p.name, p.id)
        db.close()

    def load_data(self):
        self.name_input.setText(self.model_obj.name)
        self.price_input.setValue(self.model_obj.price_per_m_tokens or 0)
        self.support_thinking_chk.setChecked(self.model_obj.supports_thinking or False)
        self.enable_thinking_chk.setChecked(self.model_obj.enable_thinking or False)
        # 顺便触发表单联动状态
        self.enable_thinking_chk.setEnabled(self.model_obj.supports_thinking or False)
        
        idx = self.platform_combo.findData(self.model_obj.platform_id)
        if idx >= 0: self.platform_combo.setCurrentIndex(idx)

    def get_raw_data(self):
        return {
            "name": self.name_input.text(),
            "platform_id": self.platform_combo.currentData(),
            "price": self.price_input.value(),
            "supports": self.support_thinking_chk.isChecked(),
            "enable": self.enable_thinking_chk.isChecked()
        }

class ModelMgrDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("AI 模型管理")
        self.resize(900, 500)
        self.init_ui()
        self.load_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("➕ 添加模型")
        self.btn_add.clicked.connect(self.add_model)
        self.btn_edit = QPushButton("📝 修改选中")
        self.btn_edit.clicked.connect(self.edit_model)
        self.btn_del = QPushButton("❌ 删除选中")
        self.btn_del.clicked.connect(self.delete_model)
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_del)
        layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "模型名称", "平台", "单价", "支持思考", "开启思考"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)

    def load_data(self):
        self.table.setRowCount(0)
        db = SessionLocal()
        for i, m in enumerate(db.query(AIModel).all()):
            self.table.insertRow(i)
            it = QTableWidgetItem(str(m.id)); it.setData(Qt.UserRole, m.id)
            self.table.setItem(i, 0, it)
            self.table.setItem(i, 1, QTableWidgetItem(m.name))
            self.table.setItem(i, 2, QTableWidgetItem(m.platform.name if m.platform else ""))
            self.table.setItem(i, 3, QTableWidgetItem(f"¥{m.price_per_m_tokens:.4f}"))
            self.table.setItem(i, 4, QTableWidgetItem("✅ 是" if m.supports_thinking else "❌ 否"))
            self.table.setItem(i, 5, QTableWidgetItem("开启" if m.enable_thinking else "关闭"))
        db.close()

    def add_model(self):
        dlg = ModelEditDialog(parent=self)
        if dlg.exec_() == QDialog.Accepted:
            self._save(dlg.get_raw_data())

    def edit_model(self):
        row = self.table.currentRow()
        if row < 0: return
        mid = self.table.item(row, 0).data(Qt.UserRole)
        db = SessionLocal()
        m = db.query(AIModel).get(mid)
        dlg = ModelEditDialog(model_obj=m, parent=self)
        if dlg.exec_() == QDialog.Accepted:
            self._save(dlg.get_raw_data(), mid)
        db.close()

    def _save(self, data, mid=None):
        db = SessionLocal()
        if mid:
            m = db.query(AIModel).get(mid)
            m.name, m.platform_id = data["name"], data["platform_id"]
            m.price_per_m_tokens = data["price"]
            m.supports_thinking, m.enable_thinking = data["supports"], data["enable"]
        else:
            db.add(AIModel(name=data["name"], platform_id=data["platform_id"], 
                           price_per_m_tokens=data["price"], 
                           supports_thinking=data["supports"], 
                           enable_thinking=data["enable"]))
        db.commit()
        db.close()
        self.load_data()

    def delete_model(self):
        row = self.table.currentRow()
        if row < 0: return
        mid = self.table.item(row, 0).data(Qt.UserRole)
        db = SessionLocal()
        db.delete(db.query(AIModel).get(mid)); db.commit(); db.close()
        self.load_data()
