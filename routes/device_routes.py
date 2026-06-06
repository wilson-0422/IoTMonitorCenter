import json
from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse, JSONResponse
from sqlalchemy.orm import Session
from database import get_db
from services.device_service import DeviceService
from services.data_service import DataService
from models.device import DeviceStatus, DeviceType

router = APIRouter(prefix="/devices", tags=["devices"])

DEVICE_TYPE_OPTIONS = [(t.value, t.value) for t in DeviceType]
STATUS_OPTIONS = [(s.value, s.value) for s in DeviceStatus]


@router.get("")
async def device_list(
    request: Request,
    page: int = 1,
    status: str = "",
    device_type: str = "",
    keyword: str = "",
    db: Session = Depends(get_db),
):
    items, total = DeviceService.get_all(
        db, page=page, page_size=15,
        status=status or None, device_type=device_type or None,
        keyword=keyword or None,
    )
    pages = (total + 14) // 15
    return request.app.state.templates.TemplateResponse(
        "devices/list.html",
        {
            "request": request,
            "devices": items,
            "page": page,
            "pages": pages,
            "total": total,
            "status": status,
            "device_type": device_type,
            "keyword": keyword,
            "device_types": DEVICE_TYPE_OPTIONS,
            "statuses": STATUS_OPTIONS,
        },
    )


@router.get("/create")
async def create_device_page(request: Request):
    return request.app.state.templates.TemplateResponse(
        "devices/create.html",
        {
            "request": request,
            "device_types": DEVICE_TYPE_OPTIONS,
        },
    )


@router.post("/api/create")
async def api_create_device(
    request: Request,
    name: str = Form(...),
    serial_number: str = Form(...),
    device_type: str = Form("other"),
    location: str = Form(""),
    description: str = Form(""),
    ip_address: str = Form(""),
    mac_address: str = Form(""),
    firmware_version: str = Form("1.0.0"),
    db: Session = Depends(get_db),
):
    existing = DeviceService.get_by_serial(db, serial_number)
    if existing:
        return JSONResponse(
            status_code=400,
            content={"detail": "设备序列号已存在"},
        )
    device = DeviceService.create(
        db, name=name, serial_number=serial_number,
        device_type=device_type, location=location,
        description=description, ip_address=ip_address,
        mac_address=mac_address, firmware_version=firmware_version,
    )
    return JSONResponse(content={"id": device.id, "message": "创建成功"})


@router.get("/{device_id}")
async def device_detail(
    request: Request,
    device_id: int,
    db: Session = Depends(get_db),
):
    device = DeviceService.get_by_id(db, device_id)
    if not device:
        return request.app.state.templates.TemplateResponse(
            "404.html", {"request": request}, status_code=404
        )
    metrics = DataService.get_device_metrics(db, device_id)
    latest_data = {}
    for m in metrics:
        d = DataService.get_latest_by_device(db, device_id, m)
        if d:
            latest_data[m] = {"value": d.metric_value, "unit": d.unit, "time": d.recorded_at}
    return request.app.state.templates.TemplateResponse(
        "devices/detail.html",
        {
            "request": request,
            "device": device,
            "metrics": metrics,
            "latest_data": latest_data,
            "device_types": DEVICE_TYPE_OPTIONS,
            "statuses": STATUS_OPTIONS,
        },
    )


@router.post("/api/{device_id}/update")
async def api_update_device(
    request: Request,
    device_id: int,
    name: str = Form(None),
    device_type: str = Form(None),
    location: str = Form(None),
    status: str = Form(None),
    firmware_version: str = Form(None),
    ip_address: str = Form(None),
    mac_address: str = Form(None),
    description: str = Form(None),
    db: Session = Depends(get_db),
):
    kwargs = {k: v for k, v in {
        "name": name, "device_type": device_type, "location": location,
        "status": status, "firmware_version": firmware_version,
        "ip_address": ip_address, "mac_address": mac_address,
        "description": description,
    }.items() if v is not None}
    device = DeviceService.update(db, device_id, **kwargs)
    if not device:
        return JSONResponse(status_code=404, content={"detail": "设备不存在"})
    return JSONResponse(content={"message": "更新成功"})


@router.post("/api/{device_id}/delete")
async def api_delete_device(
    request: Request,
    device_id: int,
    db: Session = Depends(get_db),
):
    success = DeviceService.delete(db, device_id)
    if not success:
        return JSONResponse(status_code=404, content={"detail": "设备不存在"})
    return JSONResponse(content={"message": "删除成功"})


@router.get("/api/{device_id}/data")
async def api_device_data(
    request: Request,
    device_id: int,
    metric_name: str = "",
    hours: int = 24,
    db: Session = Depends(get_db),
):
    items, total = DataService.get_by_device(
        db, device_id, metric_name=metric_name or None, hours=hours, page=1, page_size=500
    )
    data = [
        {"id": i.id, "metric_name": i.metric_name, "metric_value": i.metric_value,
         "unit": i.unit, "recorded_at": i.recorded_at.isoformat()}
        for i in items
    ]
    return JSONResponse(content={"data": data, "total": total})


@router.get("/api/device-list")
async def api_device_list(request: Request, db: Session = Depends(get_db)):
    items, _ = DeviceService.get_all(db, page=1, page_size=500)
    devices = [
        {"id": d.id, "name": d.name, "serial_number": d.serial_number,
         "device_type": d.device_type, "status": d.status}
        for d in items
    ]
    return JSONResponse(content={"devices": devices})


@router.get("/api/{device_id}/aggregated")
async def api_aggregated_data(
    request: Request,
    device_id: int,
    metric_name: str = "",
    interval: str = "1h",
    hours: int = 24,
    db: Session = Depends(get_db),
):
    if not metric_name:
        metrics = DataService.get_device_metrics(db, device_id)
        if not metrics:
            return JSONResponse(content={"data": []})
        metric_name = metrics[0]
    data = DataService.get_aggregated(db, device_id, metric_name, interval, hours)
    return JSONResponse(content={"data": data, "metric_name": metric_name})