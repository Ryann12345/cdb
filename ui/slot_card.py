from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QMenu, QMessageBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction
from database.models import Slot, SlotStatus, WorkOrder, WorkOrderType


class SlotCard(QFrame):
    work_order_created = Signal(int)
    slot_double_clicked = Signal(int)
    
    STATUS_COLORS = {
        SlotStatus.OCCUPIED.value: {'bg': '#4CAF50', 'border': '#2E7D32', 'text': 'white'},
        SlotStatus.FREE.value: {'bg': '#E0E0E0', 'border': '#9E9E9E', 'text': '#424242'},
        SlotStatus.LOW_BATTERY.value: {'bg': '#FF9800', 'border': '#F57C00', 'text': 'white'},
        SlotStatus.STUCK.value: {'bg': '#F44336', 'border': '#D32F2F', 'text': 'white'},
        SlotStatus.OFFLINE.value: {'bg': '#9E9E9E', 'border': '#616161', 'text': 'white'},
        SlotStatus.ERROR.value: {'bg': '#9C27B0', 'border': '#7B1FA2', 'text': 'white'},
    }
    
    def __init__(self, slot: Slot = None, parent=None):
        super().__init__(parent)
        self.slot = slot
        self.setFixedSize(80, 80)
        self.setCursor(Qt.PointingHandCursor)
        self._setup_ui()
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(2)
        
        self.slot_number_label = QLabel()
        self.slot_number_label.setAlignment(Qt.AlignCenter)
        self.slot_number_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        
        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("font-size: 10px;")
        
        self.battery_label = QLabel()
        self.battery_label.setAlignment(Qt.AlignCenter)
        self.battery_label.setStyleSheet("font-size: 10px;")
        
        layout.addWidget(self.slot_number_label)
        layout.addWidget(self.status_label)
        layout.addWidget(self.battery_label)
        
        self._update_display()
    
    def set_slot(self, slot: Slot):
        self.slot = slot
        self._update_display()
    
    def _update_display(self):
        if not self.slot:
            return
        
        self.slot_number_label.setText(f"格口 {self.slot.slot_number}")
        self.status_label.setText(self.slot.status)
        
        if self.slot.status in [SlotStatus.OCCUPIED.value, SlotStatus.LOW_BATTERY.value]:
            self.battery_label.setText(f"电量: {self.slot.battery_level}%")
        else:
            self.battery_label.setText("")
        
        colors = self.STATUS_COLORS.get(self.slot.status, self.STATUS_COLORS[SlotStatus.FREE.value])
        self.setStyleSheet(f"""
            SlotCard {{
                background-color: {colors['bg']};
                border: 2px solid {colors['border']};
                border-radius: 8px;
                color: {colors['text']};
            }}
            SlotCard:hover {{
                border: 3px solid #2196F3;
            }}
        """)
    
    def _show_context_menu(self, pos):
        if not self.slot:
            return
        
        menu = QMenu(self)
        
        unlock_action = QAction("创建开锁工单", self)
        unlock_action.triggered.connect(lambda: self._create_work_order(WorkOrderType.UNLOCK.value))
        menu.addAction(unlock_action)
        
        restart_action = QAction("创建重启工单", self)
        restart_action.triggered.connect(lambda: self._create_work_order(WorkOrderType.RESTART.value))
        menu.addAction(restart_action)
        
        menu.addSeparator()
        
        if self.slot.status != SlotStatus.FREE.value:
            replenish_action = QAction("创建补货工单", self)
            replenish_action.triggered.connect(lambda: self._create_work_order(WorkOrderType.REPLENISH.value))
            menu.addAction(replenish_action)
        
        if self.slot.status in [SlotStatus.STUCK.value, SlotStatus.ERROR.value, SlotStatus.OFFLINE.value]:
            replace_action = QAction("创建换机工单", self)
            replace_action.triggered.connect(lambda: self._create_work_order(WorkOrderType.REPLACE.value))
            menu.addAction(replace_action)
        
        menu.exec(self.mapToGlobal(pos))
    
    def _create_work_order(self, order_type: str):
        if not self.slot:
            return
        
        reply = QMessageBox.question(
            self, "确认创建工单",
            f"确定要为格口 {self.slot.slot_number} 创建 {order_type} 工单吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.work_order_created.emit(self.slot.id)
    
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton and self.slot:
            self.slot_double_clicked.emit(self.slot.id)
        super().mouseDoubleClickEvent(event, event)
