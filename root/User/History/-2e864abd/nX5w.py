from pydantic import BaseModel
from enum import Enum
from typing import Optional

class AssetType(str, Enum):
    TRANSFORMER = "transformer"
    SOLAR_PV = "solar_pv"
    ASPHALT_ROAD = "asphalt_road"
    RAIL_LINE = "rail_line"
    IRON_ROOF = "iron_roof"
    COMMUNICATION_TOWER = "communication_tower"

class InfrastructureAsset(BaseModel):
    asset_id: str
    asset_type: AssetType
    location_lat: float
    location_lon: float
    installation_date: str
    material: Optional[str] = None
    capacity_mw: Optional[float] = None
    criticality_level: str

class InfrastructureRisk(BaseModel):
    asset_id: str
    asset_type: AssetType
    current_temperature: float
    risk_level: str
    failure_probability_percent: float
    predicted_failure_hours: Optional[float] = None