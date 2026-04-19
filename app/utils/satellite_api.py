import httpx
from app.config import settings

async def fetch_goes16_thermal(lat: float, lon: float) -> dict:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.goes16_satellite_endpoint}/thermal",
                params={"lat": lat, "lon": lon}
            )
            return response.json()
    except Exception as e:
        return {"error": str(e), "temperature": None}

async def fetch_bulk_thermal(bounds: dict) -> list:
    # Fetch thermal data for entire bounding box
    readings = []
    lat_step = 0.05
    lon_step = 0.05
    
    lat = bounds["lat_min"]
    while lat <= bounds["lat_max"]:
        lon = bounds["lon_min"]
        while lon <= bounds["lon_max"]:
            data = await fetch_goes16_thermal(lat, lon)
            readings.append({"lat": lat, "lon": lon, "temperature": data.get("temperature")})
            lon += lon_step
        lat += lat_step
    
    return readings