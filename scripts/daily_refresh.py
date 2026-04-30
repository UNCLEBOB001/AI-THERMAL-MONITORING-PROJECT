#!/usr/bin/env python
"""
Daily refresh script for Urban Heat Monitoring
Processes assets across all of Nigeria
"""

import ee
import requests
import os
import sys
import time
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')

if not SUPABASE_URL or not SUPABASE_KEY:
    print("ERROR: SUPABASE_URL and SUPABASE_KEY must be set")
    sys.exit(1)

ee.Initialize(project='heat-train-dataset')
print("Earth Engine initialized")

# Use all of Nigeria as the region (approximate bounds)
nigeria = ee.Geometry.Rectangle([2.5, 4.0, 14.5, 14.0])
print("Region: All of Nigeria")

def maskL8sr(image):
    qa = image.select('QA_PIXEL')
    cloudShadowBitMask = 1 << 3
    cloudBitMask = 1 << 4
    mask = qa.bitwiseAnd(cloudShadowBitMask).eq(0).And(qa.bitwiseAnd(cloudBitMask).eq(0))
    return image.updateMask(mask)

def addIndices(image):
    lstKelvin = image.select('ST_B10').multiply(0.00341802).add(149.0)
    lstCelsius = lstKelvin.subtract(273.15).rename('LST_Celsius')
    ndvi = image.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI')
    ndbi = image.normalizedDifference(['SR_B6', 'SR_B5']).rename('NDBI')
    ndwi = image.normalizedDifference(['SR_B3', 'SR_B5']).rename('NDWI')
    return image.addBands(lstCelsius).addBands(ndvi).addBands(ndbi).addBands(ndwi)

def get_assets():
    url = f"{SUPABASE_URL}/rest/v1/assets"
    headers = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
    params = {"select": "asset_id,longitude,latitude"}
    resp = requests.get(url, headers=headers, params=params)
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
    return True

def main():
    print(f"[{datetime.now()}] Starting refresh")
    
    assets = get_assets()
    print(f"Found {len(assets)} assets across Nigeria")
    
    # Use 2024 data (known good coverage)
    start = datetime(2024, 1, 1)
    end = datetime(2024, 12, 31)
    
    print(f"Using 2024 imagery")
    
    collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
        .filterBounds(nigeria) \
        .filterDate(start.strftime('%Y-%m-%d'), end.strftime('%Y-%m-%d')) \
        .filter(ee.Filter.lt('CLOUD_COVER', 30)) \
        .map(maskL8sr) \
        .map(addIndices)
    
    count = collection.size().getInfo()
    print(f"Found {count} clear images in 2024")
    
    if count == 0:
        print("No imagery found")
        return
    
    # Use median composite
    median = collection.select(['LST_Celsius', 'NDVI', 'NDBI', 'NDWI']).median()
    
    updated = 0
    failed = 0
    
    for i, asset in enumerate(assets):
        try:
            point = ee.Geometry.Point([asset['longitude'], asset['latitude']])
            
            # Sample all bands at once
            values = median.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=point,
                scale=30
            ).getInfo()
            
            lst = values.get('LST_Celsius')
            ndvi = values.get('NDVI')
            ndbi = values.get('NDBI')
            ndwi = values.get('NDWI')
            
            # Validate
            if lst is None or ndvi is None or ndbi is None or ndwi is None:
                failed += 1
                continue
                
            if lst < 20 or lst > 60:
                failed += 1
                continue
            
            update_asset(asset['asset_id'], ndvi, ndbi, ndwi, lst)
            updated += 1
            
            if updated % 10 == 0:
                print(f"Updated {updated}/{len(assets)}")
                
        except Exception as e:
            failed += 1
            if failed <= 5:
                print(f"Error {asset['asset_id']}: {e}")
    
    print(f"[{datetime.now()}] Complete! Updated {updated}, Failed {failed}")

if __name__ == "__main__":
    main()