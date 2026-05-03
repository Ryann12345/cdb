import sys
import os

script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

try:
    import PySide6
    pyside6_dir = os.path.dirname(PySide6.__file__)
    qt_plugins_path = os.path.join(pyside6_dir, 'plugins')
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = os.path.join(qt_plugins_path, 'platforms')
    os.environ['QT_PLUGIN_PATH'] = qt_plugins_path
except ImportError:
    pass

try:
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QFont
    from ui.main_window import MainWindow
    from database.db_manager import DatabaseManager
except ImportError as e:
    print(f"导入错误: {e}")
    print("请确保已安装 PySide6: pip install PySide6")
    sys.exit(1)


def main():
    app = QApplication(sys.argv)
    
    app.setStyle('Fusion')
    
    font = QFont("Microsoft YaHei", 9)
    app.setFont(font)
    
    db_manager = DatabaseManager()
    
    window = MainWindow(db_manager)
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
