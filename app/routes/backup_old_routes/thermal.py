from fastapi import APIRouter, Query
from datetime import datetime
from typing import Optional

router = APIRouter()

@router.get("/live")
async def get_live_thermal(
    lat_min: float = Query(..., description="Minimum latitude"),
    lat_max: float = Query(..., description="Maximum latitude"),
    lon_min: float = Query(..., description="Minimum longitude"),
    lon_max: float = Query(..., description="Maximum longitude")
):
    """
    Get current land surface temperature from satellite for a bounding box.
    Uses GOES-16 or Landsat data.
    """
    # This will call Google Earth Engine API
    return {
        "status": "success",
        "source": "landsat",
        "timestamp": datetime.now().isoformat(),
        "data": [
            {"lat": 6.5, "lon": 3.35, "surface_temp_c": 78.5},
            {"lat": 6.52, "lon": 3.36, "surface_temp_c": 76.2},
        ]
    }


@router.get("/history")
async def get_thermal_history(
    asset_id: str = Query(..., description="Asset ID"),
    days: int = Query(7, description="Number of days of history")
):
    """
    Get historical satellite temperatures for a specific asset.
    """
    return {
        "asset_id": asset_id,
        "source": "landsat",
        "history": [
            {"date": "2026-04-18", "surface_temp_c": 77.5},
            {"date": "2026-04-17", "surface_temp_c": 75.2},
            {"date": "2026-04-16", "surface_temp_c": 72.1},
        ]
    }