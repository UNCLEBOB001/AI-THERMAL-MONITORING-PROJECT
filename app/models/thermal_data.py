from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class ThermalReading(BaseModel):
    id: Optional[str] = None
    location_lat: float
    location_lon: float
    surface_temperature_celsius: float
    air_temperature_celsius: Optional[float] = None
    humidity_percent: Optional[float] = None
    source: str
    timestamp: datetime
    asset_id: Optional[str] = None

class ThermalDataResponse(BaseModel):
    status: str
    data: List[ThermalReading]