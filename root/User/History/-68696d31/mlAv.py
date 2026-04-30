import ee
import os
from datetime import datetime

# Initialize Earth Engine
ee.Initialize(project='heat-train-dataset')

# ============================================================================
# CONFIGURATION
# ============================================================================

USE_RECENT_DATA = True
RECENT_MONTHS = 6

assets = [
    {'asset_id': 'APAPA-TR-01', 'type': 'transformer', 'city': 'Lagos', 'lon': 3.3547, 'lat': 6.4471},
    {'asset_id': 'IKEJA-TR-01', 'type': 'transformer', 'city': 'Lagos', 'lon': 3.3490, 'lat': 6.6050},
    {'asset_id': 'KUKWABA-TR-01', 'type': 'transformer', 'city': 'Abuja', 'lon': 7.4680, 'lat': 9.0240},
    {'asset_id': 'THIRD-MAINLAND-01', 'type': 'road', 'city': 'Lagos', 'lon': 3.4440, 'lat': 6.4980},
    {'asset_id': 'MAKOKO-RF-01', 'type': 'iron_roof', 'city': 'Lagos', 'lon': 3.3890, 'lat': 6.5020},
    {'asset_id': 'ABUJA-RAIL-01', 'type': 'rail', 'city': 'Abuja', 'lon': 7.4780, 'lat': 9.0460},
]

# ============================================================================
# FUNCTIONS
# ============================================================================

def maskL8sr(image):
    qa = image.select('QA_PIXEL')
    cloudShadowBitMask = 1 << 3
    cloudBitMask = 1 << 4
    mask = qa.bitwiseAnd(cloudShadowBitMask).eq(0).And(qa.bitwiseAnd(cloudBitMask).eq(0))
    return image.updateMask(mask)

def landsatToCelsius(image):
    lstKelvin = image.select('ST_B10').multiply(0.00341802).add(149.0)
    lstCelsius = lstKelvin.subtract(273.15).rename('LST_Celsius')
    return image.addBands(lstCelsius)

def addNDVI(image):
    ndvi = image.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI')
    return image.addBands(ndvi)

def addNDBI(image):
    ndbi = image.normalizedDifference(['SR_B6', 'SR_B5']).rename('NDBI')
    return image.addBands(ndbi)

def addNDWI(image):
    ndwi = image.normalizedDifference(['SR_B3', 'SR_B5']).rename('NDWI')
    return image.addBands(ndwi)

def create_asset_points():
    points = []
    for a in assets:
        point = ee.Feature(ee.Geometry.Point([a['lon'], a['lat']]), {
            'asset_id': a['asset_id'],
            'type': a['type'],
            'city': a['city']
        })
        points.append(point)
    return ee.FeatureCollection(points)

# ============================================================================
# MAIN
# ============================================================================

print("=" * 60)
print("LANDSAT DATA EXTRACTION PIPELINE")
print("=" * 60)

asset_points = create_asset_points()

# Date range
if USE_RECENT_DATA:
    endDate = ee.Date(datetime.now().isoformat())
    startDate = endDate.advance(-RECENT_MONTHS, 'month')
else:
    startDate = ee.Date('2023-01-01')
    endDate = ee.Date('2024-12-31')

print(f"Date range: {startDate.format('YYYY-MM-dd').getInfo()} to {endDate.format('YYYY-MM-dd').getInfo()}")

# Load and process
collection = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
    .filterBounds(asset_points) \
    .filterDate(startDate, endDate) \
    .filter(ee.Filter.lt('CLOUD_COVER', 50)) \
    .map(maskL8sr) \
    .map(landsatToCelsius) \
    .map(addNDVI) \
    .map(addNDBI) \
    .map(addNDWI)

count = collection.size().getInfo()
print(f"Usable images: {count}")

if count == 0:
    print("No images found. Exiting.")
    exit()

# Median composite
medianImage = collection.select(['LST_Celsius', 'NDVI', 'NDBI', 'NDWI']).median()

# Extract at asset points
extracted = medianImage.sampleRegions(
    collection=asset_points,
    scale=30,
    geometries=True
)

# Export
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
description = f'Asset_Temps_{timestamp}'

task = ee.batch.Export.table.toDrive(
    collection=extracted,
    description=description,
    fileFormat='CSV',
    folder='GEE_Exports'
)

task.start()
print(f"\n Export started: {description}")
print(" Task is running in the cloud.")
print("\n To download the CSV file:")
print(" 1. Go to https://drive.google.com")
print(" 2. Open the 'GEE_Exports' folder")
print(f" 3. Download '{description}.csv'")
print("\n" + "=" * 60)