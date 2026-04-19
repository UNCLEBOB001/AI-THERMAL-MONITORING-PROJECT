from fastapi import APIRouter

router = APIRouter()

@router.get("/suggest/{asset_id}")
async def suggest_mitigation(asset_id: str):
    suggestions = {
        "TR-001": {
            "asset_id": asset_id,
            "asset_type": "transformer",
            "risk_level": "critical",
            "mitigation_strategies": [
                {"action": "Reduce load by 30%", "priority": "immediate", "estimated_temp_reduction_c": 5},
                {"action": "Install reflective shade structure", "priority": "within_24_hours", "estimated_temp_reduction_c": 12},
                {"action": "Apply cooling mist", "priority": "immediate", "estimated_temp_reduction_c": 8},
            ]
        },
        "RD-001": {
            "asset_id": asset_id,
            "asset_type": "asphalt_road",
            "risk_level": "critical",
            "mitigation_strategies": [
                {"action": "Apply cool pavement coating", "priority": "within_48_hours", "estimated_temp_reduction_c": 8},
                {"action": "Plant shade trees along roadside", "priority": "within_1_week", "estimated_temp_reduction_c": 4},
            ]
        },
        "RF-001": {
            "asset_id": asset_id,
            "asset_type": "iron_roof",
            "risk_level": "critical",
            "mitigation_strategies": [
                {"action": "Apply lime wash paint to roofs", "priority": "within_24_hours", "estimated_temp_reduction_c": 10},
                {"action": "Install ventilated roof spacers", "priority": "within_1_week", "estimated_temp_reduction_c": 6},
            ]
        }
    }
    
    if asset_id not in suggestions:
        return {
            "asset_id": asset_id,
            "risk_level": "low",
            "mitigation_strategies": [],
            "message": "No mitigation needed at this time"
        }
    
    return suggestions[asset_id]

@router.post("/apply/{asset_id}")
async def apply_mitigation(asset_id: str, action: str = None):
    return {
        "status": "executed",
        "asset_id": asset_id,
        "action_applied": action or "load_shedding",
        "message": "Mitigation action has been triggered",
        "timestamp": "2026-04-19T12:30:00"
    }