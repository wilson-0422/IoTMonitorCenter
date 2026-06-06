import json
from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from database import get_db
from services.data_service import DataService
from services.alert_service import AlertService
from services.device_service import DeviceService
from models.device import DeviceStatus

router = APIRouter(prefix="/api/data", tags=["data"])


class SensorDataRecord(BaseModel):
    device_serial: str
    metric_name: str
    metric_value: float
    unit: str = ""
    recorded_at: Optional[str] = None


class SensorDataBatch(BaseModel):
    records: list[SensorDataRecord]


@router.post("/ingest")
async def ingest_data(
    request: Request,
    payload: SensorDataRecord,
    db: Session = Depends(get_db),
):
    device = DeviceService.get_by_serial(db, payload.device_serial)
    if not device:
        return JSONResponse(status_code=404, content={"detail": "设备不存在"})

    recorded_at = datetime.utcnow()
    if payload.recorded_at:
        try:
            recorded_at = datetime.fromisoformat(payload.recorded_at)
        except ValueError:
            pass

    data = DataService.record(
        db, device_id=device.id, metric_name=payload.metric_name,
        metric_value=payload.metric_value, unit=payload.unit,
        recorded_at=recorded_at,
    )

    device_updated = DeviceService.update(
        db, device.id, status=DeviceStatus.ONLINE.value
    )

    AlertService.evaluate_rules(
        db, device.id, payload.metric_name, payload.metric_value
    )

    return JSONResponse(content={
        "id": data.id,
        "message": "数据上报成功",
        "alerts_triggered": bool(device_updated),
    })


@router.post("/ingest/batch")
async def ingest_batch_data(
    request: Request,
    payload: SensorDataBatch,
    db: Session = Depends(get_db),
):
    results = []
    for rec in payload.records:
        device = DeviceService.get_by_serial(db, rec.device_serial)
        if not device:
            results.append({"device_serial": rec.device_serial, "error": "设备不存在"})
            continue
        recorded_at = datetime.utcnow()
        if rec.recorded_at:
            try:
                recorded_at = datetime.fromisoformat(rec.recorded_at)
            except ValueError:
                pass
        data = DataService.record(
            db, device_id=device.id, metric_name=rec.metric_name,
            metric_value=rec.metric_value, unit=rec.unit,
            recorded_at=recorded_at,
        )
        DeviceService.update(db, device.id, status=DeviceStatus.ONLINE.value)
        AlertService.evaluate_rules(db, device.id, rec.metric_name, rec.metric_value)
        results.append({"id": data.id, "device_serial": rec.device_serial})
    return JSONResponse(content={"results": results, "message": "批量上报完成"})


@router.get("/live")
async def get_live_data(
    request: Request,
    device_serial: str = "",
    db: Session = Depends(get_db),
):
    if device_serial:
        device = DeviceService.get_by_serial(db, device_serial)
        if not device:
            return JSONResponse(status_code=404, content={"detail": "设备不存在"})
        metrics = DataService.get_device_metrics(db, device.id)
        latest = {}
        for m in metrics:
            d = DataService.get_latest_by_device(db, device.id, m)
            if d:
                latest[m] = {"value": d.metric_value, "unit": d.unit, "time": str(d.recorded_at)}
        return JSONResponse(content={"device_id": device.id, "latest": latest})
    return JSONResponse(content={"detail": "请提供 device_serial 参数"})