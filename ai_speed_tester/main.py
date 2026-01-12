import sys
from PyQt5.QtWidgets import QApplication
from ui.main_window import MainWindow
from core.database import init_db
import PyQt5


if __name__ == "__main__":
    # 1. 初始化数据库
    init_db()
    
    # 2. 启动应用
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
