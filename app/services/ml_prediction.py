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
    from app.services.db_service import get_asset
    
    asset = get_asset(asset_id)
    if not asset:
        return {"asset_id": asset_id, "error": "Asset not found"}
    
    current_temp = predict_temperature(
        asset.get('ndvi', 0.15),
        asset.get('ndbi', 0.40),
        asset.get('ndwi', -0.10),
        datetime.now().month,
        asset.get('city', 'Nigeria')
    )
    
    # Get satellite LST for comparison
    satellite_lst = asset.get('lst_celsius', None)
    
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
    
    # Save prediction to database
    from app.services.db_service import save_prediction
    save_prediction(asset_id, current_temp, forecast_hours)
    
    return {
        "asset_id": asset_id,
        "asset_name": asset.get('name', asset_id),
        "current_temperature": current_temp,
        "satellite_temperature": satellite_lst,
        "predicted_temperature_peak": round(current_temp + 4.0, 1),
        "peak_time": (datetime.now() + timedelta(hours=forecast_hours // 2)).isoformat(),
        "failure_probability_percent": prob,
        "risk_level": risk,
        "recommended_action": action
    }
