from fastapi import APIRouter
from datetime import datetime
from app.services.ml_prediction import predict_temperature

router = APIRouter()

assets = {
    "TR-001": {"ndvi": 0.15, "ndbi": 0.42, "ndwi": -0.10, "city": "Lagos", "type": "transformer"},
    "TR-002": {"ndvi": 0.12, "ndbi": 0.45, "ndwi": -0.08, "city": "Lagos", "type": "transformer"},
    "RD-001": {"ndvi": 0.18, "ndbi": 0.38, "ndwi": -0.05, "city": "Lagos", "type": "asphalt_road"},
    "RF-001": {"ndvi": 0.10, "ndbi": 0.50, "ndwi": -0.12, "city": "Lagos", "type": "iron_roof"},
    "RW-001": {"ndvi": 0.20, "ndbi": 0.35, "ndwi": -0.03, "city": "Abuja", "type": "rail_line"},
}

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
    """Get current thermal status using AI model predictions"""
    
    results = []
    for asset_id, props in assets.items():
        temp = predict_temperature(
            props["ndvi"], 
            props["ndbi"], 
            props["ndwi"], 
            datetime.now().month, 
            props["city"]
        )
        
        results.append({
            "asset_id": asset_id,
            "type": props["type"],
            "temperature_c": temp,
            "status": get_status(temp),
            "city": props["city"]
        })
    
    return {
        "timestamp": datetime.now().isoformat(),
        "source": "ai_model_prediction",
        "assets": results
    }

@router.get("/status/{asset_id}")
async def monitor_asset_status(asset_id: str):
    """Get current status of a single asset"""
    
    if asset_id not in assets:
        return {"error": "Asset not found"}
    
    props = assets[asset_id]
    temp = predict_temperature(
        props["ndvi"], 
        props["ndbi"], 
        props["ndwi"], 
        datetime.now().month, 
        props["city"]
    )
    
    return {
        "asset_id": asset_id,
        "type": props["type"],
        "city": props["city"],
        "temperature_c": temp,
        "status": get_status(temp),
        "last_updated": datetime.now().isoformat(),
        "source": "ai_model_prediction"
    }

@router.get("/alerts")
async def get_recent_alerts(limit: int = 20):
    """Generate alerts based on AI predictions"""
    
    alerts = []
    for asset_id, props in assets.items():
        temp = predict_temperature(
            props["ndvi"], 
            props["ndbi"], 
            props["ndwi"], 
            datetime.now().month, 
            props["city"]
        )
        
        if temp >= 48:
            alerts.append({
                "asset_id": asset_id,
                "type": props["type"],
                "message": f"Temperature reached {temp}°C",
                "severity": get_status(temp),
                "time": datetime.now().isoformat()
            })
    
    return {"alerts": alerts[:limit]}

@router.get("/alerts/{asset_id}")
async def get_asset_alert_history(asset_id: str, limit: int = 10):
    """Get alert history for a specific asset"""
    
    if asset_id not in assets:
        return {"error": "Asset not found"}
    
    # In production, fetch from database
    # For now, generate mock history
    return {
        "asset_id": asset_id,
        "alerts": [
            {"message": "Temperature exceeded threshold", "severity": "high", "time": "2026-04-19T14:30:00"},
            {"message": "Temperature returned to normal", "severity": "info", "time": "2026-04-19T18:00:00"},
        ][:limit]
    }