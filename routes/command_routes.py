import json
from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database import get_db
from services.command_service import CommandService
from services.device_service import DeviceService

router = APIRouter(prefix="/commands", tags=["commands"])

COMMAND_TYPE_OPTIONS = [
    ("restart", "重启设备"),
    ("shutdown", "关闭设备"),
    ("update_firmware", "固件升级"),
    ("set_config", "配置更新"),
    ("get_status", "获取状态"),
    ("calibrate", "校准"),
    ("reset", "恢复出厂设置"),
    ("custom", "自定义"),
]


@router.get("")
async def command_list(
    request: Request,
    page: int = 1,
    status: str = "",
    db: Session = Depends(get_db),
):
    items, total = CommandService.get_all(
        db, page=page, page_size=20, status=status or None
    )
    pages = (total + 19) // 20

    enriched = []
    for cmd in items:
        device = DeviceService.get_by_id(db, cmd.device_id)
        enriched.append({
            "cmd": cmd,
            "device_name": device.name if device else "未知",
        })

    return request.app.state.templates.TemplateResponse(
        "commands/list.html",
        {
            "request": request,
            "commands": enriched,
            "page": page,
            "pages": pages,
            "total": total,
            "status": status,
            "command_types": COMMAND_TYPE_OPTIONS,
        },
    )


@router.post("/api/send")
async def api_send_command(
    request: Request,
    device_id: int = Form(...),
    command_type: str = Form(...),
    payload: str = Form("{}"),
    db: Session = Depends(get_db),
):
    device = DeviceService.get_by_id(db, device_id)
    if not device:
        return JSONResponse(status_code=404, content={"detail": "设备不存在"})

    try:
        json.loads(payload)
    except json.JSONDecodeError:
        return JSONResponse(status_code=400, content={"detail": "payload 不是有效的 JSON"})

    username = request.session.get("username", "system")
    cmd = CommandService.create(
        db, device_id=device_id, command_type=command_type,
        payload=payload, issued_by=username,
    )
    return JSONResponse(content={"id": cmd.id, "message": "指令已发送"})


@router.post("/api/{command_id}/update-status")
async def api_update_command_status(
    request: Request,
    command_id: int,
    status: str = Form(...),
    result: str = Form(""),
    db: Session = Depends(get_db),
):
    cmd = CommandService.update_status(db, command_id, status, result)
    if not cmd:
        return JSONResponse(status_code=404, content={"detail": "指令不存在"})
    return JSONResponse(content={"message": "状态更新成功"})