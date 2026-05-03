from dataclasses import dataclass
from enum import Enum
from datetime import datetime


class SlotStatus(Enum):
    OCCUPIED = "占用"
    FREE = "空闲"
    LOW_BATTERY = "低电"
    STUCK = "卡死"
    OFFLINE = "离线"
    ERROR = "故障"


class WorkOrderStatus(Enum):
    PENDING = "待处理"
    PROCESSING = "处理中"
    COMPLETED = "已完成"


class WorkOrderType(Enum):
    UNLOCK = "开锁"
    RESTART = "重启"
    REPLENISH = "补货"
    REPLACE = "换机"


@dataclass
class Store:
    id: int = None
    name: str = ""
    address: str = ""
    contact_person: str = ""
    contact_phone: str = ""
    created_at: datetime = None
    updated_at: datetime = None


@dataclass
class Cabinet:
    id: int = None
    store_id: int = None
    cabinet_code: str = ""
    name: str = ""
    location: str = ""
    total_slots: int = 12
    online_status: bool = True
    last_heartbeat: datetime = None
    created_at: datetime = None
    updated_at: datetime = None


@dataclass
class Slot:
    id: int = None
    cabinet_id: int = None
    slot_number: int = 1
    status: str = SlotStatus.FREE.value
    battery_level: int = 100
    power_bank_id: str = ""
    last_check: datetime = None
    created_at: datetime = None
    updated_at: datetime = None


@dataclass
class WorkOrder:
    id: int = None
    store_id: int = None
    cabinet_id: int = None
    slot_id: int = None
    order_type: str = ""
    description: str = ""
    status: str = WorkOrderStatus.PENDING.value
    operator: str = ""
    remark: str = ""
    created_at: datetime = None
    updated_at: datetime = None
    completed_at: datetime = None


@dataclass
class InspectionRecord:
    id: int = None
    store_id: int = None
    cabinet_id: int = None
    inspector: str = ""
    inspection_time: datetime = None
    total_slots: int = 0
    occupied_count: int = 0
    free_count: int = 0
    low_battery_count: int = 0
    stuck_count: int = 0
    offline_count: int = 0
    work_orders_created: int = 0
    work_orders_completed: int = 0
    remark: str = ""
    created_at: datetime = None
