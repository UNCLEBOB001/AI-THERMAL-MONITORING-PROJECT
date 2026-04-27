from fastapi import APIRouter
from datetime import datetime
from app.services.ml_prediction import predict_temperature

router = APIRouter()

# Asset database with their features
assets = {
    "TR-001": {"ndvi": 0.15, "ndbi": 0.42, "ndwi": -0.10, "city": "Lagos", "type": "transformer"},
    "TR-002": {"ndvi": 0.12, "ndbi": 0.45, "ndwi": -0.08, "city": "Lagos", "type": "transformer"},
    "RD-001": {"ndvi": 0.18, "ndbi": 0.38, "ndwi": -0.05, "city": "Lagos", "type": "asphalt_road"},
    "RF-001": {"ndvi": 0.10, "ndbi": 0.50, "ndwi": -0.12, "city": "Lagos", "type": "iron_roof"},
    "RW-001": {"ndvi": 0.20, "ndbi": 0.35, "ndwi": -0.03, "city": "Abuja", "type": "rail_line"},
}

def get_risk_level(temp_c):
    """Determine risk level from temperature"""
    if temp_c >= 55:
        return "critical"
    elif temp_c >= 48:
        return "high"
    elif temp_c >= 40:
        return "moderate"
    else:
        return "low"

@router.get("/heat-prone")
async def detect_heat_prone_infrastructures():
    """Detect which infrastructures are heat-prone using AI model"""
    results = []
    
    for asset_id, props in assets.items():
        # Use AI model to predict temperature
        predicted_temp = predict_temperature(
            props["ndvi"], 
            props["ndbi"], 
            props["ndwi"], 
            datetime.now().month, 
            props["city"]
        )
        
        risk = get_risk_level(predicted_temp)
        
        results.append({
            "asset_id": asset_id,
            "type": props["type"],
            "location": props["city"],
            "temperature_c": predicted_temp,
            "risk_level": risk,
            "is_heat_prone": risk in ["high", "critical"]
        })
    
    return {
        "status": "success",
        "timestamp": datetime.now().isoformat(),
        "heat_prone_assets": results
    }

@router.get("/heat-prone/{asset_id}")
async def detect_asset_heat_prone(asset_id: str):
    """Check if a specific asset is heat-prone using AI model"""
    
    if asset_id not in assets:
        return {
            "asset_id": asset_id,
            "is_heat_prone": False,
            "error": "Asset not found"
        }
    
    props = assets[asset_id]
    
    # Use AI model to predict temperature
    predicted_temp = predict_temperature(
        props["ndvi"], 
        props["ndbi"], 
        props["ndwi"], 
        datetime.now().month, 
        props["city"]
    )
    
    risk = get_risk_level(predicted_temp)
    
    return {
        "asset_id": asset_id,
        "type": props["type"],
        "location": props["city"],
        "current_temperature_c": predicted_temp,
        "risk_level": risk,
        "is_heat_prone": risk in ["high", "critical"],
        "detected_at": datetime.now().isoformat()
    }