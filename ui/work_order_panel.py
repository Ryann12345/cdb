from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QPushButton, QTableWidget, QTableWidgetItem, 
                                QHeaderView, QMessageBox, QDialog, QFormLayout,
                                QTextEdit, QComboBox, QGroupBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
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
        layout.setContentsMargins(10, 10, 10, 10)
        
        header_group = QGroupBox("工单管理")
        header_layout = QHBoxLayout(header_group)
        
        self.status_filter = QComboBox()
        self.status_filter.addItem("全部状态", None)
        for status in WorkOrderStatus:
            self.status_filter.addItem(status.value, status.value)
        self.status_filter.currentIndexChanged.connect(self._filter_changed)
        
        self.refresh_btn = QPushButton("刷新工单")
        self.refresh_btn.clicked.connect(self.refresh_work_orders)
        
        header_layout.addWidget(QLabel("状态筛选:"))
        header_layout.addWidget(self.status_filter)
        header_layout.addWidget(self.refresh_btn)
        header_layout.addStretch()
        
        layout.addWidget(header_group)
        
        self.work_order_table = QTableWidget()
        self.work_order_table.setColumnCount(7)
        self.work_order_table.setHorizontalHeaderLabels([
            "ID", "工单类型", "描述", "状态", "创建时间", "操作人", "操作"
        ])
        self.work_order_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.work_order_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.work_order_table.setColumnWidth(0, 50)
        self.work_order_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.work_order_table.setEditTriggers(QTableWidget.NoEditTriggers)
        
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
            self.work_order_table.setItem(row, 1, QTableWidgetItem(order.order_type))
            self.work_order_table.setItem(row, 2, QTableWidgetItem(order.description or ""))
            
            status_item = QTableWidgetItem(order.status)
            if order.status == WorkOrderStatus.PENDING.value:
                status_item.setForeground(QColor("#F44336"))
            elif order.status == WorkOrderStatus.PROCESSING.value:
                status_item.setForeground(QColor("#FF9800"))
            elif order.status == WorkOrderStatus.COMPLETED.value:
                status_item.setForeground(QColor("#4CAF50"))
            self.work_order_table.setItem(row, 3, status_item)
            
            created_str = order.created_at.strftime("%Y-%m-%d %H:%M") if order.created_at else ""
            self.work_order_table.setItem(row, 4, QTableWidgetItem(created_str))
            self.work_order_table.setItem(row, 5, QTableWidgetItem(order.operator or ""))
            
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(5, 2, 5, 2)
            
            if order.status != WorkOrderStatus.COMPLETED.value:
                process_btn = QPushButton("处理")
                process_btn.setMinimumWidth(50)
                process_btn.clicked.connect(lambda checked, oid=order.id: self._process_work_order(oid))
                btn_layout.addWidget(process_btn)
                
                complete_btn = QPushButton("完成")
                complete_btn.setMinimumWidth(50)
                complete_btn.clicked.connect(lambda checked, oid=order.id: self._complete_work_order(oid))
                btn_layout.addWidget(complete_btn)
            else:
                view_btn = QPushButton("查看")
                view_btn.setMinimumWidth(50)
                view_btn.clicked.connect(lambda checked, oid=order.id: self._view_work_order(oid))
                btn_layout.addWidget(view_btn)
            
            btn_layout.addStretch()
            self.work_order_table.setCellWidget(row, 6, btn_widget)
        
        self.work_order_table.resizeRowsToContents()
    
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
        self.setWindowTitle("处理工单")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.operator_edit = QTextEdit()
        self.operator_edit.setMaximumHeight(60)
        self.operator_edit.setPlaceholderText("请输入操作人姓名")
        
        self.remark_edit = QTextEdit()
        self.remark_edit.setMaximumHeight(100)
        self.remark_edit.setPlaceholderText("请输入处理备注")
        
        form_layout.addRow("操作人:", self.operator_edit)
        form_layout.addRow("处理备注:", self.remark_edit)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.confirm_btn = QPushButton("确认处理")
        self.confirm_btn.clicked.connect(self._confirm)
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.confirm_btn)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
    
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
            remark=remark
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
        self.setWindowTitle("完成工单")
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.operator_edit = QTextEdit()
        self.operator_edit.setMaximumHeight(60)
        self.operator_edit.setPlaceholderText("请输入操作人姓名")
        
        self.remark_edit = QTextEdit()
        self.remark_edit.setMaximumHeight(100)
        self.remark_edit.setPlaceholderText("请输入完成备注")
        
        form_layout.addRow("操作人:", self.operator_edit)
        form_layout.addRow("完成备注:", self.remark_edit)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.confirm_btn = QPushButton("确认完成")
        self.confirm_btn.clicked.connect(self._confirm)
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.confirm_btn)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
    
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
            remark=remark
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
        self.setWindowTitle("查看工单")
        self.setMinimumWidth(500)
        self.setMinimumHeight(400)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.id_label = QLabel()
        self.type_label = QLabel()
        self.status_label = QLabel()
        self.created_label = QLabel()
        self.operator_label = QLabel()
        self.completed_label = QLabel()
        self.description_label = QLabel()
        self.remark_label = QLabel()
        
        form_layout.addRow("工单ID:", self.id_label)
        form_layout.addRow("工单类型:", self.type_label)
        form_layout.addRow("状态:", self.status_label)
        form_layout.addRow("创建时间:", self.created_label)
        form_layout.addRow("操作人:", self.operator_label)
        form_layout.addRow("完成时间:", self.completed_label)
        form_layout.addRow("描述:", self.description_label)
        form_layout.addRow("备注:", self.remark_label)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.accept)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.close_btn)
        
        layout.addLayout(btn_layout)
    
    def _load_order(self):
        orders = self.db_manager.get_work_orders()
        order = next((o for o in orders if o.id == self.order_id), None)
        
        if not order:
            return
        
        self.id_label.setText(str(order.id))
        self.type_label.setText(order.order_type)
        self.status_label.setText(order.status)
        self.created_label.setText(order.created_at.strftime("%Y-%m-%d %H:%M:%S") if order.created_at else "-")
        self.operator_label.setText(order.operator or "-")
        self.completed_label.setText(order.completed_at.strftime("%Y-%m-%d %H:%M:%S") if order.completed_at else "-")
        self.description_label.setText(order.description or "-")
        self.remark_label.setText(order.remark or "-")
