from fastapi import APIRouter

router = APIRouter()

@router.get("/{asset_id}")
async def get_mitigation_recommendations(asset_id: str):
    """
    Get mitigation recommendations for an asset based on satellite thermal data.
    """
    recommendations = {
        "TR-001": [
            {"action": "Reduce load by 30%", "priority": "immediate", "estimated_temp_reduction": 5},
            {"action": "Install reflective shade structure", "priority": "24 hours", "estimated_temp_reduction": 12},
        ],
        "RD-001": [
            {"action": "Apply cool pavement coating", "priority": "48 hours", "estimated_temp_reduction": 8},
            {"action": "Plant shade trees along roadside", "priority": "1 week", "estimated_temp_reduction": 4},
        ],
        "RF-001": [
            {"action": "Apply lime wash paint to roofs", "priority": "24 hours", "estimated_temp_reduction": 10},
            {"action": "Install ventilated roof spacers", "priority": "1 week", "estimated_temp_reduction": 6},
        ],
    }
    
    if asset_id not in recommendations:
        return {"asset_id": asset_id, "recommendations": [], "message": "No active risks for this asset"}
    
    return {
        "asset_id": asset_id,
        "source": "satellite_thermal_analysis",
        "recommendations": recommendations[asset_id]
    }