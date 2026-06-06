from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database import get_db
from services.device_service import DeviceService
from services.alert_service import AlertService
from services.data_service import DataService

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("")
async def dashboard(request: Request, db: Session = Depends(get_db)):
    device_stats = DeviceService.get_statistics(db)
    alert_stats = AlertService.get_alert_statistics(db)

    recent_alerts, _ = AlertService.get_logs(db, page=1, page_size=10)
    recent_enriched = []
    for log in recent_alerts:
        device = DeviceService.get_by_id(db, log.device_id)
        recent_enriched.append({
            "log": log,
            "device_name": device.name if device else "未知",
        })

    return request.app.state.templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "device_stats": device_stats,
            "alert_stats": alert_stats,
            "recent_alerts": recent_enriched,
        },
    )


@router.get("/api/stats")
async def dashboard_api_stats(request: Request, db: Session = Depends(get_db)):
    device_stats = DeviceService.get_statistics(db)
    alert_stats = AlertService.get_alert_statistics(db)
    return JSONResponse(content={
        "devices": device_stats,
        "alerts": alert_stats,
    })