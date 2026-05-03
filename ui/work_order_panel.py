from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QPushButton, QTableWidget, QTableWidgetItem, 
                                QHeaderView, QMessageBox, QDialog, QFormLayout,
                                QTextEdit, QComboBox, QGroupBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QFont
from database import DatabaseManager
from database.models import WorkOrder, WorkOrderStatus, WorkOrderType


class WorkOrderPanel(QWidget):
    work_order_updated = Signal()
    
    def __init__(self, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.current_store_id = None
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        header_group = QGroupBox("📋 工单管理")
        header_group.setStyleSheet("""
            QGroupBox {
                background-color: #ffffff;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                margin-top: 15px;
                padding-top: 10px;
                font-weight: bold;
                font-size: 14px;
                color: #1976D2;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                top: 0px;
                padding: 0 10px;
                background-color: #ffffff;
            }
        """)
        header_layout = QHBoxLayout(header_group)
        header_layout.setSpacing(20)
        
        filter_label = QLabel("状态筛选:")
        filter_label.setStyleSheet("font-weight: bold; font-size: 13px;")
        
        self.status_filter = QComboBox()
        self.status_filter.setMinimumWidth(120)
        self.status_filter.setStyleSheet("""
            QComboBox {
                background-color: #ffffff;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
                padding: 6px 12px;
                min-width: 100px;
                font-size: 13px;
            }
            QComboBox:hover {
                border: 1px solid #1976D2;
            }
            QComboBox::drop-down {
                border: none;
                width: 25px;
            }
            QComboBox::down-arrow {
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #666666;
                margin-right: 8px;
            }
        """)
        self.status_filter.addItem("全部状态", None)
        for status in WorkOrderStatus:
            self.status_filter.addItem(status.value, status.value)
        self.status_filter.currentIndexChanged.connect(self._filter_changed)
        
        self.refresh_btn = QPushButton("🔄 刷新工单")
        self.refresh_btn.setMinimumHeight(35)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #1976D2;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 20px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #1565C0;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        self.refresh_btn.clicked.connect(self.refresh_work_orders)
        
        header_layout.addWidget(filter_label)
        header_layout.addWidget(self.status_filter)
        header_layout.addWidget(self.refresh_btn)
        header_layout.addStretch()
        
        layout.addWidget(header_group)
        
        self.work_order_table = QTableWidget()
        self.work_order_table.setStyleSheet("""
            QTableWidget {
                background-color: #ffffff;
                border: 1px solid #e0e0e0;
                border-radius: 6px;
                gridline-color: #f0f0f0;
                selection-background-color: #E3F2FD;
                selection-color: #333333;
            }
            QTableWidget::item {
                padding: 12px 8px;
                border-bottom: 1px solid #f5f5f5;
                font-size: 13px;
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD;
            }
            QHeaderView::section {
                background-color: #1976D2;
                color: white;
                padding: 12px 8px;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-right: 1px solid #1565C0;
            }
            QHeaderView::section:last {
                border-right: none;
            }
            QTableCornerButton::section {
                background-color: #1976D2;
                border: none;
            }
        """)
        self.work_order_table.setColumnCount(7)
        self.work_order_table.setHorizontalHeaderLabels([
            "ID", "工单类型", "描述", "状态", "创建时间", "操作人", "操作"
        ])
        
        self.work_order_table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.work_order_table.horizontalHeader().setSectionResizeMode(6, QHeaderView.Fixed)
        
        self.work_order_table.setColumnWidth(0, 70)
        self.work_order_table.setColumnWidth(1, 100)
        self.work_order_table.setColumnWidth(2, 300)
        self.work_order_table.setColumnWidth(3, 100)
        self.work_order_table.setColumnWidth(4, 150)
        self.work_order_table.setColumnWidth(5, 100)
        self.work_order_table.setColumnWidth(6, 250)
        
        self.work_order_table.horizontalHeader().setStretchLastSection(False)
        
        self.work_order_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.work_order_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.work_order_table.setAlternatingRowColors(True)
        self.work_order_table.verticalHeader().setDefaultSectionSize(50)
        
        layout.addWidget(self.work_order_table)
    
    def set_store_id(self, store_id: int):
        self.current_store_id = store_id
        self.refresh_work_orders()
    
    def refresh_work_orders(self):
        status_filter = self.status_filter.currentData()
        work_orders = self.db_manager.get_work_orders(
            store_id=self.current_store_id,
            status=status_filter
        )
        
        self.work_order_table.setRowCount(len(work_orders))
        
        for row, order in enumerate(work_orders):
            self.work_order_table.setItem(row, 0, QTableWidgetItem(str(order.id)))
            
            type_item = QTableWidgetItem(order.order_type)
            type_item.setFont(self._get_bold_font())
            self.work_order_table.setItem(row, 1, type_item)
            
            self.work_order_table.setItem(row, 2, QTableWidgetItem(order.description or ""))
            
            status_item = QTableWidgetItem(order.status)
            if order.status == WorkOrderStatus.PENDING.value:
                status_item.setForeground(QColor("#F44336"))
            elif order.status == WorkOrderStatus.PROCESSING.value:
                status_item.setForeground(QColor("#FF9800"))
            elif order.status == WorkOrderStatus.COMPLETED.value:
                status_item.setForeground(QColor("#4CAF50"))
            status_item.setFont(self._get_bold_font())
            self.work_order_table.setItem(row, 3, status_item)
            
            created_str = order.created_at.strftime("%Y-%m-%d %H:%M") if order.created_at else ""
            self.work_order_table.setItem(row, 4, QTableWidgetItem(created_str))
            
            self.work_order_table.setItem(row, 5, QTableWidgetItem(order.operator or "-"))
            
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(10, 5, 10, 5)
            btn_layout.setSpacing(10)
            
            if order.status != WorkOrderStatus.COMPLETED.value:
                process_btn = QPushButton("🔧 处理")
                process_btn.setMinimumWidth(80)
                process_btn.setMinimumHeight(32)
                process_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #FF9800;
                        color: white;
                        border: none;
                        border-radius: 4px;
                        padding: 6px 12px;
                        font-weight: bold;
                        font-size: 12px;
                    }
                    QPushButton:hover {
                        background-color: #F57C00;
                    }
                    QPushButton:pressed {
                        background-color: #E65100;
                    }
                """)
                process_btn.clicked.connect(lambda checked, oid=order.id: self._process_work_order(oid))
                btn_layout.addWidget(process_btn)
                
                complete_btn = QPushButton("✅ 完成")
                complete_btn.setMinimumWidth(80)
                complete_btn.setMinimumHeight(32)
                complete_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #4CAF50;
                        color: white;
                        border: none;
                        border-radius: 4px;
                        padding: 6px 12px;
                        font-weight: bold;
                        font-size: 12px;
                    }
                    QPushButton:hover {
                        background-color: #388E3C;
                    }
                    QPushButton:pressed {
                        background-color: #2E7D32;
                    }
                """)
                complete_btn.clicked.connect(lambda checked, oid=order.id: self._complete_work_order(oid))
                btn_layout.addWidget(complete_btn)
            else:
                view_btn = QPushButton("👁️ 查看")
                view_btn.setMinimumWidth(80)
                view_btn.setMinimumHeight(32)
                view_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #757575;
                        color: white;
                        border: none;
                        border-radius: 4px;
                        padding: 6px 12px;
                        font-weight: bold;
                        font-size: 12px;
                    }
                    QPushButton:hover {
                        background-color: #616161;
                    }
                    QPushButton:pressed {
                        background-color: #424242;
                    }
                """)
                view_btn.clicked.connect(lambda checked, oid=order.id: self._view_work_order(oid))
                btn_layout.addWidget(view_btn)
            
            btn_layout.addStretch()
            self.work_order_table.setCellWidget(row, 6, btn_widget)
        
        self.work_order_table.resizeRowsToContents()
    
    def _get_bold_font(self) -> QFont:
        font = QFont()
        font.setBold(True)
        return font
    
    def _filter_changed(self, index):
        self.refresh_work_orders()
    
    def _process_work_order(self, order_id: int):
        dialog = WorkOrderProcessDialog(order_id, self.db_manager, self)
        if dialog.exec() == QDialog.Accepted:
            self.refresh_work_orders()
            self.work_order_updated.emit()
    
    def _complete_work_order(self, order_id: int):
        dialog = WorkOrderCompleteDialog(order_id, self.db_manager, self)
        if dialog.exec() == QDialog.Accepted:
            self.refresh_work_orders()
            self.work_order_updated.emit()
    
    def _view_work_order(self, order_id: int):
        dialog = WorkOrderViewDialog(order_id, self.db_manager, self)
        dialog.exec()


class WorkOrderProcessDialog(QDialog):
    def __init__(self, order_id: int, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.order_id = order_id
        self.db_manager = db_manager
        self._setup_ui()
    
    def _setup_ui(self):
        self.setWindowTitle("🔧 处理工单")
        self.setMinimumWidth(450)
        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
            }
            QLabel {
                color: #333333;
                font-size: 13px;
            }
            QTextEdit {
                background-color: #ffffff;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
                padding: 8px;
                font-size: 13px;
            }
            QTextEdit:focus {
                border: 1px solid #1976D2;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(25, 25, 25, 25)
        
        title_label = QLabel("处理工单")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(16)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #1976D2;")
        layout.addWidget(title_label)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        operator_label = QLabel("操作人:")
        operator_label.setFont(self._get_bold_font())
        
        self.operator_edit = QTextEdit()
        self.operator_edit.setMaximumHeight(55)
        self.operator_edit.setPlaceholderText("请输入操作人姓名")
        
        remark_label = QLabel("处理备注:")
        remark_label.setFont(self._get_bold_font())
        
        self.remark_edit = QTextEdit()
        self.remark_edit.setMaximumHeight(80)
        self.remark_edit.setPlaceholderText("请输入处理备注（可选）")
        
        form_layout.addRow(operator_label, self.operator_edit)
        form_layout.addRow(remark_label, self.remark_edit)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        confirm_btn = QPushButton("✅ 确认处理")
        confirm_btn.setMinimumHeight(40)
        confirm_btn.setMinimumWidth(120)
        confirm_btn.setStyleSheet("""
            QPushButton {
                background-color: #1976D2;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1565C0;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        confirm_btn.clicked.connect(self._confirm)
        
        cancel_btn = QPushButton("❌ 取消")
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setMinimumWidth(100)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
            QPushButton:pressed {
                background-color: #424242;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(confirm_btn)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def _get_bold_font(self) -> QFont:
        font = QFont()
        font.setBold(True)
        return font
    
    def _confirm(self):
        operator = self.operator_edit.toPlainText().strip()
        remark = self.remark_edit.toPlainText().strip()
        
        if not operator:
            QMessageBox.warning(self, "提示", "请输入操作人姓名")
            return
        
        self.db_manager.update_work_order_status(
            self.order_id,
            WorkOrderStatus.PROCESSING.value,
            operator=operator,
            remark=remark if remark else None
        )
        
        QMessageBox.information(self, "成功", "工单已标记为处理中")
        self.accept()


class WorkOrderCompleteDialog(QDialog):
    def __init__(self, order_id: int, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.order_id = order_id
        self.db_manager = db_manager
        self._setup_ui()
    
    def _setup_ui(self):
        self.setWindowTitle("✅ 完成工单")
        self.setMinimumWidth(450)
        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
            }
            QLabel {
                color: #333333;
                font-size: 13px;
            }
            QTextEdit {
                background-color: #ffffff;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
                padding: 8px;
                font-size: 13px;
            }
            QTextEdit:focus {
                border: 1px solid #1976D2;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(25, 25, 25, 25)
        
        title_label = QLabel("完成工单")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(16)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #4CAF50;")
        layout.addWidget(title_label)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        operator_label = QLabel("操作人:")
        operator_label.setFont(self._get_bold_font())
        
        self.operator_edit = QTextEdit()
        self.operator_edit.setMaximumHeight(55)
        self.operator_edit.setPlaceholderText("请输入操作人姓名")
        
        remark_label = QLabel("完成备注:")
        remark_label.setFont(self._get_bold_font())
        
        self.remark_edit = QTextEdit()
        self.remark_edit.setMaximumHeight(80)
        self.remark_edit.setPlaceholderText("请输入完成备注（可选）")
        
        form_layout.addRow(operator_label, self.operator_edit)
        form_layout.addRow(remark_label, self.remark_edit)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)
        
        confirm_btn = QPushButton("✅ 确认完成")
        confirm_btn.setMinimumHeight(40)
        confirm_btn.setMinimumWidth(120)
        confirm_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #388E3C;
            }
            QPushButton:pressed {
                background-color: #2E7D32;
            }
        """)
        confirm_btn.clicked.connect(self._confirm)
        
        cancel_btn = QPushButton("❌ 取消")
        cancel_btn.setMinimumHeight(40)
        cancel_btn.setMinimumWidth(100)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #616161;
            }
            QPushButton:pressed {
                background-color: #424242;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(confirm_btn)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def _get_bold_font(self) -> QFont:
        font = QFont()
        font.setBold(True)
        return font
    
    def _confirm(self):
        operator = self.operator_edit.toPlainText().strip()
        remark = self.remark_edit.toPlainText().strip()
        
        if not operator:
            QMessageBox.warning(self, "提示", "请输入操作人姓名")
            return
        
        self.db_manager.update_work_order_status(
            self.order_id,
            WorkOrderStatus.COMPLETED.value,
            operator=operator,
            remark=remark if remark else None
        )
        
        QMessageBox.information(self, "成功", "工单已完成")
        self.accept()


class WorkOrderViewDialog(QDialog):
    def __init__(self, order_id: int, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.order_id = order_id
        self.db_manager = db_manager
        self._setup_ui()
        self._load_order()
    
    def _setup_ui(self):
        self.setWindowTitle("👁️ 查看工单")
        self.setMinimumWidth(550)
        self.setMinimumHeight(450)
        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
            }
            QLabel {
                color: #333333;
                font-size: 13px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(25, 25, 25, 25)
        
        title_label = QLabel("工单详情")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(16)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #1976D2;")
        layout.addWidget(title_label)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        self.id_label = QLabel()
        self.type_label = QLabel()
        self.status_label = QLabel()
        self.created_label = QLabel()
        self.operator_label = QLabel()
        self.completed_label = QLabel()
        self.description_label = QLabel()
        self.remark_label = QLabel()
        
        for label in [self.id_label, self.type_label, self.status_label, 
                      self.created_label, self.operator_label, self.completed_label,
                      self.description_label, self.remark_label]:
            label.setWordWrap(True)
            label.setStyleSheet("background-color: #FAFAFA; padding: 8px; border-radius: 4px;")
        
        id_title = QLabel("工单ID:")
        id_title.setFont(self._get_bold_font())
        
        type_title = QLabel("工单类型:")
        type_title.setFont(self._get_bold_font())
        
        status_title = QLabel("状态:")
        status_title.setFont(self._get_bold_font())
        
        created_title = QLabel("创建时间:")
        created_title.setFont(self._get_bold_font())
        
        operator_title = QLabel("操作人:")
        operator_title.setFont(self._get_bold_font())
        
        completed_title = QLabel("完成时间:")
        completed_title.setFont(self._get_bold_font())
        
        description_title = QLabel("描述:")
        description_title.setFont(self._get_bold_font())
        
        remark_title = QLabel("备注:")
        remark_title.setFont(self._get_bold_font())
        
        form_layout.addRow(id_title, self.id_label)
        form_layout.addRow(type_title, self.type_label)
        form_layout.addRow(status_title, self.status_label)
        form_layout.addRow(created_title, self.created_label)
        form_layout.addRow(operator_title, self.operator_label)
        form_layout.addRow(completed_title, self.completed_label)
        form_layout.addRow(description_title, self.description_label)
        form_layout.addRow(remark_title, self.remark_label)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        
        close_btn = QPushButton("关闭")
        close_btn.setMinimumHeight(40)
        close_btn.setMinimumWidth(100)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #1976D2;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1565C0;
            }
            QPushButton:pressed {
                background-color: #0D47A1;
            }
        """)
        close_btn.clicked.connect(self.accept)
        
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)
    
    def _get_bold_font(self) -> QFont:
        font = QFont()
        font.setBold(True)
        return font
    
    def _load_order(self):
        orders = self.db_manager.get_work_orders()
        order = next((o for o in orders if o.id == self.order_id), None)
        
        if not order:
            return
        
        self.id_label.setText(str(order.id))
        self.type_label.setText(order.order_type)
        
        status_text = order.status
        if order.status == WorkOrderStatus.PENDING.value:
            self.status_label.setStyleSheet("background-color: #FFEBEE; padding: 8px; border-radius: 4px; color: #F44336; font-weight: bold;")
        elif order.status == WorkOrderStatus.PROCESSING.value:
            self.status_label.setStyleSheet("background-color: #FFF3E0; padding: 8px; border-radius: 4px; color: #FF9800; font-weight: bold;")
        elif order.status == WorkOrderStatus.COMPLETED.value:
            self.status_label.setStyleSheet("background-color: #E8F5E9; padding: 8px; border-radius: 4px; color: #4CAF50; font-weight: bold;")
        
        self.status_label.setText(status_text)
        self.created_label.setText(order.created_at.strftime("%Y-%m-%d %H:%M:%S") if order.created_at else "-")
        self.operator_label.setText(order.operator or "-")
        self.completed_label.setText(order.completed_at.strftime("%Y-%m-%d %H:%M:%S") if order.completed_at else "-")
        self.description_label.setText(order.description or "-")
        self.remark_label.setText(order.remark or "-")
