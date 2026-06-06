from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from models.command import Command, CommandStatus


class CommandService:

    @staticmethod
    def create(db: Session, device_id: int, command_type: str,
               payload: str = "{}", issued_by: str = "system") -> Command:
        cmd = Command(
            device_id=device_id,
            command_type=command_type,
            payload=payload,
            status=CommandStatus.PENDING.value,
            issued_by=issued_by,
            issued_at=datetime.utcnow(),
        )
        db.add(cmd)
        db.commit()
        db.refresh(cmd)
        return cmd

    @staticmethod
    def get_by_device(db: Session, device_id: int,
                      page: int = 1, page_size: int = 20,
                      status: Optional[str] = None) -> tuple:
        query = db.query(Command).filter(Command.device_id == device_id)
        if status:
            query = query.filter(Command.status == status)
        total = query.count()
        items = query.order_by(Command.issued_at.desc()).offset(
            (page - 1) * page_size).limit(page_size).all()
        return items, total

    @staticmethod
    def get_all(db: Session, page: int = 1, page_size: int = 20,
                status: Optional[str] = None) -> tuple:
        query = db.query(Command)
        if status:
            query = query.filter(Command.status == status)
        total = query.count()
        items = query.order_by(Command.issued_at.desc()).offset(
            (page - 1) * page_size).limit(page_size).all()
        return items, total

    @staticmethod
    def get_by_id(db: Session, command_id: int) -> Optional[Command]:
        return db.query(Command).filter(Command.id == command_id).first()

    @staticmethod
    def update_status(db: Session, command_id: int, status: str,
                      result: str = "") -> Optional[Command]:
        cmd = db.query(Command).filter(Command.id == command_id).first()
        if not cmd:
            return None
        cmd.status = status
        if result:
            cmd.result = result
        if status in (CommandStatus.EXECUTED.value, CommandStatus.FAILED.value):
            cmd.executed_at = datetime.utcnow()
        db.commit()
        db.refresh(cmd)
        return cmd

    @staticmethod
    def get_pending_commands(db: Session, device_id: int) -> List[Command]:
        return db.query(Command).filter(
            Command.device_id == device_id,
            Command.status == CommandStatus.PENDING.value,
        ).order_by(Command.issued_at.asc()).all()