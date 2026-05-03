GLOBAL_STYLE = """
QMainWindow {
    background-color: #f0f2f5;
}

QWidget {
    font-family: "Microsoft YaHei", "Segoe UI", Arial, sans-serif;
    font-size: 13px;
    color: #333333;
}

QGroupBox {
    background-color: #ffffff;
    border: 1px solid #e0e0e0;
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 10px;
    font-weight: bold;
    color: #1976D2;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 15px;
    top: 0px;
    padding: 0 8px;
    background-color: #ffffff;
}

QPushButton {
    background-color: #1976D2;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 8px 16px;
    font-weight: bold;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #1565C0;
}

QPushButton:pressed {
    background-color: #0D47A1;
}

QPushButton:disabled {
    background-color: #BDBDBD;
    color: #757575;
}

QPushButton[class="success"] {
    background-color: #4CAF50;
}

QPushButton[class="success"]:hover {
    background-color: #388E3C;
}

QPushButton[class="warning"] {
    background-color: #FF9800;
}

QPushButton[class="warning"]:hover {
    background-color: #F57C00;
}

QPushButton[class="danger"] {
    background-color: #F44336;
}

QPushButton[class="danger"]:hover {
    background-color: #D32F2F;
}

QPushButton[class="secondary"] {
    background-color: #757575;
}

QPushButton[class="secondary"]:hover {
    background-color: #616161;
}

QComboBox {
    background-color: #ffffff;
    border: 1px solid #BDBDBD;
    border-radius: 4px;
    padding: 5px 10px;
    min-width: 150px;
}

QComboBox:hover {
    border: 1px solid #1976D2;
}

QComboBox::drop-down {
    border: none;
    width: 25px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #666666;
    margin-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    border: 1px solid #BDBDBD;
    selection-background-color: #E3F2FD;
    selection-color: #1976D2;
    outline: none;
}

QTableWidget {
    background-color: #ffffff;
    border: 1px solid #e0e0e0;
    border-radius: 4px;
    gridline-color: #e0e0e0;
    selection-background-color: #E3F2FD;
    selection-color: #333333;
}

QTableWidget::item {
    padding: 8px 5px;
    border-bottom: 1px solid #f0f0f0;
}

QTableWidget::item:selected {
    background-color: #E3F2FD;
}

QHeaderView::section {
    background-color: #1976D2;
    color: white;
    padding: 10px 5px;
    font-weight: bold;
    border: none;
    border-right: 1px solid #1565C0;
}

QHeaderView::section:last {
    border-right: none;
}

QTabWidget::pane {
    border: 1px solid #e0e0e0;
    border-radius: 4px;
    background-color: #ffffff;
}

QTabBar::tab {
    background-color: #E0E0E0;
    color: #666666;
    border: 1px solid #BDBDBD;
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    padding: 10px 25px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #1976D2;
    color: white;
    border: 1px solid #1976D2;
    border-bottom: none;
}

QTabBar::tab:hover:!selected {
    background-color: #BDBDBD;
}

QSplitter::handle {
    background-color: #e0e0e0;
}

QSplitter::handle:horizontal {
    width: 3px;
}

QScrollBar:vertical {
    border: none;
    background-color: #f5f5f5;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #BDBDBD;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9E9E9E;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    border: none;
    background-color: #f5f5f5;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #BDBDBD;
    border-radius: 5px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #9E9E9E;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QMenuBar {
    background-color: #1976D2;
    color: white;
    padding: 2px;
}

QMenuBar::item {
    background-color: transparent;
    padding: 8px 15px;
    border-radius: 4px;
}

QMenuBar::item:selected {
    background-color: #1565C0;
}

QMenu {
    background-color: #ffffff;
    border: 1px solid #e0e0e0;
    padding: 5px;
}

QMenu::item {
    padding: 8px 25px;
    border-radius: 4px;
}

QMenu::item:selected {
    background-color: #E3F2FD;
    color: #1976D2;
}

QMenu::item:disabled {
    color: #BDBDBD;
}

QToolBar {
    background-color: #ffffff;
    border-bottom: 1px solid #e0e0e0;
    padding: 5px;
    spacing: 10px;
}

QStatusBar {
    background-color: #f5f5f5;
    color: #666666;
    border-top: 1px solid #e0e0e0;
}

QMessageBox {
    background-color: #ffffff;
}

QLabel {
    color: #333333;
}

QLineEdit, QTextEdit {
    background-color: #ffffff;
    border: 1px solid #BDBDBD;
    border-radius: 4px;
    padding: 6px 10px;
}

QLineEdit:focus, QTextEdit:focus {
    border: 1px solid #1976D2;
}

QSpinBox, QDoubleSpinBox {
    background-color: #ffffff;
    border: 1px solid #BDBDBD;
    border-radius: 4px;
    padding: 5px 10px;
}

QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #1976D2;
}
"""

SLOT_CARD_STYLES = {
    "occupied": """
        QFrame {
            background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #4CAF50, stop:1 #388E3C);
            border: 2px solid #2E7D32;
            border-radius: 8px;
        }
        QLabel {
            color: white;
            background-color: transparent;
        }
    """,
    "free": """
        QFrame {
            background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #FAFAFA, stop:1 #F5F5F5);
            border: 2px solid #E0E0E0;
            border-radius: 8px;
        }
        QLabel {
            color: #616161;
            background-color: transparent;
        }
    """,
    "low_battery": """
        QFrame {
            background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #FF9800, stop:1 #F57C00);
            border: 2px solid #E65100;
            border-radius: 8px;
        }
        QLabel {
            color: white;
            background-color: transparent;
        }
    """,
    "stuck": """
        QFrame {
            background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #F44336, stop:1 #D32F2F);
            border: 2px solid #B71C1C;
            border-radius: 8px;
        }
        QLabel {
            color: white;
            background-color: transparent;
        }
    """,
    "offline": """
        QFrame {
            background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #757575, stop:1 #616161);
            border: 2px solid #424242;
            border-radius: 8px;
        }
        QLabel {
            color: white;
            background-color: transparent;
        }
    """,
    "error": """
        QFrame {
            background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #9C27B0, stop:1 #7B1FA2);
            border: 2px solid #4A148C;
            border-radius: 8px;
        }
        QLabel {
            color: white;
            background-color: transparent;
        }
    """,
}
