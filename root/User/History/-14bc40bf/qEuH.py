import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    database_url: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/urban_heat_db")
    goes16_satellite_endpoint: str = os.getenv("GOES16_SATELLITE_ENDPOINT", "https://goes16-api.example.com")
    sms_gateway_url: str = os.getenv("SMS_GATEWAY_URL", "https://sms-api.example.com")
    sms_api_key: str = os.getenv("SMS_API_KEY", "your_sms_api_key_here")
    drone_api_endpoint: str = os.getenv("DRONE_API_ENDPOINT", "https://drone-control.example.com")
    lstm_model_path: str = os.getenv("LSTM_MODEL_PATH", "models/lstm_thermal_model.h5")
    
    lagos_bounds: dict = {"lat_min": 6.4, "lat_max": 6.7, "lon_min": 3.2, "lon_max": 3.45}
    abuja_bounds: dict = {"lat_min": 9.0, "lat_max": 9.2, "lon_min": 7.4, "lon_max": 7.6}

settings = Settings()