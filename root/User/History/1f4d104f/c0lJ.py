#!/usr/bin/env python
"""
Daily refresh script for Urban Heat Monitoring
Robust version - handles null values gracefully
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

# Regions
lagos = ee.Geometry.Rectangle([3.1, 6.3, 3.7, 6.7])
abuja = ee.Geometry.Rectangle([7.2, 8.8, 7.7, 9.3])
roi = lagos.union(abuja)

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
    print(f"Found {len(assets)} assets")
    
    # Use 2024 data (we know it has good coverage)
    start = datetime(2024, 1, 1)
    end = datetime(2024, 12, 31)
    
    print(f"Querying 2024 data (known good coverage)")
    
    collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
        .filterBounds(roi) \
        .filterDate(start.strftime('%Y-%m-%d'), end.strftime('%Y-%m-%d')) \
        .filter(ee.Filter.lt('CLOUD_COVER', 30)) \
        .map(maskL8sr) \
        .map(addIndices)
    
    count = collection.size().getInfo()
    print(f"Found {count} clear images in 2024")
    
    if count == 0:
        print("No imagery found")
        return
    
    # Use median to reduce noise
    median = collection.select(['LST_Celsius', 'NDVI', 'NDBI', 'NDWI']).median()
    
    updated = 0
    failed = 0
    
    for i, asset in enumerate(assets):
        try:
            point = ee.Geometry.Point([asset['longitude'], asset['latitude']])
            
            # Create a feature collection for sampling
            fc = ee.FeatureCollection([ee.Feature(point)])
            
            # Sample all bands at once
            sampled = median.sampleRegions(
                collection=fc,
                scale=30,
                geometries=True
            ).first()
            
            # Check if we got a valid feature
            if sampled is None:
                print(f"  No data for {asset['asset_id']}")
                failed += 1
                continue
            
            # Get all values at once
            values = sampled.toDictionary(median.bandNames()).getInfo()
            
            lst = values.get('LST_Celsius')
            ndvi = values.get('NDVI')
            ndbi = values.get('NDBI')
            ndwi = values.get('NDWI')
            
            # Validate values
            if lst is None or ndvi is None or ndbi is None or ndwi is None:
                print(f"  Missing values for {asset['asset_id']}")
                failed += 1
                continue
                
            if lst < 20 or lst > 60:
                print(f"  Invalid LST {lst} for {asset['asset_id']}")
                failed += 1
                continue
            
            update_asset(asset['asset_id'], ndvi, ndbi, ndwi, lst)
            updated += 1
            
            if updated % 10 == 0:
                print(f"Updated {updated}/{len(assets)}")
                
        except Exception as e:
            print(f"Error updating {asset['asset_id']}: {e}")
            failed += 1
        
        # Small delay
        time.sleep(0.1)
    
    print(f"[{datetime.now()}] Complete! Updated {updated}, Failed {failed}")

if __name__ == "__main__":
    main()

