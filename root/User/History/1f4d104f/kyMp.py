#!/usr/bin/env python
"""
Daily refresh script for Urban Heat Monitoring
Uses Landsat Tier 1 data with proper cloud masking
"""

import ee
import requests
import os
import sys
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

# Cloud masking for Tier 1 data
def maskL8sr(image):
    qa = image.select('QA_PIXEL')
    cloudShadowBitMask = 1 << 3
    cloudBitMask = 1 << 4
    mask = qa.bitwiseAnd(cloudShadowBitMask).eq(0).And(qa.bitwiseAnd(cloudBitMask).eq(0))
    return image.updateMask(mask)

def addIndices(image):
    # LST from ST_B10 (already in Kelvin with scale)
    lstKelvin = image.select('ST_B10').multiply(0.00341802).add(149.0)
    lstCelsius = lstKelvin.subtract(273.15).rename('LST_Celsius')
    
    # NDVI
    ndvi = image.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI')
    
    # NDBI
    ndbi = image.normalizedDifference(['SR_B6', 'SR_B5']).rename('NDBI')
    
    # NDWI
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

def main():
    print(f"[{datetime.now()}] Starting refresh")
    
    assets = get_assets()
    print(f"Found {len(assets)} assets")
    
    # Use last 30 days of Tier 1 data
    end = datetime.now()
    start = end - timedelta(days=30)
    
    print(f"Querying Tier 1 data from {start.date()} to {end.date()}")
    
    collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
        .filterBounds(roi) \
        .filterDate(start.strftime('%Y-%m-%d'), end.strftime('%Y-%m-%d')) \
        .filter(ee.Filter.lt('CLOUD_COVER', 30)) \
        .map(maskL8sr) \
        .map(addIndices)
    
    count = collection.size().getInfo()
    print(f"Found {count} clear images")
    
    if count == 0:
        print("No clear imagery. Using existing data.")
        return
    
    # Use median to reduce noise
    median = collection.select(['LST_Celsius', 'NDVI', 'NDBI', 'NDWI']).median()
    
    updated = 0
    for asset in assets:
        try:
            point = ee.Geometry.Point([asset['longitude'], asset['latitude']])
            
            # Extract values
            lst = median.select('LST_Celsius').sampleRegions(
                collection=ee.FeatureCollection([ee.Feature(point)]),
                scale=30
            ).first().get('LST_Celsius').getInfo()
            
            ndvi = median.select('NDVI').sampleRegions(
                collection=ee.FeatureCollection([ee.Feature(point)]),
                scale=30
            ).first().get('NDVI').getInfo()
            
            ndbi = median.select('NDBI').sampleRegions(
                collection=ee.FeatureCollection([ee.Feature(point)]),
                scale=30
            ).first().get('NDBI').getInfo()
            
            ndwi = median.select('NDWI').sampleRegions(
                collection=ee.FeatureCollection([ee.Feature(point)]),
                scale=30
            ).first().get('NDWI').getInfo()
            
            if lst and 20 < lst < 60:  # Valid temperature range
                update_asset(asset['asset_id'], ndvi, ndbi, ndwi, lst)
                updated += 1
                if updated % 20 == 0:
                    print(f"Updated {updated}/{len(assets)}")
                    
        except Exception as e:
            print(f"Error updating {asset['asset_id']}: {e}")
    
    print(f"[{datetime.now()}] Complete! Updated {updated} assets")

if __name__ == "__main__":
    main()