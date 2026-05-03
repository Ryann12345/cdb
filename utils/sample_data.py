import random
from datetime import datetime, timedelta
from database import DatabaseManager
from database.models import (Store, Cabinet, Slot, WorkOrder, InspectionRecord,
                             SlotStatus, WorkOrderStatus, WorkOrderType)


def create_sample_data(db_manager: DatabaseManager):
    store_names = [
        ("万达广场店", "北京市朝阳区建国路88号万达广场B1层"),
        ("大悦城店", "北京市西城区西单北大街131号大悦城5层"),
        ("国贸店", "北京市朝阳区建国门外大街1号国贸商城地下一层"),
        ("三里屯店", "北京市朝阳区三里屯路19号三里屯太古里南区"),
        ("中关村店", "北京市海淀区中关村大街19号新中关购物中心"),
    ]
    
    store_ids = []
    for name, address in store_names:
        store = Store(
            name=name,
            address=address,
            contact_person=f"张经理{random.randint(1, 100)}",
            contact_phone=f"138{random.randint(10000000, 99999999)}"
        )
        store_id = db_manager.add_store(store)
        store_ids.append(store_id)
    
    statuses = [
        SlotStatus.OCCUPIED.value,
        SlotStatus.FREE.value,
        SlotStatus.LOW_BATTERY.value,
        SlotStatus.STUCK.value,
        SlotStatus.OFFLINE.value,
    ]
    status_weights = [30, 50, 10, 5, 5]
    
    for store_id in store_ids:
        cabinet_count = random.randint(2, 4)
        for c_idx in range(cabinet_count):
            cabinet = Cabinet(
                store_id=store_id,
                cabinet_code=f"CB-{store_id:03d}-{c_idx+1:02d}",
                name=f"柜机{c_idx+1}号",
                location=f"入口{'左' if c_idx % 2 == 0 else '右'}侧",
                total_slots=12,
                online_status=random.random() > 0.1,
                last_heartbeat=datetime.now() - timedelta(hours=random.randint(0, 24))
            )
            cabinet_id = db_manager.add_cabinet(cabinet)
            
            for slot_num in range(1, 13):
                status = random.choices(statuses, weights=status_weights, k=1)[0]
                battery = random.randint(10, 100) if status != SlotStatus.FREE.value else 0
                
                if status == SlotStatus.LOW_BATTERY.value:
                    battery = random.randint(5, 20)
                
                slot = Slot(
                    cabinet_id=cabinet_id,
                    slot_number=slot_num,
                    status=status,
                    battery_level=battery,
                    power_bank_id=f"PB-{cabinet_id:03d}-{slot_num:02d}" if status != SlotStatus.FREE.value else "",
                    last_check=datetime.now() - timedelta(hours=random.randint(0, 12))
                )
                db_manager.add_slot(slot)
                
                if status in [SlotStatus.LOW_BATTERY.value, SlotStatus.STUCK.value, SlotStatus.OFFLINE.value]:
                    if random.random() > 0.5:
                        order_type = WorkOrderType.UNLOCK.value
                        if status == SlotStatus.LOW_BATTERY.value:
                            order_type = WorkOrderType.REPLENISH.value
                        elif status == SlotStatus.STUCK.value:
                            order_type = random.choice([WorkOrderType.UNLOCK.value, WorkOrderType.RESTART.value])
                        elif status == SlotStatus.OFFLINE.value:
                            order_type = random.choice([WorkOrderType.RESTART.value, WorkOrderType.REPLACE.value])
                        
                        work_order = WorkOrder(
                            store_id=store_id,
                            cabinet_id=cabinet_id,
                            slot_id=slot.id if slot.id else None,
                            order_type=order_type,
                            description=f"格口{slot_num}状态异常: {status}",
                            status=random.choice([
                                WorkOrderStatus.PENDING.value,
                                WorkOrderStatus.PROCESSING.value,
                                WorkOrderStatus.COMPLETED.value
                            ])
                        )
                        
                        if work_order.status == WorkOrderStatus.PROCESSING.value:
                            work_order.operator = f"李运维{random.randint(1, 20)}"
                        elif work_order.status == WorkOrderStatus.COMPLETED.value:
                            work_order.operator = f"王运维{random.randint(1, 20)}"
                            work_order.remark = "问题已解决"
                            work_order.completed_at = datetime.now() - timedelta(hours=random.randint(1, 48))
                        
                        db_manager.add_work_order(work_order)
    
    for store_id in store_ids:
        for i in range(random.randint(3, 8)):
            cabinets = db_manager.get_cabinets_by_store(store_id)
            if cabinets:
                cabinet = random.choice(cabinets)
                summary = db_manager.get_cabinet_status_summary(cabinet.id)
                
                record = InspectionRecord(
                    store_id=store_id,
                    cabinet_id=cabinet.id,
                    inspector=f"巡检员{random.choice(['张三', '李四', '王五', '赵六'])}",
                    inspection_time=datetime.now() - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23)),
                    total_slots=summary['total'],
                    occupied_count=summary['occupied'],
                    free_count=summary['free'],
                    low_battery_count=summary['low_battery'],
                    stuck_count=summary['stuck'],
                    offline_count=summary['offline'],
                    work_orders_created=random.randint(0, 3),
                    work_orders_completed=random.randint(0, 2),
                    remark=random.choice(["一切正常", "发现低电充电宝已处理", "有1个格口卡死已上报", ""])
                )
                db_manager.add_inspection_record(record)
