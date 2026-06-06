from datetime import datetime, timedelta
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.sensor_data import SensorData


class DataService:

    @staticmethod
    def record(db: Session, device_id: int, metric_name: str,
               metric_value: float, unit: str = "",
               recorded_at: Optional[datetime] = None) -> SensorData:
        data = SensorData(
            device_id=device_id,
            metric_name=metric_name,
            metric_value=metric_value,
            unit=unit,
            recorded_at=recorded_at or datetime.utcnow(),
            created_at=datetime.utcnow(),
        )
        db.add(data)
        db.commit()
        db.refresh(data)
        return data

    @staticmethod
    def record_batch(db: Session, records: List[dict]) -> List[SensorData]:
        results = []
        for rec in records:
            data = SensorData(
                device_id=rec["device_id"],
                metric_name=rec["metric_name"],
                metric_value=rec["metric_value"],
                unit=rec.get("unit", ""),
                recorded_at=rec.get("recorded_at", datetime.utcnow()),
                created_at=datetime.utcnow(),
            )
            db.add(data)
            results.append(data)
        db.commit()
        return results

    @staticmethod
    def get_by_device(db: Session, device_id: int, metric_name: Optional[str] = None,
                      hours: int = 24, page: int = 1, page_size: int = 100):
        since = datetime.utcnow() - timedelta(hours=hours)
        query = db.query(SensorData).filter(
            SensorData.device_id == device_id,
            SensorData.recorded_at >= since,
        )
        if metric_name:
            query = query.filter(SensorData.metric_name == metric_name)
        total = query.count()
        items = query.order_by(SensorData.recorded_at.desc()).offset(
            (page - 1) * page_size).limit(page_size).all()
        return items, total

    @staticmethod
    def get_latest_by_device(db: Session, device_id: int, metric_name: Optional[str] = None) -> Optional[SensorData]:
        query = db.query(SensorData).filter(SensorData.device_id == device_id)
        if metric_name:
            query = query.filter(SensorData.metric_name == metric_name)
        return query.order_by(SensorData.recorded_at.desc()).first()

    @staticmethod
    def get_device_metrics(db: Session, device_id: int) -> List[str]:
        results = db.query(SensorData.metric_name).filter(
            SensorData.device_id == device_id
        ).distinct().all()
        return [r[0] for r in results]

    @staticmethod
    def get_aggregated(db: Session, device_id: int, metric_name: str,
                       interval: str = "1h", hours: int = 24) -> List[dict]:
        since = datetime.utcnow() - timedelta(hours=hours)
        if interval == "1h":
            fmt = func.strftime("%Y-%m-%d %H:00:00", SensorData.recorded_at)
        elif interval == "5m":
            raw = func.strftime("%Y-%m-%d %H:%M", SensorData.recorded_at)
            fmt = func.substr(raw, 1, 15) + "0:00"
        else:
            fmt = func.strftime("%Y-%m-%d %H:00:00", SensorData.recorded_at)

        results = db.query(
            func.avg(SensorData.metric_value).label("avg"),
            func.min(SensorData.metric_value).label("min"),
            func.max(SensorData.metric_value).label("max"),
            fmt.label("time_bucket"),
        ).filter(
            SensorData.device_id == device_id,
            SensorData.metric_name == metric_name,
            SensorData.recorded_at >= since,
        ).group_by("time_bucket").order_by("time_bucket").all()

        return [
            {"avg": round(r.avg or 0, 2), "min": round(r.min or 0, 2),
             "max": round(r.max or 0, 2), "time": r.time_bucket}
            for r in results
        ]