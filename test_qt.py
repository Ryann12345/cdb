import sys
import os

try:
    import PySide6
    pyside6_dir = os.path.dirname(PySide6.__file__)
    qt_plugins_path = os.path.join(pyside6_dir, 'plugins')
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = os.path.join(qt_plugins_path, 'platforms')
    os.environ['QT_PLUGIN_PATH'] = qt_plugins_path
    print(f"设置 Qt 插件路径: {qt_plugins_path}")
except ImportError:
    pass

from PySide6.QtWidgets import QApplication, QMainWindow, QLabel, QPushButton, QVBoxLayout, QWidget
from PySide6.QtGui import QFont

class TestWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Qt 测试")
        self.setMinimumSize(400, 300)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        
        label = QLabel("Qt 测试成功！")
        label.setFont(QFont("Microsoft YaHei", 16))
        layout.addWidget(label)
        
        btn = QPushButton("点击测试")
        btn.clicked.connect(self.on_click)
        layout.addWidget(btn)
        
        self.status_label = QLabel("就绪")
        layout.addWidget(self.status_label)
    
    def on_click(self):
        self.status_label.setText("按钮被点击了！")
        print("按钮点击事件触发成功")

if __name__ == '__main__':
    print("PySide6 版本:", end=" ")
    try:
        from PySide6 import __version__
        print(__version__)
    except ImportError:
        print("未知")
    
    print("Qt 平台插件路径测试...")
    app = QApplication(sys.argv)
    print("QApplication 创建成功")
    
    window = TestWindow()
    window.show()
    print("窗口显示成功")
    
    sys.exit(app.exec())
