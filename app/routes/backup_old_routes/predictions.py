from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/{asset_id}")
async def get_prediction(asset_id: str, forecast_hours: int = 6):
    """
    Predict future temperature and failure probability for an asset.
    Uses historical satellite data and ML model.
    """
    # Mock prediction - replace with actual ML model later
    predictions = {
        "TR-001": {"current_temp": 78.5, "peak_temp": 92.3, "prob": 85, "risk": "critical"},
        "TR-002": {"current_temp": 71.2, "peak_temp": 79.0, "prob": 65, "risk": "high"},
        "RW-001": {"current_temp": 68.5, "peak_temp": 74.0, "prob": 55, "risk": "high"},
        "RD-001": {"current_temp": 72.0, "peak_temp": 80.0, "prob": 78, "risk": "critical"},
        "RF-001": {"current_temp": 52.0, "peak_temp": 58.0, "prob": 88, "risk": "critical"},
    }
    
    if asset_id not in predictions:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    data = predictions[asset_id]
    peak_time = datetime.now() + timedelta(hours=forecast_hours // 2)
    
    return {
        "asset_id": asset_id,
        "current_temperature_c": data["current_temp"],
        "predicted_peak_temperature_c": data["peak_temp"],
        "peak_time": peak_time.isoformat(),
        "failure_probability_percent": data["prob"],
        "risk_level": data["risk"]
    }