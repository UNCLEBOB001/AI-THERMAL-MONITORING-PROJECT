from fastapi import APIRouter
from app.services.mitigation_engine import get_mitigation_actions
from app.models.mitigation import MitigationResponse

router = APIRouter()

@router.get("/recommendations/{asset_id}", response_model=MitigationResponse)
async def get_recommendations(asset_id: str):
    actions = await get_mitigation_actions(asset_id)
    return MitigationResponse(status="success", actions=actions)

@router.post("/execute/{action_id}")
async def execute_mitigation(action_id: str):
    return {"status": "executed", "action_id": action_id, "message": "Mitigation action triggered"}