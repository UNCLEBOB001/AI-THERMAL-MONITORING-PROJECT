#!/usr/bin/env python
"""
Daily refresh script for Urban Heat Monitoring
Uses Landsat RT collection with correct band names
"""

import ee
import requests
import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load .env
load_dotenv()

SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')

if not SUPABASE_URL or not SUPABASE_KEY:
    print("ERROR: SUPABASE_URL and SUPABASE_KEY must be set in .env")
    sys.exit(1)

# Initialize Earth Engine
ee.Initialize(project='heat-train-dataset')
print("Earth Engine initialized")

# Region of interest
lagos = ee.Geometry.Rectangle([3.1, 6.3, 3.7, 6.7])
abuja = ee.Geometry.Rectangle([7.2, 8.8, 7.7, 9.3])
roi = lagos.union(abuja)

# RT Collection bands: B1-B11 (not ST_B10)
# Thermal band is B10 (not ST_B10)
def landsatToCelsiusRT(image):
    # For RT collection, thermal band is B10 in Kelvin
    # Scale factor for RT is different
    lstKelvin = image.select('B10').multiply(0.00341802).add(149.0)
    lstCelsius = lstKelvin.subtract(273.15).rename('LST_Celsius')
    return image.addBands(lstCelsius)

def addNDVI_RT(image):
    # NDVI = (NIR - Red) / (NIR + Red)
    # B5 = NIR, B4 = Red
    ndvi = image.normalizedDifference(['B5', 'B4']).rename('NDVI')
    return image.addBands(ndvi)

def addNDBI_RT(image):
    # NDBI = (SWIR1 - NIR) / (SWIR1 + NIR)
    # B6 = SWIR1, B5 = NIR
    ndbi = image.normalizedDifference(['B6', 'B5']).rename('NDBI')
    return image.addBands(ndbi)

def addNDWI_RT(image):
    # NDWI = (Green - NIR) / (Green + NIR)
    # B3 = Green, B5 = NIR
    ndwi = image.normalizedDifference(['B3', 'B5']).rename('NDWI')
    return image.addBands(ndwi)

def get_assets():
    url = f"{SUPABASE_URL}/rest/v1/assets?select=asset_id,longitude,latitude"
    headers = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()

def update_asset(asset_id, ndvi, ndbi, ndwi, lst):
    url = f"{SUPABASE_URL}/rest/v1/assets?asset_id=eq.{asset_id}"
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "ndvi": float(ndvi),
        "ndbi": float(ndbi),
        "ndwi": float(ndwi),
        "lst_celsius": float(lst),
        "last_refreshed": datetime.now().isoformat()
    }
    requests.patch(url, headers=headers, json=data)

def main():
    print(f"[{datetime.now()}] Starting daily refresh")
    
    # Get assets
    assets = get_assets()
    print(f"Found {len(assets)} assets")
    
    if not assets:
        print("No assets found")
        return
    
    # Get recent Landsat RT (last 7 days to ensure data)
    end = datetime.now()
    start = end - timedelta(days=7)
    
    print(f"Querying from {start.date()} to {end.date()}")
    
    collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_RT') \
        .filterBounds(roi) \
        .filterDate(start.strftime('%Y-%m-%d'), end.strftime('%Y-%m-%d')) \
        .filter(ee.Filter.lt('CLOUD_COVER', 30)) \
        .map(landsatToCelsiusRT) \
        .map(addNDVI_RT) \
        .map(addNDBI_RT) \
        .map(addNDWI_RT)
    
    count = collection.size().getInfo()
    print(f"Found {count} recent images")
    
    if count == 0:
        print("No new imagery")
        return
    
    # Use median to reduce cloud effects
    median = collection.select(['LST_Celsius', 'NDVI', 'NDBI', 'NDWI']).median()
    
    updated = 0
    for asset in assets:
        try:
            point = ee.Geometry.Point([asset['longitude'], asset['latitude']])
            
            # Extract values at point
            lst_val = median.select('LST_Celsius').sampleRegions(
                collection=ee.FeatureCollection([ee.Feature(point)]),
                scale=30
            ).first().get('LST_Celsius').getInfo()
            
            ndvi_val = median.select('NDVI').sampleRegions(
                collection=ee.FeatureCollection([ee.Feature(point)]),
                scale=30
            ).first().get('NDVI').getInfo()
            
            ndbi_val = median.select('NDBI').sampleRegions(
                collection=ee.FeatureCollection([ee.Feature(point)]),
                scale=30
            ).first().get('NDBI').getInfo()
            
            ndwi_val = median.select('NDWI').sampleRegions(
                collection=ee.FeatureCollection([ee.Feature(point)]),
                scale=30
            ).first().get('NDWI').getInfo()
            
            update_asset(asset['asset_id'], ndvi_val, ndbi_val, ndwi_val, lst_val)
            updated += 1
            
            if updated % 20 == 0:
                print(f"Updated {updated}/{len(assets)}")
                
        except Exception as e:
            print(f"Error updating {asset['asset_id']}: {e}")
    
    print(f"[{datetime.now()}] Complete! Updated {updated} assets")

if __name__ == "__main__":
    main()
EOF