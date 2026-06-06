import random
from datetime import datetime, timedelta
from database import SessionLocal, init_db
from services.user_service import UserService
from services.device_service import DeviceService
from services.data_service import DataService
from services.alert_service import AlertService
from models.user import UserRole
from models.device import DeviceStatus

DEVICE_PRESETS = [
    {"name": "车间A温度传感器01", "type": "temperature_sensor", "location": "A栋-3楼-机房", "sn": "TEMP-2024-001", "ip": "192.168.1.101", "mac": "AA:BB:CC:DD:01:01"},
    {"name": "车间A温度传感器02", "type": "temperature_sensor", "location": "A栋-3楼-生产线", "sn": "TEMP-2024-002", "ip": "192.168.1.102", "mac": "AA:BB:CC:DD:01:02"},
    {"name": "车间B湿度传感器01", "type": "humidity_sensor", "location": "B栋-2楼-仓库", "sn": "HUM-2024-001", "ip": "192.168.2.101", "mac": "AA:BB:CC:DD:02:01"},
    {"name": "车间B湿度传感器02", "type": "humidity_sensor", "location": "B栋-2楼-冷库", "sn": "HUM-2024-002", "ip": "192.168.2.102", "mac": "AA:BB:CC:DD:02:02"},
    {"name": "锅炉房压力传感器01", "type": "pressure_sensor", "location": "C栋-1楼-锅炉房", "sn": "PRES-2024-001", "ip": "192.168.3.101", "mac": "AA:BB:CC:DD:03:01"},
    {"name": "锅炉房压力传感器02", "type": "pressure_sensor", "location": "C栋-1楼-锅炉房", "sn": "PRES-2024-002", "ip": "192.168.3.102", "mac": "AA:BB:CC:DD:03:02"},
    {"name": "水处理流量计01", "type": "flow_meter", "location": "D栋-1楼-水处理站", "sn": "FLOW-2024-001", "ip": "192.168.4.101", "mac": "AA:BB:CC:DD:04:01"},
    {"name": "配电柜智能电表01", "type": "smart_meter", "location": "E栋-1楼-配电间", "sn": "METER-2024-001", "ip": "192.168.5.101", "mac": "AA:BB:CC:DD:05:01"},
    {"name": "主控网关01", "type": "gateway", "location": "A栋-1楼-中心机房", "sn": "GW-2024-001", "ip": "192.168.1.1", "mac": "AA:BB:CC:DD:00:01"},
    {"name": "摄像头-厂区入口", "type": "camera", "location": "厂区大门", "sn": "CAM-2024-001", "ip": "192.168.10.101", "mac": "AA:BB:CC:DD:10:01"},
    {"name": "空调控制器01", "type": "controller", "location": "A栋-5楼-办公室", "sn": "CTRL-2024-001", "ip": "192.168.1.201", "mac": "AA:BB:CC:DD:01:03"},
    {"name": "车间C温度传感器01", "type": "temperature_sensor", "location": "C栋-2楼-车间", "sn": "TEMP-2024-003", "ip": "192.168.3.103", "mac": "AA:BB:CC:DD:03:03"},
]

METRIC_CONFIGS = {
    "temperature_sensor": [("temperature", "°C", 20, 35), ("humidity", "%", 30, 70)],
    "humidity_sensor": [("humidity", "%", 30, 90)],
    "pressure_sensor": [("pressure", "MPa", 0.5, 2.5)],
    "flow_meter": [("flow_rate", "m³/h", 10, 100)],
    "smart_meter": [("voltage", "V", 210, 240), ("current", "A", 0, 50), ("power", "kW", 0, 10)],
    "gateway": [("cpu_usage", "%", 10, 80), ("memory_usage", "%", 20, 70)],
    "camera": [("fps", "fps", 20, 30)],
    "controller": [("setpoint", "°C", 22, 28)],
}

