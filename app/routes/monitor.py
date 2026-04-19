from fastapi import APIRouter
from datetime import datetime

router = APIRouter()

@router.get("/status")
async def monitor_current_status():
    return {
        "timestamp": datetime.now().isoformat(),
        "source": "landsat_satellite",
        "assets": [
            {"asset_id": "TR-001", "temperature_c": 78.5, "status": "critical"},
            {"asset_id": "TR-002", "temperature_c": 71.2, "status": "high"},
            {"asset_id": "RD-001", "temperature_c": 72.0, "status": "critical"},
            {"asset_id": "RF-001", "temperature_c": 52.0, "status": "critical"},
            {"asset_id": "RW-001", "temperature_c": 68.5, "status": "high"},
        ]
    }

@router.get("/status/{asset_id}")
async def monitor_asset_status(asset_id: str):
    return {
        "asset_id": asset_id,
        "temperature_c": 78.5,
        "status": "critical",
        "last_updated": datetime.now().isoformat(),
        "source": "landsat_satellite"
    }

@router.get("/alerts")
async def get_recent_alerts(limit: int = 20):
    return {
        "alerts": [
            {"asset_id": "TR-001", "message": "Temperature exceeded 85°C", "severity": "critical", "time": "2026-04-19T11:30:00"},
            {"asset_id": "RD-001", "message": "Asphalt temperature at softening threshold", "severity": "high", "time": "2026-04-19T12:00:00"},
            {"asset_id": "RF-001", "message": "Iron roof temperature dangerous for residents", "severity": "critical", "time": "2026-04-19T12:15:00"},
        ][:limit]
    }

@router.get("/alerts/{asset_id}")
async def get_asset_alert_history(asset_id: str, limit: int = 10):
    return {
        "asset_id": asset_id,
        "alerts": [
            {"message": "Temperature exceeded 85°C", "severity": "critical", "time": "2026-04-19T11:30:00"},
            {"message": "Temperature exceeded 75°C", "severity": "high", "time": "2026-04-18T14:20:00"},
            {"message": "Temperature exceeded 65°C", "severity": "moderate", "time": "2026-04-17T13:00:00"},
        ][:limit]
    }