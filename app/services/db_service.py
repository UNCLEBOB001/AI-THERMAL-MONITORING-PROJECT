from app.supabase_client import supabase
from datetime import datetime

def get_all_assets():
    """Fetch all assets from Supabase"""
    try:
        response = supabase.table('assets').select('*').execute()
        return response.data
    except Exception as e:
        print(f"Error fetching assets: {e}")
        return []

def get_asset(asset_id: str):
    """Fetch a single asset by ID"""
    try:
        response = supabase.table('assets').select('*').eq('asset_id', asset_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error fetching asset {asset_id}: {e}")
        return None

def get_assets_by_city(city: str):
    """Get assets filtered by city"""
    try:
        response = supabase.table('assets').select('*').eq('city', city).execute()
        return response.data
    except Exception as e:
        print(f"Error fetching assets by city: {e}")
        return []

def get_assets_by_risk(threshold: float = 45.0):
    """Get assets with temperature above threshold"""
    try:
        response = supabase.table('assets').select('*').gt('lst_celsius', threshold).execute()
        return response.data
    except Exception as e:
        print(f"Error fetching high-risk assets: {e}")
        return []

def save_alert(asset_id: str, severity: str, message: str, temperature_c: float):
    """Save an alert to Supabase"""
    try:
        data = {
            'asset_id': asset_id,
            'severity': severity,
            'message': message,
            'temperature_c': temperature_c
        }
        response = supabase.table('alerts').insert(data).execute()
        return response.data
    except Exception as e:
        print(f"Error saving alert: {e}")
        return None

def get_recent_alerts(limit: int = 20):
    """Get recent alerts from Supabase"""
    try:
        response = supabase.table('alerts').select('*, assets(name)').order('created_at', desc=True).limit(limit).execute()
        return response.data
    except Exception as e:
        print(f"Error fetching alerts: {e}")
        return []

def save_prediction(asset_id: str, predicted_temp: float, forecast_hours: int, actual_temp: float = None):
    """Save a prediction to Supabase"""
    try:
        data = {
            'asset_id': asset_id,
            'predicted_temp': predicted_temp,
            'actual_temp': actual_temp,
            'forecast_hours': forecast_hours
        }
        response = supabase.table('predictions').insert(data).execute()
        return response.data
    except Exception as e:
        print(f"Error saving prediction: {e}")
        return None
