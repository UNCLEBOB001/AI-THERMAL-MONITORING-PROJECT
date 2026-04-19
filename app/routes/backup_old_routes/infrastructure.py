from fastapi import APIRouter
from app.services.risk_assessment import assess_all_assets

router = APIRouter()

@router.get("/assets")
async def get_all_assets():
    assets = [
        {"asset_id": "T-102", "type": "transformer", "location": "Lagos Zone 4", "status": "active"},
        {"asset_id": "R-45", "type": "rail_line", "location": "Abuja Metro", "status": "active"},
        {"asset_id": "S-89", "type": "solar_pv", "location": "Lagos Industrial", "status": "active"},
    ]
    return {"assets": assets}

@router.get("/assets/risk")
async def get_assets_at_risk():
    risks = await assess_all_assets()
    return {"risks": risks}

@router.get("/assets/{asset_id}")
async def get_asset_details(asset_id: str):
    return {"asset_id": asset_id, "details": "Asset information would be here"}