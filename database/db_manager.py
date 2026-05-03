import sqlite3
import os
from datetime import datetime
from typing import List, Optional, Tuple
from .models import Store, Cabinet, Slot, WorkOrder, InspectionRecord, SlotStatus, WorkOrderStatus


class DatabaseManager:
    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'cabinet.db')
        self.db_path = db_path
        self._ensure_data_directory()
        self._init_database()
    
    def _ensure_data_directory(self):
        data_dir = os.path.dirname(self.db_path)
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
    
    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                address TEXT,
                contact_person TEXT,
                contact_phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cabinets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_id INTEGER NOT NULL,
                cabinet_code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                location TEXT,
                total_slots INTEGER DEFAULT 12,
                online_status INTEGER DEFAULT 1,
                last_heartbeat TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (store_id) REFERENCES stores (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS slots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cabinet_id INTEGER NOT NULL,
                slot_number INTEGER NOT NULL,
                status TEXT DEFAULT '空闲',
                battery_level INTEGER DEFAULT 100,
                power_bank_id TEXT,
                last_check TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (cabinet_id) REFERENCES cabinets (id),
                UNIQUE (cabinet_id, slot_number)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS work_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_id INTEGER NOT NULL,
                cabinet_id INTEGER,
                slot_id INTEGER,
                order_type TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT '待处理',
                operator TEXT,
                remark TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                FOREIGN KEY (store_id) REFERENCES stores (id),
                FOREIGN KEY (cabinet_id) REFERENCES cabinets (id),
                FOREIGN KEY (slot_id) REFERENCES slots (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inspection_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_id INTEGER NOT NULL,
                cabinet_id INTEGER,
                inspector TEXT,
                inspection_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                total_slots INTEGER DEFAULT 0,
                occupied_count INTEGER DEFAULT 0,
                free_count INTEGER DEFAULT 0,
                low_battery_count INTEGER DEFAULT 0,
                stuck_count INTEGER DEFAULT 0,
                offline_count INTEGER DEFAULT 0,
                work_orders_created INTEGER DEFAULT 0,
                work_orders_completed INTEGER DEFAULT 0,
                remark TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (store_id) REFERENCES stores (id),
                FOREIGN KEY (cabinet_id) REFERENCES cabinets (id)
            )
        ''')
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_cabinets_store_id ON cabinets (store_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_slots_cabinet_id ON slots (cabinet_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_work_orders_store_id ON work_orders (store_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_work_orders_status ON work_orders (status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_inspection_records_store_id ON inspection_records (store_id)')
        
        conn.commit()
        conn.close()
    
    def add_store(self, store: Store) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute('''
            INSERT INTO stores (name, address, contact_person, contact_phone, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (store.name, store.address, store.contact_person, store.contact_phone, now, now))
        store_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return store_id
    
    def get_all_stores(self) -> List[Store]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM stores ORDER BY name')
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_store(row) for row in rows]
    
    def _row_to_store(self, row: sqlite3.Row) -> Store:
        return Store(
            id=row['id'],
            name=row['name'],
            address=row['address'],
            contact_person=row['contact_person'],
            contact_phone=row['contact_phone'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
            updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None
        )
    
    def add_cabinet(self, cabinet: Cabinet) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute('''
            INSERT INTO cabinets (store_id, cabinet_code, name, location, total_slots, 
                                  online_status, last_heartbeat, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (cabinet.store_id, cabinet.cabinet_code, cabinet.name, cabinet.location,
              cabinet.total_slots, 1 if cabinet.online_status else 0,
              cabinet.last_heartbeat.isoformat() if cabinet.last_heartbeat else None,
              now, now))
        cabinet_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return cabinet_id
    
    def get_cabinets_by_store(self, store_id: int) -> List[Cabinet]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM cabinets WHERE store_id = ? ORDER BY name', (store_id,))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_cabinet(row) for row in rows]
    
    def _row_to_cabinet(self, row: sqlite3.Row) -> Cabinet:
        return Cabinet(
            id=row['id'],
            store_id=row['store_id'],
            cabinet_code=row['cabinet_code'],
            name=row['name'],
            location=row['location'],
            total_slots=row['total_slots'],
            online_status=row['online_status'] == 1,
            last_heartbeat=datetime.fromisoformat(row['last_heartbeat']) if row['last_heartbeat'] else None,
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
            updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None
        )
    
    def add_slot(self, slot: Slot) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute('''
            INSERT INTO slots (cabinet_id, slot_number, status, battery_level, power_bank_id, 
                              last_check, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (slot.cabinet_id, slot.slot_number, slot.status, slot.battery_level,
              slot.power_bank_id, slot.last_check.isoformat() if slot.last_check else None,
              now, now))
        slot_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return slot_id
    
    def get_slots_by_cabinet(self, cabinet_id: int) -> List[Slot]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM slots WHERE cabinet_id = ? ORDER BY slot_number', (cabinet_id,))
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_slot(row) for row in rows]
    
    def _row_to_slot(self, row: sqlite3.Row) -> Slot:
        return Slot(
            id=row['id'],
            cabinet_id=row['cabinet_id'],
            slot_number=row['slot_number'],
            status=row['status'],
            battery_level=row['battery_level'],
            power_bank_id=row['power_bank_id'],
            last_check=datetime.fromisoformat(row['last_check']) if row['last_check'] else None,
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
            updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None
        )
    
    def update_slot_status(self, slot_id: int, status: str, battery_level: int = None):
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        if battery_level is not None:
            cursor.execute('''
                UPDATE slots SET status = ?, battery_level = ?, last_check = ?, updated_at = ?
                WHERE id = ?
            ''', (status, battery_level, now, now, slot_id))
        else:
            cursor.execute('''
                UPDATE slots SET status = ?, last_check = ?, updated_at = ?
                WHERE id = ?
            ''', (status, now, now, slot_id))
        conn.commit()
        conn.close()
    
    def add_work_order(self, work_order: WorkOrder) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute('''
            INSERT INTO work_orders (store_id, cabinet_id, slot_id, order_type, description,
                                    status, operator, remark, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (work_order.store_id, work_order.cabinet_id, work_order.slot_id,
              work_order.order_type, work_order.description, work_order.status,
              work_order.operator, work_order.remark, now, now))
        order_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return order_id
    
    def get_work_orders(self, store_id: int = None, status: str = None) -> List[WorkOrder]:
        conn = self._get_connection()
        cursor = conn.cursor()
        query = 'SELECT * FROM work_orders WHERE 1=1'
        params = []
        if store_id:
            query += ' AND store_id = ?'
            params.append(store_id)
        if status:
            query += ' AND status = ?'
            params.append(status)
        query += ' ORDER BY created_at DESC'
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_work_order(row) for row in rows]
    
    def _row_to_work_order(self, row: sqlite3.Row) -> WorkOrder:
        return WorkOrder(
            id=row['id'],
            store_id=row['store_id'],
            cabinet_id=row['cabinet_id'],
            slot_id=row['slot_id'],
            order_type=row['order_type'],
            description=row['description'],
            status=row['status'],
            operator=row['operator'],
            remark=row['remark'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
            updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None,
            completed_at=datetime.fromisoformat(row['completed_at']) if row['completed_at'] else None
        )
    
    def update_work_order_status(self, order_id: int, status: str, operator: str = None, remark: str = None):
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        updates = ['status = ?', 'updated_at = ?']
        params = [status, now]
        if operator:
            updates.append('operator = ?')
            params.append(operator)
        if remark:
            updates.append('remark = ?')
            params.append(remark)
        if status == WorkOrderStatus.COMPLETED.value:
            updates.append('completed_at = ?')
            params.append(now)
        params.append(order_id)
        query = f'UPDATE work_orders SET {", ".join(updates)} WHERE id = ?'
        cursor.execute(query, params)
        conn.commit()
        conn.close()
    
    def add_inspection_record(self, record: InspectionRecord) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute('''
            INSERT INTO inspection_records (store_id, cabinet_id, inspector, inspection_time,
                                            total_slots, occupied_count, free_count, low_battery_count,
                                            stuck_count, offline_count, work_orders_created,
                                            work_orders_completed, remark, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (record.store_id, record.cabinet_id, record.inspector,
              record.inspection_time.isoformat() if record.inspection_time else now,
              record.total_slots, record.occupied_count, record.free_count,
              record.low_battery_count, record.stuck_count, record.offline_count,
              record.work_orders_created, record.work_orders_completed, record.remark, now))
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return record_id
    
    def get_inspection_records(self, store_id: int = None, cabinet_id: int = None) -> List[InspectionRecord]:
        conn = self._get_connection()
        cursor = conn.cursor()
        query = 'SELECT * FROM inspection_records WHERE 1=1'
        params = []
        if store_id:
            query += ' AND store_id = ?'
            params.append(store_id)
        if cabinet_id:
            query += ' AND cabinet_id = ?'
            params.append(cabinet_id)
        query += ' ORDER BY inspection_time DESC'
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_inspection_record(row) for row in rows]
    
    def _row_to_inspection_record(self, row: sqlite3.Row) -> InspectionRecord:
        return InspectionRecord(
            id=row['id'],
            store_id=row['store_id'],
            cabinet_id=row['cabinet_id'],
            inspector=row['inspector'],
            inspection_time=datetime.fromisoformat(row['inspection_time']) if row['inspection_time'] else None,
            total_slots=row['total_slots'],
            occupied_count=row['occupied_count'],
            free_count=row['free_count'],
            low_battery_count=row['low_battery_count'],
            stuck_count=row['stuck_count'],
            offline_count=row['offline_count'],
            work_orders_created=row['work_orders_created'],
            work_orders_completed=row['work_orders_completed'],
            remark=row['remark'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None
        )
    
    def get_cabinet_status_summary(self, cabinet_id: int) -> dict:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT status, COUNT(*) as count FROM slots WHERE cabinet_id = ? GROUP BY status
        ''', (cabinet_id,))
        rows = cursor.fetchall()
        conn.close()
        summary = {
            'total': 0,
            'occupied': 0,
            'free': 0,
            'low_battery': 0,
            'stuck': 0,
            'offline': 0,
            'error': 0
        }
        for row in rows:
            status = row['status']
            count = row['count']
            summary['total'] += count
            if status == SlotStatus.OCCUPIED.value:
                summary['occupied'] = count
            elif status == SlotStatus.FREE.value:
                summary['free'] = count
            elif status == SlotStatus.LOW_BATTERY.value:
                summary['low_battery'] = count
            elif status == SlotStatus.STUCK.value:
                summary['stuck'] = count
            elif status == SlotStatus.OFFLINE.value:
                summary['offline'] = count
            elif status == SlotStatus.ERROR.value:
                summary['error'] = count
        return summary
    
    def is_database_empty(self) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as count FROM stores')
        count = cursor.fetchone()['count']
        conn.close()
        return count == 0
