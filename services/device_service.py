from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.device import Device, DeviceStatus, DeviceType


class DeviceService:

    @staticmethod
    def get_all(db: Session, page: int = 1, page_size: int = 20,
                status: Optional[str] = None, device_type: Optional[str] = None,
                keyword: Optional[str] = None):
        query = db.query(Device)
        if status:
            query = query.filter(Device.status == status)
        if device_type:
            query = query.filter(Device.device_type == device_type)
        if keyword:
            query = query.filter(
                (Device.name.contains(keyword)) |
                (Device.serial_number.contains(keyword)) |
                (Device.location.contains(keyword))
            )
        total = query.count()
        items = query.order_by(Device.updated_at.desc()).offset(
            (page - 1) * page_size).limit(page_size).all()
        return items, total

    @staticmethod
    def get_by_id(db: Session, device_id: int) -> Optional[Device]:
        return db.query(Device).filter(Device.id == device_id).first()

    @staticmethod
    def get_by_serial(db: Session, serial_number: str) -> Optional[Device]:
        return db.query(Device).filter(Device.serial_number == serial_number).first()

    @staticmethod
    def create(db: Session, name: str, serial_number: str, device_type: str = "other",
               location: str = "", description: str = "", ip_address: str = "",
               mac_address: str = "", firmware_version: str = "1.0.0") -> Device:
        device = Device(
            name=name,
            serial_number=serial_number,
            device_type=device_type,
            location=location,
            description=description,
            ip_address=ip_address,
            mac_address=mac_address,
            firmware_version=firmware_version,
            status=DeviceStatus.OFFLINE.value,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(device)
        db.commit()
        db.refresh(device)
        return device

    @staticmethod
    def update(db: Session, device_id: int, **kwargs) -> Optional[Device]:
        device = db.query(Device).filter(Device.id == device_id).first()
        if not device:
            return None
        for key, value in kwargs.items():
            if hasattr(device, key) and value is not None:
                setattr(device, key, value)
        device.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(device)
        return device

    @staticmethod
    def delete(db: Session, device_id: int) -> bool:
        device = db.query(Device).filter(Device.id == device_id).first()
        if not device:
            return False
        db.delete(device)
        db.commit()
        return True

    @staticmethod
    def get_statistics(db: Session) -> dict:
        total = db.query(Device).count()
        online = db.query(Device).filter(Device.status == DeviceStatus.ONLINE.value).count()
        offline = db.query(Device).filter(Device.status == DeviceStatus.OFFLINE.value).count()
        maintenance = db.query(Device).filter(Device.status == DeviceStatus.MAINTENANCE.value).count()
        error = db.query(Device).filter(Device.status == DeviceStatus.ERROR.value).count()

        type_stats = db.query(Device.device_type, func.count(Device.id)).group_by(
            Device.device_type).all()
        device_types = [{"type": t, "count": c} for t, c in type_stats]

        return {
            "total": total,
            "online": online,
            "offline": offline,
            "maintenance": maintenance,
            "error": error,
            "device_types": device_types,
        }