from pydantic import BaseModel
from datetime import datetime

class PredictionRequest(BaseModel):
    asset_id: str
    forecast_hours: int = 6

class PredictionResponse(BaseModel):
    asset_id: str
    current_temperature: float
    predicted_temperature_peak: float
    peak_time: datetime
    failure_probability_percent: float
    risk_level: str
    recommended_action: str