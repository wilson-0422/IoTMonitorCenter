from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.alert_rule import AlertRule
from models.alert_log import AlertLog, AlertStatus


class AlertService:

    @staticmethod
    def create_rule(db: Session, device_id: int, name: str, metric_name: str,
                    condition: str, threshold: float, severity: str = "warning",
                    description: str = "") -> AlertRule:
        rule = AlertRule(
            device_id=device_id,
            name=name,
            metric_name=metric_name,
            condition=condition,
            threshold=threshold,
            severity=severity,
            description=description,
            is_enabled=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(rule)
        db.commit()
        db.refresh(rule)
        return rule

    @staticmethod
    def get_rules(db: Session, device_id: Optional[int] = None,
                  page: int = 1, page_size: int = 20) -> tuple:
        query = db.query(AlertRule)
        if device_id:
            query = query.filter(AlertRule.device_id == device_id)
        total = query.count()
        items = query.order_by(AlertRule.created_at.desc()).offset(
            (page - 1) * page_size).limit(page_size).all()
        return items, total

    @staticmethod
    def get_rule_by_id(db: Session, rule_id: int) -> Optional[AlertRule]:
        return db.query(AlertRule).filter(AlertRule.id == rule_id).first()

    @staticmethod
    def update_rule(db: Session, rule_id: int, **kwargs) -> Optional[AlertRule]:
        rule = db.query(AlertRule).filter(AlertRule.id == rule_id).first()
        if not rule:
            return None
        for key, value in kwargs.items():
            if hasattr(rule, key) and value is not None:
                setattr(rule, key, value)
        rule.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(rule)
        return rule

    @staticmethod
    def delete_rule(db: Session, rule_id: int) -> bool:
        rule = db.query(AlertRule).filter(AlertRule.id == rule_id).first()
        if not rule:
            return False
        db.delete(rule)
        db.commit()
        return True

    @staticmethod
    def log_alert(db: Session, alert_rule_id: int, device_id: int,
                  metric_name: str, metric_value: float, threshold: float,
                  condition: str, severity: str = "warning",
                  message: str = "") -> AlertLog:
        log = AlertLog(
            alert_rule_id=alert_rule_id,
            device_id=device_id,
            metric_name=metric_name,
            metric_value=metric_value,
            threshold=threshold,
            condition=condition,
            severity=severity,
            message=message,
            status=AlertStatus.TRIGGERED.value,
            triggered_at=datetime.utcnow(),
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log

    @staticmethod
    def get_logs(db: Session, device_id: Optional[int] = None,
                 status: Optional[str] = None, severity: Optional[str] = None,
                 page: int = 1, page_size: int = 20) -> tuple:
        query = db.query(AlertLog)
        if device_id:
            query = query.filter(AlertLog.device_id == device_id)
        if status:
            query = query.filter(AlertLog.status == status)
        if severity:
            query = query.filter(AlertLog.severity == severity)
        total = query.count()
        items = query.order_by(AlertLog.triggered_at.desc()).offset(
            (page - 1) * page_size).limit(page_size).all()
        return items, total

    @staticmethod
    def update_log_status(db: Session, log_id: int, status: str) -> Optional[AlertLog]:
        log = db.query(AlertLog).filter(AlertLog.id == log_id).first()
        if not log:
            return None
        log.status = status
        if status == AlertStatus.RESOLVED.value:
            log.resolved_at = datetime.utcnow()
        db.commit()
        db.refresh(log)
        return log

    @staticmethod
    def evaluate_rules(db: Session, device_id: int, metric_name: str,
                       metric_value: float) -> List[AlertLog]:
        rules = db.query(AlertRule).filter(
            AlertRule.device_id == device_id,
            AlertRule.metric_name == metric_name,
            AlertRule.is_enabled == True,
        ).all()

        triggered = []
        for rule in rules:
            is_breached = False
            if rule.condition == "gt" and metric_value > rule.threshold:
                is_breached = True
            elif rule.condition == "lt" and metric_value < rule.threshold:
                is_breached = True
            elif rule.condition == "gte" and metric_value >= rule.threshold:
                is_breached = True
            elif rule.condition == "lte" and metric_value <= rule.threshold:
                is_breached = True
            elif rule.condition == "eq" and metric_value == rule.threshold:
                is_breached = True

            if is_breached:
                message = (f"告警: {rule.name} - {metric_name}={metric_value} "
                           f"{rule.condition} {rule.threshold}")
                log = AlertService.log_alert(
                    db, rule.id, device_id, metric_name,
                    metric_value, rule.threshold, rule.condition,
                    rule.severity, message
                )
                triggered.append(log)

        return triggered

    @staticmethod
    def get_alert_statistics(db: Session) -> dict:
        total = db.query(AlertLog).count()
        triggered = db.query(AlertLog).filter(
            AlertLog.status == AlertStatus.TRIGGERED.value
        ).count()
        acknowledged = db.query(AlertLog).filter(
            AlertLog.status == AlertStatus.ACKNOWLEDGED.value
        ).count()
        resolved = db.query(AlertLog).filter(
            AlertLog.status == AlertStatus.RESOLVED.value
        ).count()

        severity_stats = db.query(
            AlertLog.severity, func.count(AlertLog.id)
        ).group_by(AlertLog.severity).all()

        return {
            "total": total,
            "triggered": triggered,
            "acknowledged": acknowledged,
            "resolved": resolved,
            "severity_stats": [{"severity": s, "count": c} for s, c in severity_stats],
        }