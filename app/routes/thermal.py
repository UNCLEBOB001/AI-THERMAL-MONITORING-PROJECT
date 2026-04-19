from fastapi import APIRouter, Query
from app.services.data_ingestion import get_thermal_readings
from app.models.thermal_data import ThermalDataResponse

router = APIRouter()

@router.get("/live", response_model=ThermalDataResponse)
async def get_live_thermal_data(
    lat_min: float = Query(...),
    lat_max: float = Query(...),
    lon_min: float = Query(...),
    lon_max: float = Query(...)
):
    readings = await get_thermal_readings(lat_min, lat_max, lon_min, lon_max)
    return ThermalDataResponse(status="success", data=readings)

@router.get("/asset/{asset_id}")
async def get_asset_thermal_history(asset_id: str, hours: int = 24):
    from app.services.thermal_processing import get_asset_history
    history = await get_asset_history(asset_id, hours)
    return {"asset_id": asset_id, "history": history}

@router.post("/ingest/drone")
async def ingest_drone_data(reading: dict):
    return {"status": "ingested", "message": "Drone data received"}

@router.post("/ingest/satellite")
async def ingest_satellite_data(reading: dict):
    return {"status": "ingested", "message": "Satellite data received"}