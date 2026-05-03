import csv
from datetime import datetime
from typing import Optional
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from database import DatabaseManager
from database.models import WorkOrderStatus


class ReportExporter:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def export_to_excel(self, file_path: str, store_id: Optional[int] = None):
        wb = Workbook()
        
        ws_summary = wb.active
        ws_summary.title = "巡检概览"
        self._create_summary_sheet(ws_summary, store_id)
        
        ws_records = wb.create_sheet("巡检记录")
        self._create_records_sheet(ws_records, store_id)
        
        ws_orders = wb.create_sheet("工单记录")
        self._create_work_orders_sheet(ws_orders, store_id)
        
        wb.save(file_path)
    
    def export_to_csv(self, file_path: str, store_id: Optional[int] = None):
        records = self.db_manager.get_inspection_records(store_id=store_id)
        
        with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow([
                'ID', '巡检时间', '门店ID', '柜机ID', '巡检人',
                '总格口', '占用', '空闲', '低电', '卡死', '离线',
                '创建工单', '完成工单', '备注'
            ])
            
            for record in records:
                writer.writerow([
                    record.id,
                    record.inspection_time.strftime('%Y-%m-%d %H:%M:%S') if record.inspection_time else '',
                    record.store_id,
                    record.cabinet_id or '',
                    record.inspector or '',
                    record.total_slots,
                    record.occupied_count,
                    record.free_count,
                    record.low_battery_count,
                    record.stuck_count,
                    record.offline_count,
                    record.work_orders_created,
                    record.work_orders_completed,
                    record.remark or ''
                ])
    
    def _create_summary_sheet(self, ws, store_id: Optional[int]):
        header_font = Font(bold=True, size=14)
        title_font = Font(bold=True, size=12)
        normal_font = Font(size=11)
        center_align = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font_white = Font(bold=True, size=12, color="FFFFFF")
        
        ws['A1'] = "共享充电宝柜机巡检报告"
        ws['A1'].font = header_font
        ws.merge_cells('A1:F1')
        ws['A1'].alignment = center_align
        
        ws['A3'] = f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws.merge_cells('A3:F3')
        
        ws['A5'] = "状态统计"
        ws['A5'].font = title_font
        ws.merge_cells('A5:B5')
        
        headers = ['指标', '数量']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=6, column=col, value=header)
            cell.font = header_font_white
            cell.fill = header_fill
            cell.alignment = center_align
            cell.border = thin_border
        
        stores = self.db_manager.get_all_stores()
        total_stats = {
            'total': 0,
            'occupied': 0,
            'free': 0,
            'low_battery': 0,
            'stuck': 0,
            'offline': 0,
            'error': 0
        }
        
        for store in stores:
            if store_id and store.id != store_id:
                continue
            cabinets = self.db_manager.get_cabinets_by_store(store.id)
            for cabinet in cabinets:
                summary = self.db_manager.get_cabinet_status_summary(cabinet.id)
                for key in total_stats:
                    total_stats[key] += summary.get(key, 0)
        
        stats_data = [
            ('总格口数', total_stats['total']),
            ('占用', total_stats['occupied']),
            ('空闲', total_stats['free']),
            ('低电', total_stats['low_battery']),
            ('卡死', total_stats['stuck']),
            ('离线', total_stats['offline']),
            ('故障', total_stats['error']),
        ]
        
        for row, (label, value) in enumerate(stats_data, 7):
            ws.cell(row=row, column=1, value=label).font = normal_font
            ws.cell(row=row, column=1).border = thin_border
            ws.cell(row=row, column=2, value=value).font = normal_font
            ws.cell(row=row, column=2).border = thin_border
            ws.cell(row=row, column=2).alignment = center_align
        
        work_orders = self.db_manager.get_work_orders(store_id=store_id)
        pending_count = sum(1 for o in work_orders if o.status == WorkOrderStatus.PENDING.value)
        processing_count = sum(1 for o in work_orders if o.status == WorkOrderStatus.PROCESSING.value)
        completed_count = sum(1 for o in work_orders if o.status == WorkOrderStatus.COMPLETED.value)
        
        ws['A16'] = "工单统计"
        ws['A16'].font = title_font
        ws.merge_cells('A16:B16')
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=17, column=col, value=header)
            cell.font = header_font_white
            cell.fill = header_fill
            cell.alignment = center_align
            cell.border = thin_border
        
        order_stats = [
            ('待处理', pending_count),
            ('处理中', processing_count),
            ('已完成', completed_count),
            ('总计', len(work_orders)),
        ]
        
        for row, (label, value) in enumerate(order_stats, 18):
            ws.cell(row=row, column=1, value=label).font = normal_font
            ws.cell(row=row, column=1).border = thin_border
            ws.cell(row=row, column=2, value=value).font = normal_font
            ws.cell(row=row, column=2).border = thin_border
            ws.cell(row=row, column=2).alignment = center_align
        
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 15
    
    def _create_records_sheet(self, ws, store_id: Optional[int]):
        records = self.db_manager.get_inspection_records(store_id=store_id)
        stores = {s.id: s.name for s in self.db_manager.get_all_stores()}
        
        headers = [
            'ID', '巡检时间', '门店', '柜机ID', '巡检人',
            '总格口', '占用', '空闲', '低电', '卡死', '离线',
            '创建工单', '完成工单', '备注'
        ]
        
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        center_align = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_align
            cell.border = thin_border
        
        for row_idx, record in enumerate(records, 2):
            row_data = [
                record.id,
                record.inspection_time.strftime('%Y-%m-%d %H:%M:%S') if record.inspection_time else '',
                stores.get(record.store_id, '-'),
                record.cabinet_id or '',
                record.inspector or '',
                record.total_slots,
                record.occupied_count,
                record.free_count,
                record.low_battery_count,
                record.stuck_count,
                record.offline_count,
                record.work_orders_created,
                record.work_orders_completed,
                record.remark or ''
            ]
            
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.alignment = center_align
                cell.border = thin_border
        
        col_widths = [8, 20, 20, 10, 12, 8, 8, 8, 8, 8, 8, 10, 10, 30]
        for i, width in enumerate(col_widths, 1):
            ws.column_dimensions[chr(64 + i)].width = width
    
    def _create_work_orders_sheet(self, ws, store_id: Optional[int]):
        work_orders = self.db_manager.get_work_orders(store_id=store_id)
        stores = {s.id: s.name for s in self.db_manager.get_all_stores()}
        
        headers = [
            '工单ID', '门店', '柜机ID', '格口ID', '工单类型',
            '描述', '状态', '操作人', '备注', '创建时间', '完成时间'
        ]
        
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
        center_align = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_align
            cell.border = thin_border
        
        for row_idx, order in enumerate(work_orders, 2):
            row_data = [
                order.id,
                stores.get(order.store_id, '-'),
                order.cabinet_id or '',
                order.slot_id or '',
                order.order_type,
                order.description or '',
                order.status,
                order.operator or '',
                order.remark or '',
                order.created_at.strftime('%Y-%m-%d %H:%M:%S') if order.created_at else '',
                order.completed_at.strftime('%Y-%m-%d %H:%M:%S') if order.completed_at else ''
            ]
            
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.alignment = center_align
                cell.border = thin_border
        
        col_widths = [8, 20, 10, 10, 12, 30, 10, 12, 25, 20, 20]
        for i, width in enumerate(col_widths, 1):
            ws.column_dimensions[chr(64 + i)].width = width
