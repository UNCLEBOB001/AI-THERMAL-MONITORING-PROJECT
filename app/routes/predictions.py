from fastapi import APIRouter, HTTPException
from app.services.ml_prediction import predict_asset_failure

router = APIRouter()

@router.get("/{asset_id}")
async def get_prediction(asset_id: str, forecast_hours: int = 6):
    result = await predict_asset_failure(asset_id, forecast_hours)
    return result

@router.post("/asset")
async def post_prediction(asset_id: str, forecast_hours: int = 6):
    result = await predict_asset_failure(asset_id, forecast_hours)
    return result