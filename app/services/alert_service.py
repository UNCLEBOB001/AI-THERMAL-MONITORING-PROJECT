import httpx
from app.config import settings

async def send_alert(asset_id: str, message: str, channel: str = "sms") -> dict:
    # Send SMS alert
    if channel == "sms":
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    settings.sms_gateway_url,
                    json={
                        "api_key": settings.sms_api_key,
                        "message": f"URBAN HEAT ALERT for {asset_id}: {message}",
                        "recipients": ["+2348012345678"]
                    }
                )
                return {"status": "sent", "channel": "sms", "asset_id": asset_id}
        except Exception as e:
            return {"status": "failed", "error": str(e)}
    
    # Dashboard notification
    return {"status": "sent", "channel": "dashboard", "asset_id": asset_id}

async def send_bulk_alerts(alerts: list) -> list:
    results = []
    for alert in alerts:
        result = await send_alert(alert["asset_id"], alert["message"], alert.get("channel", "sms"))
        results.append(result)
    return results