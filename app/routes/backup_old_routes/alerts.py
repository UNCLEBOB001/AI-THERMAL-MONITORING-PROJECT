from fastapi import APIRouter
from app.services.alert_service import send_alert

router = APIRouter()

@router.post("/send")
async def send_manual_alert(asset_id: str, message: str, channel: str = "sms"):
    result = await send_alert(asset_id, message, channel)
    return result

@router.get("/history/{asset_id}")
async def get_alert_history(asset_id: str, limit: int = 10):
    alerts = [
        {"timestamp": "2026-04-19T12:00:00", "message": "High temperature warning", "channel": "sms"},
        {"timestamp": "2026-04-19T10:30:00", "message": "Moderate risk detected", "channel": "dashboard"},
    ]
    return {"asset_id": asset_id, "alerts": alerts[:limit]}