import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Enum, Text
from database import Base


class DeviceStatus(str, enum.Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    MAINTENANCE = "maintenance"
    ERROR = "error"


class DeviceType(str, enum.Enum):
    TEMPERATURE_SENSOR = "temperature_sensor"
    HUMIDITY_SENSOR = "humidity_sensor"
    PRESSURE_SENSOR = "pressure_sensor"
    FLOW_METER = "flow_meter"
    SMART_METER = "smart_meter"
    ACTUATOR = "actuator"
    CONTROLLER = "controller"
    GATEWAY = "gateway"
    CAMERA = "camera"
    OTHER = "other"


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(128), nullable=False, index=True)
    device_type = Column(String(64), default=DeviceType.OTHER.value)
    serial_number = Column(String(64), unique=True, nullable=False, index=True)
    location = Column(String(256), default="")
    status = Column(String(32), default=DeviceStatus.OFFLINE.value)
    firmware_version = Column(String(32), default="1.0.0")
    ip_address = Column(String(45), default="")
    mac_address = Column(String(17), default="")
    description = Column(Text, default="")
    last_online_at = Column(DateTime, default=None)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)