from fastapi import APIRouter
from datetime import datetime
from app.services.ml_prediction import predict_temperature
from app.services.db_service import get_all_assets, get_recent_alerts, save_alert, get_asset

router = APIRouter()

def get_status(temp_c):
    if temp_c >= 55:
        return "critical"
    elif temp_c >= 48:
        return "high"
    elif temp_c >= 40:
        return "moderate"
    else:
        return "normal"

@router.get("/status")
async def monitor_current_status():
    assets = get_all_assets()
    results = []
    alerts_triggered = 0
    
    for asset in assets:
        temp = predict_temperature(
            asset.get("ndvi", 0.15),
            asset.get("ndbi", 0.40),
            asset.get("ndwi", -0.10),
            datetime.now().month,
            asset.get("city", "Nigeria")
        )
        
        status = get_status(temp)
        
        # Save alert if critical or high
        if status in ["critical", "high"]:
            save_alert(asset["asset_id"], status, f"Temperature reached {temp:.1f}°C", temp)
            alerts_triggered += 1
        
        results.append({
            "asset_id": asset["asset_id"],
            "name": asset.get("name", asset["asset_id"]),
            "type": asset.get("type", "transformer"),
            "voltage_kv": asset.get("voltage_kv", "Unknown"),
            "temperature_c": temp,
            "satellite_lst": asset.get("lst_celsius", None),
            "status": status
        })
    
    return {
        "timestamp": datetime.now().isoformat(),
        "source": "ai_model_prediction",
        "total_assets": len(results),
        "alerts_triggered": alerts_triggered,
        "assets": results
    }

@router.get("/status/{asset_id}")
async def monitor_asset_status(asset_id: str):
    asset = get_asset(asset_id)
    
    if not asset:
        return {"error": "Asset not found"}
    
    temp = predict_temperature(
        asset.get("ndvi", 0.15),
        asset.get("ndbi", 0.40),
        asset.get("ndwi", -0.10),
        datetime.now().month,
        asset.get("city", "Nigeria")
    )
    
    return {
        "asset_id": asset_id,
        "name": asset.get("name", asset_id),
        "type": asset.get("type", "transformer"),
        "voltage_kv": asset.get("voltage_kv", "Unknown"),
        "location": {"lat": asset["latitude"], "lon": asset["longitude"]},
        "current_temperature_c": temp,
        "satellite_lst_c": asset.get("lst_celsius", None),
        "ndvi": asset.get("ndvi", None),
        "ndbi": asset.get("ndbi", None),
        "ndwi": asset.get("ndwi", None),
        "status": get_status(temp),
        "last_updated": datetime.now().isoformat()
    }

@router.get("/alerts")
async def get_recent_alerts_endpoint(limit: int = 20):
    alerts = get_recent_alerts(limit)
    return {"alerts": alerts, "total": len(alerts)}
