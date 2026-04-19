import math

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    # Calculate distance between two coordinates in kilometers using Haversine formula
    R = 6371
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = math.sin(delta_lat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c

def is_point_in_bounds(lat: float, lon: float, bounds: dict) -> bool:
    return (bounds["lat_min"] <= lat <= bounds["lat_max"] and 
            bounds["lon_min"] <= lon <= bounds["lon_max"])

def get_lagos_zone(lat: float, lon: float) -> str:
    from app.utils.constants import LAGOS_ZONES
    for zone_name, bounds in LAGOS_ZONES.items():
        if is_point_in_bounds(lat, lon, bounds):
            return zone_name
    return "Unknown"

def get_abuja_zone(lat: float, lon: float) -> str:
    from app.utils.constants import ABUJA_ZONES
    for zone_name, bounds in ABUJA_ZONES.items():
        if is_point_in_bounds(lat, lon, bounds):
            return zone_name
    return "Unknown"