from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QComboBox, QPushButton
from PySide6.QtCore import Signal
from database import DatabaseManager
from database.models import Cabinet


class CabinetSelector(QWidget):
    cabinet_selected = Signal(int)
    refresh_requested = Signal()
    
    def __init__(self, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.current_store_id = None
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        label = QLabel("选择柜机:")
        label.setStyleSheet("font-weight: bold;")
        
        self.cabinet_combo = QComboBox()
        self.cabinet_combo.setMinimumWidth(250)
        self.cabinet_combo.currentIndexChanged.connect(self._on_cabinet_changed)
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.setMinimumWidth(60)
        self.refresh_btn.clicked.connect(self._on_refresh)
        
        layout.addWidget(label)
        layout.addWidget(self.cabinet_combo)
        layout.addWidget(self.refresh_btn)
        layout.addStretch()
    
    def set_store_id(self, store_id: int):
        self.current_store_id = store_id
        self.refresh_cabinets()
    
    def refresh_cabinets(self):
        if not self.current_store_id:
            self.cabinet_combo.clear()
            self.cabinet_combo.addItem("请先选择门店", None)
            return
        
        current_id = self.cabinet_combo.currentData()
        cabinets = self.db_manager.get_cabinets_by_store(self.current_store_id)
        
        self.cabinet_combo.blockSignals(True)
        self.cabinet_combo.clear()
        self.cabinet_combo.addItem("请选择柜机", None)
        
        found_index = -1
        for i, cabinet in enumerate(cabinets):
            status_text = "在线" if cabinet.online_status else "离线"
            self.cabinet_combo.addItem(
                f"{cabinet.name} ({cabinet.cabinet_code}) - {status_text}",
                cabinet.id
            )
            if current_id and cabinet.id == current_id:
                found_index = i + 1
        
        self.cabinet_combo.blockSignals(False)
        
        if found_index >= 0:
            self.cabinet_combo.setCurrentIndex(found_index)
    
    def _on_cabinet_changed(self, index):
        cabinet_id = self.cabinet_combo.currentData()
        if cabinet_id:
            self.cabinet_selected.emit(cabinet_id)
    
    def _on_refresh(self):
        self.refresh_cabinets()
        self.refresh_requested.emit()
    
    def get_current_cabinet_id(self) -> int:
        return self.cabinet_combo.currentData()
