from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    database_url: str = "postgresql://user:password@localhost:5432/urban_heat_db"
    goes16_satellite_endpoint: str = "https://goes16-api.example.com"
    sms_gateway_url: str = "https://sms-api.example.com"
    sms_api_key: str = "your_sms_api_key_here"
    drone_api_endpoint: str = "https://drone-control.example.com"
    lstm_model_path: str = "models/lstm_thermal_model.h5"
    
    lagos_bounds: dict = {"lat_min": 6.4, "lat_max": 6.7, "lon_min": 3.2, "lon_max": 3.45}
    abuja_bounds: dict = {"lat_min": 9.0, "lat_max": 9.2, "lon_min": 7.4, "lon_max": 7.6}
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()