import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from database import Base


class CommandStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    EXECUTED = "executed"
    FAILED = "failed"
    EXPIRED = "expired"


class Command(Base):
    __tablename__ = "commands"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    command_type = Column(String(64), nullable=False)
    payload = Column(Text, default="{}")
    status = Column(String(32), default=CommandStatus.PENDING.value)
    result = Column(Text, default="")
    issued_by = Column(String(64), default="system")
    issued_at = Column(DateTime, default=datetime.utcnow, index=True)
    executed_at = Column(DateTime, default=None)