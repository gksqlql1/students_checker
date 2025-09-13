# checker/attendance.py
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from threading import RLock
from typing import Dict, List

# 출석 판정 기준
PRESENT_RSSI_THRESHOLD = -80     # > -80 : 출석으로 간주
EXPIRE_SECONDS = 90              # 최근 수신 90초 초과 -> 만료(미출석)

@dataclass
class DeviceAttendance:
    device_id: str
    name: str
    rssi: int
    last_seen: datetime

    @property
    def is_expired(self) -> bool:
        return datetime.utcnow() - self.last_seen > timedelta(seconds=EXPIRE_SECONDS)

    @property
    def status(self) -> str:
        if self.is_expired:
            return '미출석'
        return '출석' if self.rssi > PRESENT_RSSI_THRESHOLD else '미출석'

    def to_dict(self) -> Dict:
        d = asdict(self)
        d['last_seen'] = self.last_seen.strftime('%Y-%m-%d %H:%M:%S')
        d['status'] = self.status
        d['expired'] = self.is_expired
        return d

class AttendanceStore:
    def __init__(self) -> None:
        self._lock = RLock()
        self._items: Dict[str, DeviceAttendance] = {}

    def update(self, device_id: str, name: str, rssi: int) -> DeviceAttendance:
        with self._lock:
            now = datetime.utcnow()
            item = self._items.get(device_id)
            if item is None:
                item = DeviceAttendance(device_id=device_id, name=name or '', rssi=rssi, last_seen=now)
            else:
                # 이름은 빈값이면 기존 유지
                item.name = name or item.name
                item.rssi = rssi
                item.last_seen = now
            self._items[device_id] = item
            return item

    def get(self, device_id: str):
        with self._lock:
            return self._items.get(device_id)

    def all(self) -> List[DeviceAttendance]:
        with self._lock:
            return list(self._items.values())

    def as_list_of_dicts(self) -> List[Dict]:
        with self._lock:
            return [item.to_dict() for item in self._items.values()]

# 전역 스토어 (다른 모듈에서 import하여 사용)
attendance_store = AttendanceStore()
