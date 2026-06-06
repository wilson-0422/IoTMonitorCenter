from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from database import get_db
from services.alert_service import AlertService
from services.device_service import DeviceService

router = APIRouter(prefix="/alerts", tags=["alerts"])

CONDITION_OPTIONS = [
    ("gt", "大于 (>)"),
    ("lt", "小于 (<)"),
    ("gte", "大于等于 (>=)"),
    ("lte", "小于等于 (<=)"),
    ("eq", "等于 (=)"),
]

SEVERITY_OPTIONS = [
    ("info", "信息"),
    ("warning", "警告"),
    ("critical", "严重"),
]


@router.get("")
async def alert_log_list(
    request: Request,
    page: int = 1,
    status: str = "",
    severity: str = "",
    device_id: int = 0,
    db: Session = Depends(get_db),
):
    items, total = AlertService.get_logs(
        db, device_id=device_id or None,
        status=status or None, severity=severity or None,
        page=page, page_size=20,
    )
    pages = (total + 19) // 20

    enriched = []
    for log in items:
        device = DeviceService.get_by_id(db, log.device_id)
        rule = AlertService.get_rule_by_id(db, log.alert_rule_id)
        enriched.append({
            "log": log,
            "device_name": device.name if device else "未知",
            "rule_name": rule.name if rule else "未知",
        })

    return request.app.state.templates.TemplateResponse(
        "alerts/list.html",
        {
            "request": request,
            "alerts": enriched,
            "page": page,
            "pages": pages,
            "total": total,
            "status": status,
            "severity": severity,
            "severities": SEVERITY_OPTIONS,
        },
    )


@router.get("/rules")
async def alert_rules_list(
    request: Request,
    page: int = 1,
    device_id: int = 0,
    db: Session = Depends(get_db),
):
    items, total = AlertService.get_rules(
        db, device_id=device_id or None, page=page, page_size=20
    )
    pages = (total + 19) // 20

    enriched = []
    for rule in items:
        device = DeviceService.get_by_id(db, rule.device_id)
        enriched.append({
            "rule": rule,
            "device_name": device.name if device else "未知",
        })

    devices, _ = DeviceService.get_all(db, page=1, page_size=500)

    return request.app.state.templates.TemplateResponse(
        "alerts/rules.html",
        {
            "request": request,
            "rules": enriched,
            "page": page,
            "pages": pages,
            "total": total,
            "device_id": device_id,
            "devices": devices,
            "conditions": CONDITION_OPTIONS,
            "severities": SEVERITY_OPTIONS,
        },
    )


@router.post("/api/rules/create")
async def api_create_rule(
    request: Request,
    device_id: int = Form(...),
    name: str = Form(...),
    metric_name: str = Form(...),
    condition: str = Form("gt"),
    threshold: float = Form(...),
    severity: str = Form("warning"),
    description: str = Form(""),
    db: Session = Depends(get_db),
):
    rule = AlertService.create_rule(
        db, device_id=device_id, name=name,
        metric_name=metric_name, condition=condition,
        threshold=threshold, severity=severity,
        description=description,
    )
    return JSONResponse(content={"id": rule.id, "message": "规则创建成功"})


@router.post("/api/rules/{rule_id}/update")
async def api_update_rule(
    request: Request,
    rule_id: int,
    name: str = Form(None),
    metric_name: str = Form(None),
    condition: str = Form(None),
    threshold: float = Form(None),
    severity: str = Form(None),
    is_enabled: bool = Form(None),
    description: str = Form(None),
    db: Session = Depends(get_db),
):
    kwargs = {}
    if name is not None: kwargs["name"] = name
    if metric_name is not None: kwargs["metric_name"] = metric_name
    if condition is not None: kwargs["condition"] = condition
    if threshold is not None: kwargs["threshold"] = threshold
    if severity is not None: kwargs["severity"] = severity
    if is_enabled is not None: kwargs["is_enabled"] = is_enabled
    if description is not None: kwargs["description"] = description
    rule = AlertService.update_rule(db, rule_id, **kwargs)
    if not rule:
        return JSONResponse(status_code=404, content={"detail": "规则不存在"})
    return JSONResponse(content={"message": "更新成功"})


@router.post("/api/rules/{rule_id}/delete")
async def api_delete_rule(
    request: Request,
    rule_id: int,
    db: Session = Depends(get_db),
):
    success = AlertService.delete_rule(db, rule_id)
    if not success:
        return JSONResponse(status_code=404, content={"detail": "规则不存在"})
    return JSONResponse(content={"message": "删除成功"})


@router.post("/api/logs/{log_id}/acknowledge")
async def api_acknowledge_alert(
    request: Request,
    log_id: int,
    db: Session = Depends(get_db),
):
    log = AlertService.update_log_status(db, log_id, "acknowledged")
    if not log:
        return JSONResponse(status_code=404, content={"detail": "告警记录不存在"})
    return JSONResponse(content={"message": "已确认告警"})


@router.post("/api/logs/{log_id}/resolve")
async def api_resolve_alert(
    request: Request,
    log_id: int,
    db: Session = Depends(get_db),
):
    log = AlertService.update_log_status(db, log_id, "resolved")
    if not log:
        return JSONResponse(status_code=404, content={"detail": "告警记录不存在"})
    return JSONResponse(content={"message": "已解决告警"})