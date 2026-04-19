import numpy as np
from datetime import datetime, timedelta
from app.models.prediction import PredictionResponse

async def predict_asset_failure(asset_id: str, forecast_hours: int) -> PredictionResponse:
    # This is a mock prediction. In production, this would load a trained LSTM model.
    
    # Simulate different predictions for different assets
    mock_predictions = {
        "T-102": {"current_temp": 78.5, "peak_temp": 92.3, "prob": 85, "risk": "critical"},
        "R-45": {"current_temp": 65.2, "peak_temp": 71.0, "prob": 35, "risk": "moderate"},
        "S-89": {"current_temp": 58.0, "peak_temp": 62.5, "prob": 15, "risk": "low"},
    }
    
    if asset_id not in mock_predictions:
        return None
    
    data = mock_predictions[asset_id]
    peak_time = datetime.now() + timedelta(hours=forecast_hours // 2)
    
    # Determine recommended action based on risk level
    if data["risk"] == "critical":
        action = "Reduce load by 30 percent and deploy cooling mist"
    elif data["risk"] == "moderate":
        action = "Monitor closely and prepare cooling measures"
    else:
        action = "Normal monitoring only"
    
    return PredictionResponse(
        asset_id=asset_id,
        current_temperature=data["current_temp"],
        predicted_temperature_peak=data["peak_temp"],
        peak_time=peak_time,
        failure_probability_percent=data["prob"],
        risk_level=data["risk"],
        recommended_action=action
    )