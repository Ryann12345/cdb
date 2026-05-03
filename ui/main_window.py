from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                                QTabWidget, QGroupBox, QLabel, QScrollArea, QGridLayout,
                                QSplitter, QMessageBox, QStatusBar, QToolBar, QMenuBar,
                                QMenu, QFileDialog, QDialog, QFrame, QTableWidgetItem)
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QFont
from database import DatabaseManager
from database.models import (Store, Cabinet, Slot, WorkOrder, InspectionRecord,
                             SlotStatus, WorkOrderStatus, WorkOrderType)
from ui.store_selector import StoreSelector
from ui.cabinet_selector import CabinetSelector
from ui.slot_card import SlotCard
from ui.work_order_panel import WorkOrderPanel
from ui.quick_action_panel import QuickActionPanel
from ui.styles import GLOBAL_STYLE
from utils.exporter import ReportExporter


class MainWindow(QMainWindow):
    def __init__(self, db_manager: DatabaseManager = None):
        super().__init__()
        self.db_manager = db_manager or DatabaseManager()
        self.current_store_id = None
        self.current_cabinet_id = None
        self.selected_slot = None
        self.slot_cards = []
        self._setup_ui()
        self._setup_menu_bar()
        self._setup_tool_bar()
        self._init_data()
    
    def _setup_ui(self):
        self.setWindowTitle("共享充电宝柜机巡检系统")
        self.setMinimumSize(1400, 900)
        self.setStyleSheet(GLOBAL_STYLE)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        header_group = QGroupBox()
        header_group.setStyleSheet("""
            QGroupBox {
                background-color: #ffffff;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        header_layout = QHBoxLayout(header_group)
        header_layout.setSpacing(30)
        
        title_label = QLabel("🔋 共享充电宝柜机巡检系统")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(16)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #1976D2;")
        header_layout.addWidget(title_label)
        
        header_layout.addSpacing(50)
        
        self.store_selector = StoreSelector(self.db_manager)
        self.store_selector.store_selected.connect(self._on_store_selected)
        header_layout.addWidget(self.store_selector)
        
        self.cabinet_selector = CabinetSelector(self.db_manager)
        self.cabinet_selector.cabinet_selected.connect(self._on_cabinet_selected)
        header_layout.addWidget(self.cabinet_selector)
        
        header_layout.addStretch()
        
        main_layout.addWidget(header_group)
        
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #e0e0e0;
                border-radius: 6px;
                background-color: #ffffff;
            }
            QTabBar::tab {
                background-color: #ECEFF1;
                color: #546E7A;
                border: 1px solid #CFD8DC;
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                padding: 12px 30px;
                margin-right: 3px;
                font-weight: bold;
                font-size: 13px;
            }
            QTabBar::tab:selected {
                background-color: #1976D2;
                color: white;
                border: 1px solid #1976D2;
                border-bottom: none;
            }
            QTabBar::tab:hover:!selected {
                background-color: #CFD8DC;
            }
        """)
        
        self.cabinet_tab = QWidget()
        self._setup_cabinet_tab()
        self.tab_widget.addTab(self.cabinet_tab, "📊 柜机状态")
        
        self.work_order_tab = WorkOrderPanel(self.db_manager)
        self.work_order_tab.work_order_updated.connect(self._refresh_all)
        self.tab_widget.addTab(self.work_order_tab, "📋 工单管理")
        
        self.report_tab = QWidget()
        self._setup_report_tab()
        self.tab_widget.addTab(self.report_tab, "📑 巡检报告")
        
        main_layout.addWidget(self.tab_widget)
        
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background-color: #F5F5F5;
                color: #424242;
                border-top: 1px solid #E0E0E0;
            }
        """)
        self.status_bar.showMessage("系统就绪 - 请选择门店和柜机")
    
    def _setup_menu_bar(self):
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background-color: #1976D2;
                color: white;
                padding: 5px;
                font-size: 13px;
            }
            QMenuBar::item {
                background-color: transparent;
                padding: 8px 20px;
                border-radius: 4px;
            }
            QMenuBar::item:selected {
                background-color: #1565C0;
            }
        """)
        
        file_menu = menubar.addMenu("文件(&F)")
        file_menu.setStyleSheet("""
            QMenu {
                background-color: #ffffff;
                border: 1px solid #e0e0e0;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 30px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #E3F2FD;
                color: #1976D2;
            }
        """)
        
        export_action = QAction("📤 导出巡检报告(&E)", self)
        export_action.triggered.connect(self._export_report)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("🚪 退出(&X)", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        data_menu = menubar.addMenu("数据(&D)")
        data_menu.setStyleSheet(file_menu.styleSheet())
        
        refresh_action = QAction("🔄 刷新数据(&R)", self)
        refresh_action.triggered.connect(self._refresh_all)
        data_menu.addAction(refresh_action)
        
        sample_data_action = QAction("📝 重置模拟数据(&S)", self)
        sample_data_action.triggered.connect(self._reset_sample_data)
        data_menu.addAction(sample_data_action)
        
        help_menu = menubar.addMenu("帮助(&H)")
        help_menu.setStyleSheet(file_menu.styleSheet())
        
        about_action = QAction("ℹ️ 关于(&A)", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _setup_tool_bar(self):
        toolbar = QToolBar("主要工具")
        toolbar.setMovable(False)
        toolbar.setStyleSheet("""
            QToolBar {
                background-color: #ffffff;
                border-bottom: 1px solid #e0e0e0;
                padding: 5px;
                spacing: 10px;
            }
            QToolButton {
                background-color: #1976D2;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QToolButton:hover {
                background-color: #1565C0;
            }
        """)
        self.addToolBar(toolbar)
        
        refresh_action = QAction("🔄 刷新", self)
        refresh_action.triggered.connect(self._refresh_all)
        toolbar.addAction(refresh_action)
        
        toolbar.addSeparator()
        
        export_action = QAction("📤 导出报告", self)
        export_action.triggered.connect(self._export_report)
        toolbar.addAction(export_action)
    
    def _setup_cabinet_tab(self):
        layout = QVBoxLayout(self.cabinet_tab)
        layout.setContentsMargins(0, 0, 0, 0)
        
        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #E0E0E0;
                width: 3px;
            }
        """)
        
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)
        
        center_panel = self._create_center_panel()
        splitter.addWidget(center_panel)
        
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setSizes([280, 650, 320])
        
        layout.addWidget(splitter)
    
    def _create_left_panel(self) -> QWidget:
        panel = QWidget()
        panel.setMinimumWidth(250)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)
        
        status_group = QGroupBox("📈 状态统计")
        status_group.setStyleSheet("""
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
        status_layout = QVBoxLayout(status_group)
        status_layout.setSpacing(12)
        
        status_items = [
            ("total", "总格口数", "#1976D2", "📦"),
            ("occupied", "占用", "#4CAF50", "🟢"),
            ("free", "空闲", "#9E9E9E", "⚪"),
            ("low_battery", "低电", "#FF9800", "🟠"),
            ("stuck", "卡死", "#F44336", "🔴"),
            ("offline", "离线", "#616161", "⚫"),
        ]
        
        self.status_labels = {}
        
        for key, label, color, icon in status_items:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(10)
            
            icon_label = QLabel(icon)
            icon_label.setStyleSheet("font-size: 16px;")
            row_layout.addWidget(icon_label)
            
            text_label = QLabel(f"{label}:")
            text_label.setStyleSheet(f"font-size: 13px; color: #424242;")
            text_label.setMinimumWidth(60)
            row_layout.addWidget(text_label)
            
            count_label = QLabel("0")
            count_label.setStyleSheet(f"""
                font-weight: bold; 
                font-size: 16px; 
                color: {color};
                background-color: {color}15;
                padding: 3px 10px;
                border-radius: 4px;
            """)
            self.status_labels[key] = count_label
            row_layout.addWidget(count_label)
            row_layout.addStretch()
            
            status_layout.addLayout(row_layout)
        
        layout.addWidget(status_group)
        
        legend_group = QGroupBox("📋 状态说明")
        legend_group.setStyleSheet(status_group.styleSheet())
        legend_layout = QVBoxLayout(legend_group)
        legend_layout.setSpacing(8)
        
        legend_items = [
            ("🟢 绿色", "占用 - 正常使用"),
            ("⚪ 灰色", "空闲 - 可用"),
            ("🟠 橙色", "低电 - 需补货"),
            ("🔴 红色", "卡死 - 需处理"),
            ("⚫ 深灰", "离线 - 需重启"),
        ]
        
        for icon, desc in legend_items:
            item_label = QLabel(f"{icon}: {desc}")
            item_label.setStyleSheet("font-size: 12px; color: #616161;")
            legend_layout.addWidget(item_label)
        
        layout.addWidget(legend_group)
        layout.addStretch()
        
        return panel
    
    def _create_center_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        self.cabinet_info_frame = QFrame()
        self.cabinet_info_frame.setStyleSheet("""
            QFrame {
                background-color: #E3F2FD;
                border: 1px solid #BBDEFB;
                border-radius: 8px;
            }
            QLabel {
                background-color: transparent;
            }
        """)
        info_layout = QHBoxLayout(self.cabinet_info_frame)
        info_layout.setContentsMargins(20, 15, 20, 15)
        
        self.cabinet_name_label = QLabel("🏪 柜机: 未选择")
        self.cabinet_name_label.setStyleSheet("font-weight: bold; font-size: 15px; color: #1565C0;")
        info_layout.addWidget(self.cabinet_name_label)
        
        self.cabinet_status_label = QLabel()
        info_layout.addWidget(self.cabinet_status_label)
        info_layout.addStretch()
        
        self.cabinet_code_label = QLabel()
        self.cabinet_code_label.setStyleSheet("font-size: 13px; color: #546E7A;")
        info_layout.addWidget(self.cabinet_code_label)
        
        layout.addWidget(self.cabinet_info_frame)
        
        slots_group = QGroupBox("🔌 格口状态")
        slots_group.setStyleSheet("""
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
        slots_layout = QVBoxLayout(slots_group)
        
        scroll_slots = QScrollArea()
        scroll_slots.setWidgetResizable(True)
        scroll_slots.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #FAFAFA;
            }
        """)
        
        self.slots_container = QWidget()
        self.slots_grid = QGridLayout(self.slots_container)
        self.slots_grid.setSpacing(15)
        self.slots_grid.setContentsMargins(20, 20, 20, 20)
        
        scroll_slots.setWidget(self.slots_container)
        slots_layout.addWidget(scroll_slots)
        
        layout.addWidget(slots_group)
        
        return panel
    
    def _create_right_panel(self) -> QWidget:
        panel = QWidget()
        panel.setMinimumWidth(280)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        self.quick_action_panel = QuickActionPanel(self.db_manager)
        self.quick_action_panel.work_order_updated.connect(self._refresh_all)
        layout.addWidget(self.quick_action_panel)
        
        return panel
    
    def _setup_report_tab(self):
        layout = QVBoxLayout(self.report_tab)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QHBoxLayout
        
        controls_group = QGroupBox("📤 报告操作")
        controls_group.setStyleSheet("""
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
        controls_layout = QHBoxLayout(controls_group)
        controls_layout.setSpacing(15)
        
        refresh_btn = QPushButton("🔄 刷新记录")
        refresh_btn.setMinimumHeight(35)
        refresh_btn.clicked.connect(self._refresh_report_records)
        
        export_excel_btn = QPushButton("📊 导出Excel")
        export_excel_btn.setMinimumHeight(35)
        export_excel_btn.setProperty("class", "success")
        export_excel_btn.clicked.connect(lambda: self._export_report_to_file('excel'))
        
        export_csv_btn = QPushButton("📄 导出CSV")
        export_csv_btn.setMinimumHeight(35)
        export_csv_btn.setProperty("class", "secondary")
        export_csv_btn.clicked.connect(lambda: self._export_report_to_file('csv'))
        
        controls_layout.addWidget(refresh_btn)
        controls_layout.addWidget(export_excel_btn)
        controls_layout.addWidget(export_csv_btn)
        controls_layout.addStretch()
        
        layout.addWidget(controls_group)
        
        self.report_table = QTableWidget()
        self.report_table.setStyleSheet("""
            QTableWidget {
                background-color: #ffffff;
                border: 1px solid #e0e0e0;
                border-radius: 6px;
                gridline-color: #f0f0f0;
                selection-background-color: #E3F2FD;
                selection-color: #333333;
            }
            QTableWidget::item {
                padding: 10px 5px;
                border-bottom: 1px solid #f5f5f5;
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD;
            }
            QHeaderView::section {
                background-color: #1976D2;
                color: white;
                padding: 12px 5px;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-right: 1px solid #1565C0;
            }
            QHeaderView::section:last {
                border-right: none;
            }
        """)
        self.report_table.setColumnCount(12)
        self.report_table.setHorizontalHeaderLabels([
            "ID", "巡检时间", "门店", "柜机", "巡检人", "总格口",
            "占用", "空闲", "低电", "卡死", "离线", "备注"
        ])
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.report_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.report_table.setColumnWidth(0, 60)
        self.report_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.report_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.report_table.setAlternatingRowColors(True)
        
        layout.addWidget(self.report_table)
        
        self._refresh_report_records()
    
    def _init_data(self):
        if self.db_manager.is_database_empty():
            from utils.sample_data import create_sample_data
            create_sample_data(self.db_manager)
            self._refresh_all()
            self.status_bar.showMessage("系统已初始化模拟数据 - 请选择门店和柜机")
    
    def _on_store_selected(self, store_id: int):
        self.current_store_id = store_id
        self.current_cabinet_id = None
        self.selected_slot = None
        self.cabinet_selector.set_store_id(store_id)
        self.work_order_tab.set_store_id(store_id)
        self.quick_action_panel.set_store_id(store_id)
        self._clear_cabinet_view()
        self.status_bar.showMessage(f"已选择门店")
    
    def _on_cabinet_selected(self, cabinet_id: int):
        self.current_cabinet_id = cabinet_id
        self.selected_slot = None
        self.quick_action_panel.set_cabinet_id(cabinet_id)
        self._refresh_cabinet_view()
        self.status_bar.showMessage(f"已选择柜机")
    
    def _clear_cabinet_view(self):
        self.cabinet_name_label.setText("🏪 柜机: 未选择")
        self.cabinet_status_label.setText("")
        self.cabinet_code_label.setText("")
        
        for key in self.status_labels:
            self.status_labels[key].setText("0")
        
        for i in reversed(range(self.slots_grid.count())):
            self.slots_grid.itemAt(i).widget().setParent(None)
        
        self.slot_cards = []
    
    def _refresh_cabinet_view(self):
        if not self.current_cabinet_id:
            return
        
        cabinets = self.db_manager.get_cabinets_by_store(self.current_store_id)
        cabinet = next((c for c in cabinets if c.id == self.current_cabinet_id), None)
        
        if cabinet:
            status_text = "在线" if cabinet.online_status else "离线"
            status_color = "#4CAF50" if cabinet.online_status else "#F44336"
            status_icon = "🟢" if cabinet.online_status else "🔴"
            
            self.cabinet_name_label.setText(f"🏪 柜机: {cabinet.name}")
            self.cabinet_status_label.setText(
                f"<span style='font-weight: bold; font-size: 14px; color: {status_color};'>{status_icon} {status_text}</span>"
            )
            self.cabinet_code_label.setText(f"编号: {cabinet.cabinet_code}")
        
        summary = self.db_manager.get_cabinet_status_summary(self.current_cabinet_id)
        for key, label in self.status_labels.items():
            label.setText(str(summary.get(key, 0)))
        
        slots = self.db_manager.get_slots_by_cabinet(self.current_cabinet_id)
        
        for i in reversed(range(self.slots_grid.count())):
            self.slots_grid.itemAt(i).widget().setParent(None)
        
        self.slot_cards = []
        
        cols = 4
        for idx, slot in enumerate(slots):
            row = idx // cols
            col = idx % cols
            slot_card = SlotCard(slot)
            slot_card.work_order_created.connect(self._create_work_order_from_slot)
            slot_card.slot_clicked.connect(self._on_slot_clicked)
            self.slots_grid.addWidget(slot_card, row, col)
            self.slot_cards.append(slot_card)
    
    def _on_slot_clicked(self, slot: Slot):
        for card in self.slot_cards:
            if card.slot and card.slot.id == slot.id:
                card.set_selected(True)
            else:
                card.set_selected(False)
        
        self.selected_slot = slot
        self.quick_action_panel.set_selected_slot(slot)
    
    def _create_work_order_from_slot(self, slot_id: int, order_type: str):
        if not self.current_store_id:
            return
        
        slots = self.db_manager.get_slots_by_cabinet(self.current_cabinet_id)
        slot = next((s for s in slots if s.id == slot_id), None)
        
        if not slot:
            return
        
        work_order = WorkOrder(
            store_id=self.current_store_id,
            cabinet_id=self.current_cabinet_id,
            slot_id=slot_id,
            order_type=order_type,
            description=f"格口 #{slot.slot_number:02d} - {slot.status}"
        )
        
        self.db_manager.add_work_order(work_order)
        QMessageBox.information(self, "成功", f"已为格口 #{slot.slot_number:02d} 创建 {order_type} 工单")
        self._refresh_all()
    
    def _refresh_all(self):
        self.store_selector.refresh_stores()
        if self.current_store_id:
            self.cabinet_selector.refresh_cabinets()
        if self.current_cabinet_id:
            self._refresh_cabinet_view()
        self.work_order_tab.refresh_work_orders()
        self.quick_action_panel.refresh_pending_orders()
        self._refresh_report_records()
        self.status_bar.showMessage("数据已刷新")
    
    def _refresh_report_records(self):
        records = self.db_manager.get_inspection_records()
        self.report_table.setRowCount(len(records))
        
        stores = {s.id: s.name for s in self.db_manager.get_all_stores()}
        
        for row, record in enumerate(records):
            self.report_table.setItem(row, 0, QTableWidgetItem(str(record.id)))
            
            time_str = record.inspection_time.strftime("%Y-%m-%d %H:%M") if record.inspection_time else ""
            self.report_table.setItem(row, 1, QTableWidgetItem(time_str))
            
            store_name = stores.get(record.store_id, "-")
            self.report_table.setItem(row, 2, QTableWidgetItem(store_name))
            self.report_table.setItem(row, 3, QTableWidgetItem(str(record.cabinet_id) if record.cabinet_id else "-"))
            self.report_table.setItem(row, 4, QTableWidgetItem(record.inspector or "-"))
            self.report_table.setItem(row, 5, QTableWidgetItem(str(record.total_slots)))
            self.report_table.setItem(row, 6, QTableWidgetItem(str(record.occupied_count)))
            self.report_table.setItem(row, 7, QTableWidgetItem(str(record.free_count)))
            self.report_table.setItem(row, 8, QTableWidgetItem(str(record.low_battery_count)))
            self.report_table.setItem(row, 9, QTableWidgetItem(str(record.stuck_count)))
            self.report_table.setItem(row, 10, QTableWidgetItem(str(record.offline_count)))
            self.report_table.setItem(row, 11, QTableWidgetItem(record.remark or "-"))
        
        self.report_table.resizeRowsToContents()
    
    def _export_report(self):
        self._export_report_to_file('excel')
    
    def _export_report_to_file(self, export_type: str):
        if export_type == 'excel':
            file_filter = "Excel文件 (*.xlsx)"
            default_ext = ".xlsx"
        else:
            file_filter = "CSV文件 (*.csv)"
            default_ext = ".csv"
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存巡检报告", "", file_filter
        )
        
        if not file_path:
            return
        
        if not file_path.endswith(default_ext):
            file_path += default_ext
        
        try:
            exporter = ReportExporter(self.db_manager)
            if export_type == 'excel':
                exporter.export_to_excel(file_path, self.current_store_id)
            else:
                exporter.export_to_csv(file_path, self.current_store_id)
            
            QMessageBox.information(self, "成功", f"报告已导出到:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
    
    def _reset_sample_data(self):
        reply = QMessageBox.question(
            self, "确认",
            "这将删除现有数据并重新创建模拟数据。确定继续吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        import os
        db_path = self.db_manager.db_path
        if os.path.exists(db_path):
            os.remove(db_path)
        
        self.db_manager = DatabaseManager()
        from utils.sample_data import create_sample_data
        create_sample_data(self.db_manager)
        
        self.current_store_id = None
        self.current_cabinet_id = None
        self.selected_slot = None
        self._clear_cabinet_view()
        self.store_selector.refresh_stores()
        self.work_order_tab.set_store_id(None)
        self.quick_action_panel.set_store_id(None)
        self._refresh_report_records()
        
        QMessageBox.information(self, "完成", "数据已重置！请重新选择门店和柜机。")
    
    def _show_about(self):
        QMessageBox.about(
            self, "关于",
            "🔋 共享充电宝柜机巡检系统\n\n"
            "版本: 2.0.0\n"
            "技术: Python + PySide6 + SQLite\n\n"
            "功能:\n"
            "- 按门店查看柜机状态\n"
            "- 格口卡片展示各种状态（占用/空闲/低电/卡死/离线）\n"
            "- 异常工单管理（开锁/重启/补货/换机/完成）\n"
            "- 巡检报告导出（Excel/CSV）"
        )
