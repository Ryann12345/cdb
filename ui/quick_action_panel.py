from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QPushButton, QGroupBox, QScrollArea, QFrame,
                                QMessageBox, QDialog, QFormLayout, QTextEdit,
                                QComboBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from database import DatabaseManager
from database.models import WorkOrder, WorkOrderStatus, WorkOrderType, Slot


class QuickActionPanel(QWidget):
    work_order_updated = Signal()
    
    def __init__(self, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.current_store_id = None
        self.current_cabinet_id = None
        self.selected_slot = None
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(10)
        
        quick_actions_group = QGroupBox("快速操作")
        quick_layout = QVBoxLayout(quick_actions_group)
        quick_layout.setSpacing(8)
        
        self.selected_slot_label = QLabel("选中格口: 无")
        self.selected_slot_label.setStyleSheet("font-weight: bold; color: #1976D2;")
        quick_layout.addWidget(self.selected_slot_label)
        
        actions_row1 = QHBoxLayout()
        self.unlock_btn = QPushButton("🔓 开锁")
        self.unlock_btn.setProperty("class", "warning")
        self.unlock_btn.setMinimumHeight(35)
        self.unlock_btn.clicked.connect(lambda: self._quick_create_order(WorkOrderType.UNLOCK.value))
        
        self.restart_btn = QPushButton("🔄 重启")
        self.restart_btn.setProperty("class", "secondary")
        self.restart_btn.setMinimumHeight(35)
        self.restart_btn.clicked.connect(lambda: self._quick_create_order(WorkOrderType.RESTART.value))
        
        actions_row1.addWidget(self.unlock_btn)
        actions_row1.addWidget(self.restart_btn)
        quick_layout.addLayout(actions_row1)
        
        actions_row2 = QHBoxLayout()
        self.replenish_btn = QPushButton("🔋 补货")
        self.replenish_btn.setProperty("class", "success")
        self.replenish_btn.setMinimumHeight(35)
        self.replenish_btn.clicked.connect(lambda: self._quick_create_order(WorkOrderType.REPLENISH.value))
        
        self.replace_btn = QPushButton("🔧 换机")
        self.replace_btn.setProperty("class", "danger")
        self.replace_btn.setMinimumHeight(35)
        self.replace_btn.clicked.connect(lambda: self._quick_create_order(WorkOrderType.REPLACE.value))
        
        actions_row2.addWidget(self.replenish_btn)
        actions_row2.addWidget(self.replace_btn)
        quick_layout.addLayout(actions_row2)
        
        layout.addWidget(quick_actions_group)
        
        pending_orders_group = QGroupBox("待处理工单")
        pending_layout = QVBoxLayout(pending_orders_group)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        self.orders_container = QWidget()
        self.orders_layout = QVBoxLayout(self.orders_container)
        self.orders_layout.setSpacing(5)
        self.orders_layout.setContentsMargins(0, 0, 0, 0)
        self.orders_layout.addStretch()
        
        scroll.setWidget(self.orders_container)
        pending_layout.addWidget(scroll)
        
        layout.addWidget(pending_orders_group)
        
        self._set_buttons_enabled(False)
    
    def set_store_id(self, store_id: int):
        self.current_store_id = store_id
        self.refresh_pending_orders()
    
    def set_cabinet_id(self, cabinet_id: int):
        self.current_cabinet_id = cabinet_id
        self.selected_slot = None
        self.selected_slot_label.setText("选中格口: 无")
        self._set_buttons_enabled(False)
        self.refresh_pending_orders()
    
    def set_selected_slot(self, slot: Slot):
        self.selected_slot = slot
        if slot:
            self.selected_slot_label.setText(f"选中格口: #{slot.slot_number:02d} ({slot.status})")
            self._set_buttons_enabled(True)
        else:
            self.selected_slot_label.setText("选中格口: 无")
            self._set_buttons_enabled(False)
    
    def _set_buttons_enabled(self, enabled: bool):
        self.unlock_btn.setEnabled(enabled)
        self.restart_btn.setEnabled(enabled)
        self.replenish_btn.setEnabled(enabled)
        self.replace_btn.setEnabled(enabled)
    
    def _quick_create_order(self, order_type: str):
        if not self.selected_slot or not self.current_store_id:
            QMessageBox.warning(self, "提示", "请先选择一个格口")
            return
        
        reply = QMessageBox.question(
            self, "确认创建工单",
            f"确定要为格口 #{self.selected_slot.slot_number:02d} 创建 {order_type} 工单吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply != QMessageBox.Yes:
            return
        
        work_order = WorkOrder(
            store_id=self.current_store_id,
            cabinet_id=self.current_cabinet_id,
            slot_id=self.selected_slot.id,
            order_type=order_type,
            description=f"格口 #{self.selected_slot.slot_number:02d} - {self.selected_slot.status}"
        )
        
        self.db_manager.add_work_order(work_order)
        QMessageBox.information(self, "成功", f"已创建 {order_type} 工单")
        self.refresh_pending_orders()
        self.work_order_updated.emit()
    
    def refresh_pending_orders(self):
        for i in reversed(range(self.orders_layout.count() - 1)):
            item = self.orders_layout.itemAt(i)
            if item.widget():
                item.widget().setParent(None)
        
        if not self.current_store_id:
            return
        
        orders = self.db_manager.get_work_orders(
            store_id=self.current_store_id,
            status=WorkOrderStatus.PENDING.value
        )
        
        if not orders:
            no_order_label = QLabel("暂无待处理工单")
            no_order_label.setStyleSheet("color: #9E9E9E; font-style: italic;")
            no_order_label.setAlignment(Qt.AlignCenter)
            self.orders_layout.insertWidget(self.orders_layout.count() - 1, no_order_label)
            return
        
        for order in orders:
            order_card = WorkOrderCard(order, self.db_manager, self)
            order_card.work_order_updated.connect(self._on_order_updated)
            self.orders_layout.insertWidget(self.orders_layout.count() - 1, order_card)
    
    def _on_order_updated(self):
        self.refresh_pending_orders()
        self.work_order_updated.emit()


class WorkOrderCard(QFrame):
    work_order_updated = Signal()
    
    def __init__(self, order: WorkOrder, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.order = order
        self.db_manager = db_manager
        self._setup_ui()
    
    def _setup_ui(self):
        self.setFrameStyle(QFrame.StyledPanel)
        self.setStyleSheet("""
            WorkOrderCard {
                background-color: #FFF8E1;
                border: 1px solid #FFE082;
                border-radius: 4px;
            }
            QLabel {
                background-color: transparent;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(5)
        
        header_layout = QHBoxLayout()
        type_label = QLabel(f"【{self.order.order_type}】")
        type_label.setStyleSheet("font-weight: bold; color: #F57C00;")
        header_layout.addWidget(type_label)
        header_layout.addStretch()
        id_label = QLabel(f"# {self.order.id}")
        id_label.setStyleSheet("color: #9E9E9E; font-size: 11px;")
        header_layout.addWidget(id_label)
        layout.addLayout(header_layout)
        
        if self.order.description:
            desc_label = QLabel(self.order.description)
            desc_label.setWordWrap(True)
            desc_label.setStyleSheet("font-size: 12px; color: #424242;")
            layout.addWidget(desc_label)
        
        time_text = self.order.created_at.strftime("%m-%d %H:%M") if self.order.created_at else "-"
        time_label = QLabel(f"创建时间: {time_text}")
        time_label.setStyleSheet("font-size: 11px; color: #757575;")
        layout.addWidget(time_label)
        
        btn_layout = QHBoxLayout()
        
        process_btn = QPushButton("处理")
        process_btn.setMinimumHeight(28)
        process_btn.setStyleSheet("""
            QPushButton {
                background-color: #1976D2;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 4px 12px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #1565C0;
            }
        """)
        process_btn.clicked.connect(self._process_order)
        
        complete_btn = QPushButton("完成")
        complete_btn.setMinimumHeight(28)
        complete_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 4px 12px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #388E3C;
            }
        """)
        complete_btn.clicked.connect(self._complete_order)
        
        btn_layout.addWidget(process_btn)
        btn_layout.addWidget(complete_btn)
        layout.addLayout(btn_layout)
    
    def _process_order(self):
        dialog = QuickProcessDialog(self.order.id, self.db_manager, self)
        if dialog.exec() == QDialog.Accepted:
            self.work_order_updated.emit()
    
    def _complete_order(self):
        dialog = QuickCompleteDialog(self.order.id, self.db_manager, self)
        if dialog.exec() == QDialog.Accepted:
            self.work_order_updated.emit()


class QuickProcessDialog(QDialog):
    def __init__(self, order_id: int, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.order_id = order_id
        self.db_manager = db_manager
        self._setup_ui()
    
    def _setup_ui(self):
        self.setWindowTitle("处理工单")
        self.setMinimumWidth(350)
        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
            }
            QLabel {
                color: #333333;
            }
            QPushButton {
                background-color: #1976D2;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1565C0;
            }
            QTextEdit {
                background-color: #ffffff;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
                padding: 6px;
            }
            QTextEdit:focus {
                border: 1px solid #1976D2;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        title_label = QLabel("工单处理")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #1976D2;")
        layout.addWidget(title_label)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        self.operator_edit = QTextEdit()
        self.operator_edit.setMaximumHeight(50)
        self.operator_edit.setPlaceholderText("请输入操作人姓名")
        
        self.remark_edit = QTextEdit()
        self.remark_edit.setMaximumHeight(80)
        self.remark_edit.setPlaceholderText("请输入处理备注（可选）")
        
        form_layout.addRow("操作人:", self.operator_edit)
        form_layout.addRow("备注:", self.remark_edit)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        confirm_btn = QPushButton("确认处理")
        confirm_btn.clicked.connect(self._confirm)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(confirm_btn)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def _confirm(self):
        operator = self.operator_edit.toPlainText().strip()
        
        if not operator:
            QMessageBox.warning(self, "提示", "请输入操作人姓名")
            return
        
        self.db_manager.update_work_order_status(
            self.order_id,
            WorkOrderStatus.PROCESSING.value,
            operator=operator,
            remark=self.remark_edit.toPlainText().strip() or None
        )
        
        QMessageBox.information(self, "成功", "工单已标记为处理中")
        self.accept()


class QuickCompleteDialog(QDialog):
    def __init__(self, order_id: int, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.order_id = order_id
        self.db_manager = db_manager
        self._setup_ui()
    
    def _setup_ui(self):
        self.setWindowTitle("完成工单")
        self.setMinimumWidth(350)
        self.setStyleSheet("""
            QDialog {
                background-color: #ffffff;
            }
            QLabel {
                color: #333333;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #388E3C;
            }
            QTextEdit {
                background-color: #ffffff;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
                padding: 6px;
            }
            QTextEdit:focus {
                border: 1px solid #1976D2;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        title_label = QLabel("完成工单")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
        layout.addWidget(title_label)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        self.operator_edit = QTextEdit()
        self.operator_edit.setMaximumHeight(50)
        self.operator_edit.setPlaceholderText("请输入操作人姓名")
        
        self.remark_edit = QTextEdit()
        self.remark_edit.setMaximumHeight(80)
        self.remark_edit.setPlaceholderText("请输入完成备注（可选）")
        
        form_layout.addRow("操作人:", self.operator_edit)
        form_layout.addRow("完成备注:", self.remark_edit)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        confirm_btn = QPushButton("确认完成")
        confirm_btn.clicked.connect(self._confirm)
        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #757575;
            }
            QPushButton:hover {
                background-color: #616161;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addStretch()
        btn_layout.addWidget(confirm_btn)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
    
    def _confirm(self):
        operator = self.operator_edit.toPlainText().strip()
        
        if not operator:
            QMessageBox.warning(self, "提示", "请输入操作人姓名")
            return
        
        self.db_manager.update_work_order_status(
            self.order_id,
            WorkOrderStatus.COMPLETED.value,
            operator=operator,
            remark=self.remark_edit.toPlainText().strip() or None
        )
        
        QMessageBox.information(self, "成功", "工单已完成")
        self.accept()
