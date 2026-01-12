import sys
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem, 
                             QPushButton, QHBoxLayout, QHeaderView, QMessageBox, 
                             QLineEdit, QFormLayout, QComboBox)
from PyQt5.QtCore import Qt
from core.database import SessionLocal
from core.models import Platform

class PlatformEditDialog(QDialog):
    """
    添加/编辑平台的表单弹窗
    """
    def __init__(self, platform_obj=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("配置 AI 平台")
        self.setMinimumWidth(450)
        self.platform_obj = platform_obj  # 如果传入了对象，说明是修改模式
        self.init_ui()
        
        # 如果是修改模式，回填已有数据
        if self.platform_obj:
            self.load_platform_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()

        # 1. 平台名称
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("例如: HuggingFace")
        form_layout.addRow("平台名称:", self.name_input)

        # 2. 接口地址
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("例如: https://router.huggingface.co/v1/chat/completions")
        form_layout.addRow("接口地址 (Base URL):", self.url_input)

        # 3. API Token
        self.token_input = QLineEdit()
        self.token_input.setPlaceholderText("请输入 API Token")
        form_layout.addRow("API Token:", self.token_input)

        # 4. 适配器类型 (下拉框实现)
        self.adapter_combo = QComboBox()
        # 第一个参数是显示名，第二个参数是存入数据库的值
        self.adapter_combo.addItem("OpenAI 兼容 (openai)", "openai")
        self.adapter_combo.addItem("豆包 (doubao)", "doubao")
        form_layout.addRow("适配器类型:", self.adapter_combo)

        layout.addLayout(form_layout)

        # 底部按钮
        btns = QHBoxLayout()
        self.btn_save = QPushButton("保存")
        self.btn_save.clicked.connect(self.accept)
        self.btn_cancel = QPushButton("取消")
        self.btn_cancel.clicked.connect(self.reject)
        btns.addWidget(self.btn_save)
        btns.addWidget(self.btn_cancel)
        layout.addLayout(btns)

    def load_platform_data(self):
        """编辑模式下：将数据库数据填入输入框"""
        self.name_input.setText(self.platform_obj.name)
        self.url_input.setText(self.platform_obj.base_url)
        self.token_input.setText(self.platform_obj.api_token)
        
        # 设置下拉框选中项
        index = self.adapter_combo.findData(self.platform_obj.adapter_type)
        if index >= 0:
            self.adapter_combo.setCurrentIndex(index)

    def get_data(self):
        """获取弹窗中填写的数据"""
        return {
            "name": self.name_input.text().strip(),
            "base_url": self.url_input.text().strip(),
            "api_token": self.token_input.text().strip(),
            "adapter_type": self.adapter_combo.currentData()
        }

class PlatformMgrDialog(QDialog):
    """
    平台管理主界面
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("平台配置管理")
        self.resize(850, 450)
        self.init_ui()
        self.load_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 操作按钮栏
        btn_layout = QHBoxLayout()
        self.btn_add = QPushButton("➕ 添加新平台")
        self.btn_add.clicked.connect(self.add_platform)
        
        self.btn_edit = QPushButton("📝 修改选中")
        self.btn_edit.clicked.connect(self.edit_platform)
        
        self.btn_del = QPushButton("❌ 删除选中")
        self.btn_del.clicked.connect(self.delete_platform)
        
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_edit)
        btn_layout.addWidget(self.btn_del)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # 数据展示表格
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["平台名称", "访问地址 (Base URL)", "API Token", "适配器类型"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows) # 整行选择
        self.table.setEditTriggers(QTableWidget.NoEditTriggers) # 禁止双击直接编辑单元格内容
        self.table.doubleClicked.connect(self.edit_platform)     # 双击某行打开修改弹窗
        layout.addWidget(self.table)

    def load_data(self):
        """刷新数据库数据到表格"""
        self.table.setRowCount(0)
        db = SessionLocal()
        try:
            platforms = db.query(Platform).all()
            for i, p in enumerate(platforms):
                self.table.insertRow(i)
                
                # 创建名称 Item 并绑定 ID 数据
                name_item = QTableWidgetItem(p.name)
                name_item.setData(Qt.UserRole, p.id) # 核心：绑定 ID 方便后续增删改
                
                # 填充各列
                self.table.setItem(i, 0, name_item)
                self.table.setItem(i, 1, QTableWidgetItem(p.base_url))
                
                # Token 掩码显示（显示前5位和后5位）
                token_show = p.api_token
                if token_show and len(token_show) > 10:
                    token_show = f"{token_show[:5]}...{token_show[-5:]}"
                self.table.setItem(i, 2, QTableWidgetItem(token_show))
                
                self.table.setItem(i, 3, QTableWidgetItem(p.adapter_type))
        finally:
            db.close()

    def add_platform(self):
        """新增平台"""
        edit_dialog = PlatformEditDialog(parent=self)
        if edit_dialog.exec_() == QDialog.Accepted:
            data = edit_dialog.get_data()
            self._save_to_db(data)

    def edit_platform(self):
        """修改平台"""
        curr_row = self.table.currentRow()
        if curr_row < 0:
            QMessageBox.information(self, "提示", "请先选择要修改的平台")
            return
        
        # 从表格第一列获取绑定的 ID
        p_id = self.table.item(curr_row, 0).data(Qt.UserRole)
        
        db = SessionLocal()
        p_obj = db.query(Platform).get(p_id)
        if p_obj:
            edit_dialog = PlatformEditDialog(platform_obj=p_obj, parent=self)
            if edit_dialog.exec_() == QDialog.Accepted:
                data = edit_dialog.get_data()
                self._save_to_db(data, p_id)
        db.close()

    def delete_platform(self):
        """删除平台"""
        curr_row = self.table.currentRow()
        if curr_row < 0:
            QMessageBox.information(self, "提示", "请先选择要删除的行")
            return
        
        p_id = self.table.item(curr_row, 0).data(Qt.UserRole)
        confirm = QMessageBox.question(self, "确认删除", 
                                      "删除该平台将同步删除该平台下的所有模型和测试日志，确定吗？", 
                                      QMessageBox.Yes | QMessageBox.No)
        
        if confirm == QMessageBox.Yes:
            db = SessionLocal()
            try:
                p = db.query(Platform).get(p_id)
                if p:
                    db.delete(p)
                    db.commit()
            except Exception as e:
                QMessageBox.critical(self, "删除失败", f"数据库错误: {str(e)}")
            finally:
                db.close()
                self.load_data()

    def _save_to_db(self, data, p_id=None):
        """内部保存/更新数据库逻辑"""
        if not data["name"] or not data["base_url"]:
            QMessageBox.warning(self, "错误", "平台名称和地址不能为空")
            return

        db = SessionLocal()
        try:
            if p_id:
                # 更新模式
                p = db.query(Platform).get(p_id)
                p.name = data["name"]
                p.base_url = data["base_url"]
                p.api_token = data["api_token"]
                p.adapter_type = data["adapter_type"]
            else:
                # 新增模式
                new_p = Platform(**data)
                db.add(new_p)
            db.commit()
        except Exception as e:
            db.rollback()
            QMessageBox.critical(self, "保存失败", str(e))
        finally:
            db.close()
            self.load_data()
