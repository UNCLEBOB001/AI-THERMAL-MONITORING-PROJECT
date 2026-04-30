#!/usr/bin/env python
"""
Daily refresh script for Urban Heat Monitoring
Handles null values and missing data gracefully
"""

import ee
import requests
import os
import sys
import time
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

# Cloud mask for RT collection
def maskClouds(image):
    qa = image.select('QA_PIXEL')
    cloudBitMask = 1 << 4
    cloudShadowBitMask = 1 << 3
    mask = qa.bitwiseAnd(cloudBitMask).eq(0).And(qa.bitwiseAnd(cloudShadowBitMask).eq(0))
    return image.updateMask(mask)

# Calculate indices for RT collection
def addIndices(image):
    # LST from B10 thermal band
    lstKelvin = image.select('B10').multiply(0.00341802).add(149.0)
    lstCelsius = lstKelvin.subtract(273.15).rename('LST_Celsius')
    
    # NDVI
    ndvi = image.normalizedDifference(['B5', 'B4']).rename('NDVI')
    
    # NDBI
    ndbi = image.normalizedDifference(['B6', 'B5']).rename('NDBI')
    
    # NDWI
    ndwi = image.normalizedDifference(['B3', 'B5']).rename('NDWI')
    
    return image.addBands(lstCelsius).addBands(ndvi).addBands(ndbi).addBands(ndwi)

def get_assets():
    """Fetch all assets from Supabase"""
    url = f"{SUPABASE_URL}/rest/v1/assets?select=asset_id,longitude,latitude"
    headers = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()

def update_asset(asset_id, ndvi, ndbi, ndwi, lst):
    """Update asset in Supabase"""
    url = f"{SUPABASE_URL}/rest/v1/assets?asset_id=eq.{asset_id}"
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "ndvi": float(ndvi) if ndvi is not None else 0.15,
        "ndbi": float(ndbi) if ndbi is not None else 0.40,
        "ndwi": float(ndwi) if ndwi is not None else -0.10,
        "lst_celsius": float(lst) if lst is not None else 35.0,
        "last_refreshed": datetime.now().isoformat()
    }
    requests.patch(url, headers=headers, json=data)
    return True

def get_value_at_point(image, point, band_name, default=None):
    """Safely extract a value from an image at a point"""
    try:
        value = image.select(band_name).sampleRegions(
            collection=ee.FeatureCollection([ee.Feature(point)]),
            scale=30
        ).first().get(band_name).getInfo()
        
        if value is None or str(value) == 'null':
            return default
        return value
    except Exception as e:
        print(f"  Error getting {band_name}: {e}")
        return default

def main():
    print(f"[{datetime.now()}] Starting daily refresh")
    
    # Get assets
    assets = get_assets()
    print(f"Found {len(assets)} assets")
    
    if not assets:
        print("No assets found")
        return
    
    # Get recent Landsat RT (last 14 days for better coverage)
    end = datetime.now()
    start = end - timedelta(days=14)
    
    print(f"Querying from {start.date()} to {end.date()}")
    
    # Load and process collection
    collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_RT') \
        .filterBounds(roi) \
        .filterDate(start.strftime('%Y-%m-%d'), end.strftime('%Y-%m-%d')) \
        .filter(ee.Filter.lt('CLOUD_COVER', 40)) \
        .map(maskClouds) \
        .map(addIndices)
    
    count = collection.size().getInfo()
    print(f"Found {count} recent images")
    
    if count == 0:
        print("No new imagery. Using existing data.")
        return
    
    # Use median to reduce clouds
    medianImage = collection.select(['LST_Celsius', 'NDVI', 'NDBI', 'NDWI']).median()
    
    # Process each asset
    updated = 0
    skipped = 0
    
    for i, asset in enumerate(assets):
        try:
            point = ee.Geometry.Point([asset['longitude'], asset['latitude']])
            
            # Extract values
            lst = get_value_at_point(medianImage, point, 'LST_Celsius', 35.0)
            ndvi = get_value_at_point(medianImage, point, 'NDVI', 0.15)
            ndbi = get_value_at_point(medianImage, point, 'NDBI', 0.40)
            ndwi = get_value_at_point(medianImage, point, 'NDWI', -0.10)
            
            # Update if we got reasonable values
            if lst and lst > 20 and lst < 60:  # Sanity check
                update_asset(asset['asset_id'], ndvi, ndbi, ndwi, lst)
                updated += 1
                if updated % 20 == 0:
                    print(f"Updated {updated}/{len(assets)}")
            else:
                print(f"  Skipping {asset['asset_id']}: invalid LST={lst}")
                skipped += 1
                
        except Exception as e:
            print(f"Error updating {asset['asset_id']}: {e}")
            skipped += 1
        
        # Small delay to avoid rate limiting
        if (i + 1) % 50 == 0:
            time.sleep(1)
    
    print(f"[{datetime.now()}] Complete! Updated {updated} assets, Skipped {skipped}")

if __name__ == "__main__":
    main()