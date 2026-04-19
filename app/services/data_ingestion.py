from datetime import datetime
from typing import List
from app.models.thermal_data import ThermalReading

async def get_thermal_readings(lat_min: float, lat_max: float, lon_min: float, lon_max: float) -> List[ThermalReading]:
    # This is a mock function. In production, this would query the database.
    mock_readings = [
        ThermalReading(
            id="1",
            location_lat=6.5,
            location_lon=3.35,
            surface_temperature_celsius=78.5,
            source="iot",
            timestamp=datetime.now(),
            asset_id="T-102"
        ),
        ThermalReading(
            id="2",
            location_lat=9.1,
            location_lon=7.5,
            surface_temperature_celsius=65.2,
            source="satellite",
            timestamp=datetime.now(),
            asset_id="R-45"
        )
    ]
    return mock_readings

async def ingest_reading(reading: ThermalReading):
    # Save to database
    return reading.id