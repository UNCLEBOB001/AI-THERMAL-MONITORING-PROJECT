from sqlalchemy.orm import Session
from datetime import datetime, timedelta

def save_thermal_reading(db: Session, reading_data: dict):
    # This would save to a ThermalReading table
    # For now, it's a placeholder
    return {"saved": True, "id": "mock_id"}

def get_asset_readings(db: Session, asset_id: str, hours: int):
    # This would query the database for historical readings
    # For now, return mock data
    readings = []
    now = datetime.now()
    for i in range(hours):
        readings.append({
            "timestamp": now - timedelta(hours=i),
            "temperature": 65 + (i % 15)
        })
    return readings