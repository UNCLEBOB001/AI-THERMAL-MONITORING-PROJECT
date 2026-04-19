from pydantic import BaseModel
from typing import List

class MitigationAction(BaseModel):
    action_id: str
    asset_id: str
    action_type: str
    description: str
    priority: str
    estimated_cost_naira: float
    estimated_temperature_reduction: float

class MitigationResponse(BaseModel):
    status: str
    actions: List[MitigationAction]