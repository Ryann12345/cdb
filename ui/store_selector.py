from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QComboBox, QPushButton
from PySide6.QtCore import Signal
from database import DatabaseManager
from database.models import Store


class StoreSelector(QWidget):
    store_selected = Signal(int)
    refresh_requested = Signal()
    
    def __init__(self, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        label = QLabel("选择门店:")
        label.setStyleSheet("font-weight: bold;")
        
        self.store_combo = QComboBox()
        self.store_combo.setMinimumWidth(200)
        self.store_combo.currentIndexChanged.connect(self._on_store_changed)
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.setMinimumWidth(60)
        self.refresh_btn.clicked.connect(self._on_refresh)
        
        layout.addWidget(label)
        layout.addWidget(self.store_combo)
        layout.addWidget(self.refresh_btn)
        layout.addStretch()
        
        self.refresh_stores()
    
    def refresh_stores(self):
        current_id = self.store_combo.currentData()
        stores = self.db_manager.get_all_stores()
        self.store_combo.blockSignals(True)
        self.store_combo.clear()
        self.store_combo.addItem("请选择门店", None)
        
        found_index = -1
        for i, store in enumerate(stores):
            self.store_combo.addItem(f"{store.name} - {store.address}", store.id)
            if current_id and store.id == current_id:
                found_index = i + 1
        
        self.store_combo.blockSignals(False)
        
        if found_index >= 0:
            self.store_combo.setCurrentIndex(found_index)
    
    def _on_store_changed(self, index):
        store_id = self.store_combo.currentData()
        if store_id:
            self.store_selected.emit(store_id)
    
    def _on_refresh(self):
        self.refresh_stores()
        self.refresh_requested.emit()
    
    def get_current_store_id(self) -> int:
        return self.store_combo.currentData()
