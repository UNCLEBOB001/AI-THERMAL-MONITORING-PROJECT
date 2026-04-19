from typing import List, Dict
from datetime import datetime, timedelta

async def process_thermal_data(raw_data: List[Dict]) -> List[Dict]:
    processed = []
    for data in raw_data:
        processed.append({
            "location": f"{data.get('lat')},{data.get('lon')}",
            "temp_celsius": data.get('temperature'),
            "anomaly": data.get('temperature', 0) > 70
        })
    return processed

async def get_asset_history(asset_id: str, hours: int) -> List[Dict]:
    # Mock historical data
    history = []
    now = datetime.now()
    for i in range(hours):
        history.append({
            "timestamp": now - timedelta(hours=i),
            "temperature": 65 + (i % 10)
        })
    return history

async def calculate_heat_rate(asset_id: str) -> float:
    # Calculate how fast temperature is rising per hour
    return 2.5