from fastapi import APIRouter

router = APIRouter()

@router.get("/heat-prone")
async def detect_heat_prone_infrastructures():
    return {
        "status": "success",
        "heat_prone_assets": [
            {"asset_id": "TR-001", "type": "transformer", "location": "Lagos Ikeja", "risk_level": "critical"},
            {"asset_id": "TR-002", "type": "transformer", "location": "Lagos Apapa", "risk_level": "high"},
            {"asset_id": "RD-001", "type": "asphalt_road", "location": "Third Mainland Bridge", "risk_level": "critical"},
            {"asset_id": "RF-001", "type": "iron_roof", "location": "Makoko Settlement", "risk_level": "critical"},
            {"asset_id": "RW-001", "type": "rail_line", "location": "Abuja-Kaduna", "risk_level": "high"},
        ]
    }

@router.get("/heat-prone/{asset_id}")
async def detect_asset_heat_prone(asset_id: str):
    return {
        "asset_id": asset_id,
        "is_heat_prone": True,
        "current_temperature_c": 78.5,
        "risk_level": "critical",
        "detected_at": "2026-04-19T12:00:00"
    }