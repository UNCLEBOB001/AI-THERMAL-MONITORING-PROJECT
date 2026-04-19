from fastapi import APIRouter, HTTPException
from app.models.prediction import PredictionRequest, PredictionResponse
from app.services.ml_prediction import predict_asset_failure

router = APIRouter()

@router.post("/asset", response_model=PredictionResponse)
async def get_prediction(request: PredictionRequest):
    prediction = await predict_asset_failure(request.asset_id, request.forecast_hours)
    if prediction is None:
        raise HTTPException(status_code=404, detail="Asset not found")
    return prediction

@router.get("/asset/{asset_id}")
async def get_prediction_by_id(asset_id: str, forecast_hours: int = 6):
    prediction = await predict_asset_failure(asset_id, forecast_hours)
    if prediction is None:
        raise HTTPException(status_code=404, detail="Asset not found")
    return prediction