ALERT_PRESETS = [
    {"device_idx": 0, "name": "车间A温度过高", "metric": "temperature", "condition": "gt", "threshold": 30.0, "severity": "warning"},
    {"device_idx": 0, "name": "车间A温度严重过高", "metric": "temperature", "condition": "gt", "threshold": 35.0, "severity": "critical"},
    {"device_idx": 2, "name": "仓库湿度过低", "metric": "humidity", "condition": "lt", "threshold": 35.0, "severity": "warning"},
    {"device_idx": 3, "name": "冷库湿度过高", "metric": "humidity", "condition": "gt", "threshold": 85.0, "severity": "warning"},
    {"device_idx": 4, "name": "锅炉房压力过高", "metric": "pressure", "condition": "gt", "threshold": 2.0, "severity": "critical"},
    {"device_idx": 7, "name": "电表功率过高", "metric": "power", "condition": "gt", "threshold": 8.0, "severity": "warning"},
    {"device_idx": 8, "name": "网关CPU过高", "metric": "cpu_usage", "condition": "gt", "threshold": 80.0, "severity": "critical"},
    {"device_idx": 8, "name": "网关内存过高", "metric": "memory_usage", "condition": "gt", "threshold": 70.0, "severity": "warning"},
]


def seed():
    init_db()
    db = SessionLocal()

    try:
        existing = UserService.get_user_by_username(db, "admin")
        if existing:
            print("Seed data already exists, skipping...")
            return

        print("Creating admin user...")
        UserService.create_user(db, "admin", "admin123", "admin@iot.com", UserRole.ADMIN.value)
        UserService.create_user(db, "operator", "operator123", "operator@iot.com", UserRole.OPERATOR.value)
        UserService.create_user(db, "viewer", "viewer123", "viewer@iot.com", UserRole.VIEWER.value)

        print("Creating devices...")
        device_ids = []
        for preset in DEVICE_PRESETS:
            device = DeviceService.create(
                db, name=preset["name"], serial_number=preset["sn"],
                device_type=preset["type"], location=preset["location"],
                ip_address=preset["ip"], mac_address=preset["mac"],
            )
            device_ids.append(device.id)
            print(f"  Created: {preset['name']} ({preset['sn']})")

        print("Setting some devices online...")
        online_indices = [0, 1, 2, 4, 6, 7, 8, 10, 11]
        for idx in online_indices:
            if idx < len(device_ids):
                DeviceService.update(
                    db, device_ids[idx], status=DeviceStatus.ONLINE.value,
                    last_online_at=datetime.utcnow(),
                )

        print("Creating alert rules...")
        for preset in ALERT_PRESETS:
            if preset["device_idx"] < len(device_ids):
                AlertService.create_rule(
                    db, device_id=device_ids[preset["device_idx"]],
                    name=preset["name"], metric_name=preset["metric"],
                    condition=preset["condition"], threshold=preset["threshold"],
                    severity=preset["severity"],
                )

        print("Generating historical sensor data...")
        now = datetime.utcnow()
        for i in range(24 * 7):
            t = now - timedelta(hours=24 * 7 - i)
            for idx, preset in enumerate(DEVICE_PRESETS):
                if idx not in online_indices:
                    continue
                dev_type = preset["type"]
                configs = METRIC_CONFIGS.get(dev_type, [])
                for metric_name, unit, vmin, vmax in configs:
                    if random.random() < 0.85:
                        value = round(random.uniform(vmin, vmax), 2)
                        if random.random() < 0.05:
                            value = vmax + random.uniform(0.05, 0.3) * vmax
                        elif random.random() < 0.05:
                            value = vmin - random.uniform(0.05, 0.2) * vmin
                        DataService.record(
                            db, device_id=device_ids[idx],
                            metric_name=metric_name, metric_value=value,
                            unit=unit, recorded_at=t,
                        )
            if i % 24 == 0:
                print(f"  Generated data for hour {i}/{168}")

        print("Generating sample alert logs...")
        alert_rules, _ = AlertService.get_rules(db, page=1, page_size=50)
        for rule in alert_rules[:5]:
            for _ in range(random.randint(1, 4)):
                value = rule.threshold + random.uniform(0.5, 5.0) if rule.condition == "gt" else rule.threshold - random.uniform(0.5, 5.0)
                alert_time = now - timedelta(hours=random.randint(1, 72))
                AlertService.log_alert(
                    db, alert_rule_id=rule.id, device_id=rule.device_id,
                    metric_name=rule.metric_name, metric_value=round(value, 2),
                    threshold=rule.threshold, condition=rule.condition,
                    severity=rule.severity,
                    message=f"种子数据告警: {rule.name}",
                )

        print("Seed completed successfully!")
        print(f"  Created: {len(DEVICE_PRESETS)} devices, {len(ALERT_PRESETS)} alert rules")
        print("  Default login: admin / admin123")
    finally:
        db.close()


if __name__ == "__main__":
    seed()