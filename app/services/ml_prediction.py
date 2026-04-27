import joblib
import os
import numpy as np
from datetime import datetime, timedelta

MODEL_PATH = "ai_model/models/urban_heat_model.pkl"
SCALER_PATH = "ai_model/models/scaler.pkl"

model = None
scaler = None

def load_model():
    global model, scaler
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        print("Model loaded successfully")
        return True
    print("Model not found at", MODEL_PATH)
    return False

def predict_temperature(ndvi, ndbi, ndwi, month, city):
    """Predict temperature using trained Random Forest model"""
    global model, scaler
    
    if model is None:
        if not load_model():
            return 42.0
    
    city_code = 1 if city.lower() == 'lagos' else 0
    month_sin = np.sin(2 * np.pi * month / 12)
    month_cos = np.cos(2 * np.pi * month / 12)
    
    features = np.array([[
        ndvi, ndbi, ndwi, month, month_sin, month_cos, city_code
    ]])
    
    features_scaled = scaler.transform(features)
    prediction = model.predict(features_scaled)[0]
    
    return round(prediction, 1)

async def predict_asset_failure(asset_id: str, forecast_hours: int = 6):
    """Predict failure probability for an asset"""
    
    # This is where you would fetch historical data for the asset
    # For now, use mock data with temperature from model
    
    # Mock asset data (in production, fetch from database)
    mock_assets = {
        "TR-001": {"ndvi": 0.15, "ndbi": 0.42, "ndwi": -0.10, "city": "Lagos"},
        "TR-002": {"ndvi": 0.12, "ndbi": 0.45, "ndwi": -0.08, "city": "Lagos"},
        "RD-001": {"ndvi": 0.18, "ndbi": 0.38, "ndwi": -0.05, "city": "Lagos"},
        "RF-001": {"ndvi": 0.10, "ndbi": 0.50, "ndwi": -0.12, "city": "Lagos"},
        "RW-001": {"ndvi": 0.20, "ndbi": 0.35, "ndwi": -0.03, "city": "Abuja"},
    }
    
    if asset_id not in mock_assets:
        # Return mock for unknown assets
        return {
            "asset_id": asset_id,
            "current_temperature": 42.0,
            "predicted_temperature_peak": 46.0,
            "peak_time": (datetime.now() + timedelta(hours=3)).isoformat(),
            "failure_probability_percent": 45.0,
            "risk_level": "moderate",
            "recommended_action": "Monitor closely"
        }
    
    asset = mock_assets[asset_id]
    current_temp = predict_temperature(
        asset["ndvi"], asset["ndbi"], asset["ndwi"], 
        datetime.now().month, asset["city"]
    )
    
    # Determine risk level based on temperature
    if current_temp >= 50:
        risk = "critical"
        prob = 85.0
        action = "Reduce load by 30 percent and deploy cooling"
    elif current_temp >= 45:
        risk = "high"
        prob = 65.0
        action = "Prepare cooling measures"
    elif current_temp >= 38:
        risk = "moderate"
        prob = 35.0
        action = "Monitor closely"
    else:
        risk = "low"
        prob = 10.0
        action = "Normal monitoring only"
    
    return {
        "asset_id": asset_id,
        "current_temperature": current_temp,
        "predicted_temperature_peak": round(current_temp + 4.0, 1),
        "peak_time": (datetime.now() + timedelta(hours=forecast_hours // 2)).isoformat(),
        "failure_probability_percent": prob,
        "risk_level": risk,
        "recommended_action": action
    }