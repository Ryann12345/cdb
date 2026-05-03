from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                QFrame, QMenu, QMessageBox)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction, QFont
from database.models import Slot, SlotStatus, WorkOrderType
from ui.styles import SLOT_CARD_STYLES


class SlotCard(QFrame):
    work_order_created = Signal(int, str)
    slot_clicked = Signal(object)
    
    STATUS_MAP = {
        SlotStatus.OCCUPIED.value: "occupied",
        SlotStatus.FREE.value: "free",
        SlotStatus.LOW_BATTERY.value: "low_battery",
        SlotStatus.STUCK.value: "stuck",
        SlotStatus.OFFLINE.value: "offline",
        SlotStatus.ERROR.value: "error",
    }
    
    def __init__(self, slot: Slot = None, parent=None):
        super().__init__(parent)
        self.slot = slot
        self._selected = False
        self.setFixedSize(95, 95)
        self.setCursor(Qt.PointingHandCursor)
        self._setup_ui()
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(3)
        
        header_layout = QHBoxLayout()
        self.slot_number_label = QLabel()
        self.slot_number_label.setAlignment(Qt.AlignCenter)
        font = QFont()
        font.setBold(True)
        font.setPointSize(12)
        self.slot_number_label.setFont(font)
        header_layout.addStretch()
        header_layout.addWidget(self.slot_number_label)
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignCenter)
        status_font = QFont()
        status_font.setPointSize(10)
        self.status_label.setFont(status_font)
        layout.addWidget(self.status_label)
        
        self.battery_label = QLabel()
        self.battery_label.setAlignment(Qt.AlignCenter)
        battery_font = QFont()
        battery_font.setPointSize(9)
        self.battery_label.setFont(battery_font)
        layout.addWidget(self.battery_label)
        
        self._update_display()
    
    def set_slot(self, slot: Slot):
        self.slot = slot
        self._update_display()
    
    def set_selected(self, selected: bool):
        self._selected = selected
        self._update_display()
    
    def is_selected(self) -> bool:
        return self._selected
    
    def _update_display(self):
        if not self.slot:
            self.slot_number_label.setText("---")
            self.status_label.setText("")
            self.battery_label.setText("")
            return
        
        self.slot_number_label.setText(f"#{self.slot.slot_number:02d}")
        self.status_label.setText(self.slot.status)
        
        if self.slot.status in [SlotStatus.OCCUPIED.value, SlotStatus.LOW_BATTERY.value]:
            self.battery_label.setText(f"🔋 {self.slot.battery_level}%")
        elif self.slot.status == SlotStatus.STUCK.value:
            self.battery_label.setText("⚠️ 卡死")
        elif self.slot.status == SlotStatus.OFFLINE.value:
            self.battery_label.setText("📴 离线")
        elif self.slot.status == SlotStatus.ERROR.value:
            self.battery_label.setText("❌ 故障")
        else:
            self.battery_label.setText("")
        
        style_key = self.STATUS_MAP.get(self.slot.status, "free")
        base_style = SLOT_CARD_STYLES.get(style_key, SLOT_CARD_STYLES["free"])
        
        if self._selected:
            self.setStyleSheet(base_style + """
                QFrame {
                    border: 3px solid #2196F3;
                    margin: 1px;
                }
            """)
        else:
            self.setStyleSheet(base_style)
    
    def _show_context_menu(self, pos):
        if not self.slot:
            return
        
        menu = QMenu(self)
        menu.setStyleSheet("""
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
        """)
        
        unlock_action = QAction("🔓 创建开锁工单", self)
        unlock_action.triggered.connect(lambda: self._create_work_order(WorkOrderType.UNLOCK.value))
        menu.addAction(unlock_action)
        
        restart_action = QAction("🔄 创建重启工单", self)
        restart_action.triggered.connect(lambda: self._create_work_order(WorkOrderType.RESTART.value))
        menu.addAction(restart_action)
        
        menu.addSeparator()
        
        if self.slot.status != SlotStatus.FREE.value:
            replenish_action = QAction("🔋 创建补货工单", self)
            replenish_action.triggered.connect(lambda: self._create_work_order(WorkOrderType.REPLENISH.value))
            menu.addAction(replenish_action)
        
        if self.slot.status in [SlotStatus.STUCK.value, SlotStatus.ERROR.value, SlotStatus.OFFLINE.value]:
            replace_action = QAction("🔧 创建换机工单", self)
            replace_action.triggered.connect(lambda: self._create_work_order(WorkOrderType.REPLACE.value))
            menu.addAction(replace_action)
        
        menu.exec(self.mapToGlobal(pos))
    
    def _create_work_order(self, order_type: str):
        if not self.slot:
            return
        
        reply = QMessageBox.question(
            self, "确认创建工单",
            f"确定要为格口 #{self.slot.slot_number:02d} 创建 {order_type} 工单吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            self.work_order_created.emit(self.slot.id, order_type)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.slot:
            self.slot_clicked.emit(self.slot)
        super().mousePressEvent(event)
    
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton and self.slot:
            self._create_work_order(WorkOrderType.UNLOCK.value)
        super().mouseDoubleClickEvent(event)
