from fastapi import APIRouter
from datetime import datetime
from app.services.ml_prediction import predict_temperature
from app.services.db_service import get_all_assets, get_asset

router = APIRouter()

def get_risk_level(temp_c):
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
    assets = get_all_assets()
    results = []
    
    for asset in assets:
        predicted_temp = predict_temperature(
            asset.get("ndvi", 0.15),
            asset.get("ndbi", 0.40),
            asset.get("ndwi", -0.10),
            datetime.now().month,
            asset.get("city", "Nigeria")
        )
        
        risk = get_risk_level(predicted_temp)
        
        results.append({
            "asset_id": asset["asset_id"],
            "name": asset.get("name", asset["asset_id"]),
            "type": asset.get("type", "transformer"),
            "voltage_kv": asset.get("voltage_kv", "Unknown"),
            "location": {"lat": asset["latitude"], "lon": asset["longitude"]},
            "temperature_c": predicted_temp,
            "satellite_lst": asset.get("lst_celsius", None),
            "risk_level": risk,
            "is_heat_prone": risk in ["high", "critical"]
        })
    
    return {
        "status": "success",
        "timestamp": datetime.now().isoformat(),
        "total_assets": len(results),
        "heat_prone_count": len([r for r in results if r["is_heat_prone"]]),
        "heat_prone_assets": [r for r in results if r["is_heat_prone"]]
    }

@router.get("/heat-prone/{asset_id}")
async def detect_asset_heat_prone(asset_id: str):
    asset = get_asset(asset_id)
    
    if not asset:
        return {"asset_id": asset_id, "is_heat_prone": False, "error": "Asset not found"}
    
    predicted_temp = predict_temperature(
        asset.get("ndvi", 0.15),
        asset.get("ndbi", 0.40),
        asset.get("ndwi", -0.10),
        datetime.now().month,
        asset.get("city", "Nigeria")
    )
    
    risk = get_risk_level(predicted_temp)
    
    return {
        "asset_id": asset_id,
        "name": asset.get("name", asset_id),
        "type": asset.get("type", "transformer"),
        "voltage_kv": asset.get("voltage_kv", "Unknown"),
        "location": {"lat": asset["latitude"], "lon": asset["longitude"]},
        "current_temperature_c": predicted_temp,
        "satellite_lst_c": asset.get("lst_celsius", None),
        "ndvi": asset.get("ndvi", None),
        "ndbi": asset.get("ndbi", None),
        "ndwi": asset.get("ndwi", None),
        "risk_level": risk,
        "is_heat_prone": risk in ["high", "critical"],
        "detected_at": datetime.now().isoformat()
    }
