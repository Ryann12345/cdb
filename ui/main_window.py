from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                                QTabWidget, QGroupBox, QLabel, QScrollArea, QGridLayout,
                                QSplitter, QMessageBox, QStatusBar, QToolBar, QMenuBar,
                                QMenu, QFileDialog, QDialog)
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from database import DatabaseManager
from database.models import (Store, Cabinet, Slot, WorkOrder, InspectionRecord,
                             SlotStatus, WorkOrderStatus, WorkOrderType)
from ui.store_selector import StoreSelector
from ui.cabinet_selector import CabinetSelector
from ui.slot_card import SlotCard
from ui.work_order_panel import WorkOrderPanel
from utils.exporter import ReportExporter


class MainWindow(QMainWindow):
    def __init__(self, db_manager: DatabaseManager = None):
        super().__init__()
        self.db_manager = db_manager or DatabaseManager()
        self.current_store_id = None
        self.current_cabinet_id = None
        self._setup_ui()
        self._setup_menu_bar()
        self._setup_tool_bar()
    
    def _setup_ui(self):
        self.setWindowTitle("共享充电宝柜机巡检系统")
        self.setMinimumSize(1200, 800)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        selector_group = QGroupBox("导航选择")
        selector_layout = QHBoxLayout(selector_group)
        
        self.store_selector = StoreSelector(self.db_manager)
        self.store_selector.store_selected.connect(self._on_store_selected)
        
        self.cabinet_selector = CabinetSelector(self.db_manager)
        self.cabinet_selector.cabinet_selected.connect(self._on_cabinet_selected)
        
        selector_layout.addWidget(self.store_selector)
        selector_layout.addWidget(self.cabinet_selector)
        
        main_layout.addWidget(selector_group)
        
        self.tab_widget = QTabWidget()
        
        self.cabinet_tab = QWidget()
        self._setup_cabinet_tab()
        self.tab_widget.addTab(self.cabinet_tab, "柜机状态")
        
        self.work_order_tab = WorkOrderPanel(self.db_manager)
        self.work_order_tab.work_order_updated.connect(self._refresh_all)
        self.tab_widget.addTab(self.work_order_tab, "工单管理")
        
        self.report_tab = QWidget()
        self._setup_report_tab()
        self.tab_widget.addTab(self.report_tab, "巡检报告")
        
        main_layout.addWidget(self.tab_widget)
        
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")
    
    def _setup_menu_bar(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("文件(&F)")
        
        export_action = QAction("导出巡检报告(&E)", self)
        export_action.triggered.connect(self._export_report)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出(&X)", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        data_menu = menubar.addMenu("数据(&D)")
        
        refresh_action = QAction("刷新数据(&R)", self)
        refresh_action.triggered.connect(self._refresh_all)
        data_menu.addAction(refresh_action)
        
        sample_data_action = QAction("创建模拟数据(&S)", self)
        sample_data_action.triggered.connect(self._create_sample_data)
        data_menu.addAction(sample_data_action)
        
        help_menu = menubar.addMenu("帮助(&H)")
        
        about_action = QAction("关于(&A)", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _setup_tool_bar(self):
        toolbar = QToolBar("主要工具")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        refresh_action = QAction("刷新", self)
        refresh_action.triggered.connect(self._refresh_all)
        toolbar.addAction(refresh_action)
        
        toolbar.addSeparator()
        
        export_action = QAction("导出报告", self)
        export_action.triggered.connect(self._export_report)
        toolbar.addAction(export_action)
    
    def _setup_cabinet_tab(self):
        layout = QVBoxLayout(self.cabinet_tab)
        layout.setContentsMargins(0, 0, 0, 0)
        
        splitter = QSplitter(Qt.Horizontal)
        
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(10, 10, 10, 10)
        
        self.status_summary_group = QGroupBox("状态统计")
        summary_layout = QVBoxLayout(self.status_summary_group)
        
        self.status_labels = {}
        statuses = [
            ("total", "总格口数", "#2196F3"),
            ("occupied", "占用", "#4CAF50"),
            ("free", "空闲", "#9E9E9E"),
            ("low_battery", "低电", "#FF9800"),
            ("stuck", "卡死", "#F44336"),
            ("offline", "离线", "#616161"),
            ("error", "故障", "#9C27B0"),
        ]
        
        for key, label, color in statuses:
            row_layout = QHBoxLayout()
            status_label = QLabel(f"{label}:")
            status_label.setMinimumWidth(80)
            count_label = QLabel("0")
            count_label.setStyleSheet(f"font-weight: bold; color: {color}; font-size: 16px;")
            self.status_labels[key] = count_label
            row_layout.addWidget(status_label)
            row_layout.addWidget(count_label)
            row_layout.addStretch()
            summary_layout.addLayout(row_layout)
        
        left_layout.addWidget(self.status_summary_group)
        left_layout.addStretch()
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(left_widget)
        scroll_area.setMaximumWidth(250)
        
        splitter.addWidget(scroll_area)
        
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(10, 10, 10, 10)
        
        self.cabinet_info_group = QGroupBox("柜机详情")
        info_layout = QHBoxLayout(self.cabinet_info_group)
        
        self.cabinet_name_label = QLabel("柜机: 未选择")
        self.cabinet_name_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        info_layout.addWidget(self.cabinet_name_label)
        
        self.cabinet_status_label = QLabel()
        info_layout.addWidget(self.cabinet_status_label)
        info_layout.addStretch()
        
        right_layout.addWidget(self.cabinet_info_group)
        
        slots_group = QGroupBox("格口状态")
        slots_layout = QVBoxLayout(slots_group)
        
        scroll_slots = QScrollArea()
        scroll_slots.setWidgetResizable(True)
        
        self.slots_container = QWidget()
        self.slots_grid = QGridLayout(self.slots_container)
        self.slots_grid.setSpacing(10)
        self.slots_grid.setContentsMargins(10, 10, 10, 10)
        
        scroll_slots.setWidget(self.slots_container)
        slots_layout.addWidget(scroll_slots)
        
        right_layout.addWidget(slots_group)
        
        splitter.addWidget(right_widget)
        splitter.setSizes([200, 800])
        
        layout.addWidget(splitter)
    
    def _setup_report_tab(self):
        layout = QVBoxLayout(self.report_tab)
        layout.setContentsMargins(10, 10, 10, 10)
        
        from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QHBoxLayout
        
        controls_group = QGroupBox("报告操作")
        controls_layout = QHBoxLayout(controls_group)
        
        refresh_btn = QPushButton("刷新记录")
        refresh_btn.clicked.connect(self._refresh_report_records)
        
        export_excel_btn = QPushButton("导出Excel")
        export_excel_btn.clicked.connect(lambda: self._export_report_to_file('excel'))
        
        export_csv_btn = QPushButton("导出CSV")
        export_csv_btn.clicked.connect(lambda: self._export_report_to_file('csv'))
        
        controls_layout.addWidget(refresh_btn)
        controls_layout.addWidget(export_excel_btn)
        controls_layout.addWidget(export_csv_btn)
        controls_layout.addStretch()
        
        layout.addWidget(controls_group)
        
        self.report_table = QTableWidget()
        self.report_table.setColumnCount(12)
        self.report_table.setHorizontalHeaderLabels([
            "ID", "巡检时间", "门店", "柜机", "巡检人", "总格口",
            "占用", "空闲", "低电", "卡死", "离线", "备注"
        ])
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.report_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.report_table.setColumnWidth(0, 50)
        self.report_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.report_table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        layout.addWidget(self.report_table)
        
        self._refresh_report_records()
    
    def _on_store_selected(self, store_id: int):
        self.current_store_id = store_id
        self.cabinet_selector.set_store_id(store_id)
        self.work_order_tab.set_store_id(store_id)
        self.status_bar.showMessage(f"已选择门店 ID: {store_id}")
    
    def _on_cabinet_selected(self, cabinet_id: int):
        self.current_cabinet_id = cabinet_id
        self._refresh_cabinet_view()
        self.status_bar.showMessage(f"已选择柜机 ID: {cabinet_id}")
    
    def _refresh_cabinet_view(self):
        if not self.current_cabinet_id:
            return
        
        cabinets = self.db_manager.get_cabinets_by_store(self.current_store_id)
        cabinet = next((c for c in cabinets if c.id == self.current_cabinet_id), None)
        
        if cabinet:
            status_text = "在线" if cabinet.online_status else "离线"
            status_color = "#4CAF50" if cabinet.online_status else "#F44336"
            self.cabinet_name_label.setText(f"柜机: {cabinet.name} ({cabinet.cabinet_code})")
            self.cabinet_status_label.setText(f"状态: <span style='color: {status_color}; font-weight: bold;'>{status_text}</span>")
        
        summary = self.db_manager.get_cabinet_status_summary(self.current_cabinet_id)
        for key, label in self.status_labels.items():
            label.setText(str(summary.get(key, 0)))
        
        slots = self.db_manager.get_slots_by_cabinet(self.current_cabinet_id)
        
        for i in reversed(range(self.slots_grid.count())):
            self.slots_grid.itemAt(i).widget().setParent(None)
        
        cols = 6
        for idx, slot in enumerate(slots):
            row = idx // cols
            col = idx % cols
            slot_card = SlotCard(slot)
            slot_card.work_order_created.connect(self._create_work_order_from_slot)
            slot_card.slot_double_clicked.connect(self._on_slot_double_clicked)
            self.slots_grid.addWidget(slot_card, row, col)
    
    def _create_work_order_from_slot(self, slot_id: int):
        slots = self.db_manager.get_slots_by_cabinet(self.current_cabinet_id)
        slot = next((s for s in slots if s.id == slot_id), None)
        
        if not slot:
            return
        
        work_order = WorkOrder(
            store_id=self.current_store_id,
            cabinet_id=self.current_cabinet_id,
            slot_id=slot_id,
            order_type=WorkOrderType.UNLOCK.value,
            description=f"格口 {slot.slot_number} 需要处理，当前状态: {slot.status}"
        )
        
        self.db_manager.add_work_order(work_order)
        QMessageBox.information(self, "成功", f"已为格口 {slot.slot_number} 创建工单")
        self._refresh_all()
    
    def _on_slot_double_clicked(self, slot_id: int):
        self._create_work_order_from_slot(slot_id)
    
    def _refresh_all(self):
        self.store_selector.refresh_stores()
        if self.current_store_id:
            self.cabinet_selector.refresh_cabinets()
        if self.current_cabinet_id:
            self._refresh_cabinet_view()
        self.work_order_tab.refresh_work_orders()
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
    
    def _create_sample_data(self):
        reply = QMessageBox.question(
            self, "确认",
            "这将创建模拟数据用于测试。确定继续吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        from utils.sample_data import create_sample_data
        create_sample_data(self.db_manager)
        
        self._refresh_all()
        QMessageBox.information(self, "完成", "模拟数据已创建！请选择门店和柜机查看效果。")
    
    def _show_about(self):
        QMessageBox.about(
            self, "关于",
            "共享充电宝柜机巡检系统\n\n"
            "版本: 1.0.0\n"
            "技术: Python + PySide6 + SQLite\n\n"
            "功能:\n"
            "- 按门店查看柜机状态\n"
            "- 格口卡片展示各种状态\n"
            "- 异常工单管理\n"
            "- 巡检报告导出"
        )
