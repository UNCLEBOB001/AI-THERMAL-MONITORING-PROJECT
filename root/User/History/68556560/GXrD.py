import ee
import eedl
import os
import time
from datetime import datetime

# Initialize Earth Engine
ee.Initialize(project='heat-train-dataset')

# ============================================================================
# CONFIGURATION
# ============================================================================

# Where to save downloaded files
DOWNLOAD_FOLDER = r"/home/hunterx/GEE_Data"

# Date range: Last 6 months
USE_RECENT_DATA = True
RECENT_MONTHS = 6

# Asset coordinates
assets = [
    {'asset_id': 'APAPA-TR-01', 'type': 'transformer', 'city': 'Lagos', 'lon': 3.3547, 'lat': 6.4471},
    {'asset_id': 'IKEJA-TR-01', 'type': 'transformer', 'city': 'Lagos', 'lon': 3.3490, 'lat': 6.6050},
    {'asset_id': 'KUKWABA-TR-01', 'type': 'transformer', 'city': 'Abuja', 'lon': 7.4680, 'lat': 9.0240},
    {'asset_id': 'THIRD-MAINLAND-01', 'type': 'road', 'city': 'Lagos', 'lon': 3.4440, 'lat': 6.4980},
    {'asset_id': 'MAKOKO-RF-01', 'type': 'iron_roof', 'city': 'Lagos', 'lon': 3.3890, 'lat': 6.5020},
    {'asset_id': 'ABUJA-RAIL-01', 'type': 'rail', 'city': 'Abuja', 'lon': 7.4780, 'lat': 9.0460},
]

# ============================================================================
# CLOUD MASKING AND CONVERSION FUNCTIONS
# ============================================================================

def maskL8sr(image):
    """Mask clouds and shadows at the pixel level"""
    qa = image.select('QA_PIXEL')
    cloudShadowBitMask = 1 << 3
    cloudBitMask = 1 << 4
    mask = qa.bitwiseAnd(cloudShadowBitMask).eq(0).And(qa.bitwiseAnd(cloudBitMask).eq(0))
    return image.updateMask(mask)

def landsatToCelsius(image):
    """Convert Landsat ST_B10 to Celsius"""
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

# ============================================================================
# MAIN PIPELINE
# ============================================================================

def create_asset_points():
    """Convert assets to GEE FeatureCollection"""
    points = []
    for a in assets:
        point = ee.Feature(ee.Geometry.Point([a['lon'], a['lat']]), {
            'asset_id': a['asset_id'],
            'type': a['type'],
            'city': a['city']
        })
        points.append(point)
    return ee.FeatureCollection(points)

def get_date_range():
    """Get dynamic date range"""
    if USE_RECENT_DATA:
        endDate = ee.Date(datetime.now().isoformat())
        startDate = endDate.advance(-RECENT_MONTHS, 'month')
        return startDate, endDate
    else:
        return ee.Date('2023-01-01'), ee.Date('2024-12-31')

def run_pipeline():
    """Main pipeline - extracts data and auto-downloads"""
    
    print("=" * 60)
    print("AUTOMATED LANDSAT DATA EXTRACTION PIPELINE")
    print("=" * 60)
    
    # Create asset points
    asset_points = create_asset_points()
    
    # Get date range
    startDate, endDate = get_date_range()
    print(f"Date range: {startDate.format('YYYY-MM-dd').getInfo()} to {endDate.format('YYYY-MM-dd').getInfo()}")
    
    # Load and process Landsat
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
    print(f"Usable images found: {count}")
    
    if count == 0:
        print("No images found. Trying fallback to 2024...")
        collection = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
            .filterBounds(asset_points) \
            .filterDate('2024-01-01', '2024-12-31') \
            .filter(ee.Filter.lt('CLOUD_COVER', 50)) \
            .map(maskL8sr) \
            .map(landsatToCelsius) \
            .map(addNDVI) \
            .map(addNDBI) \
            .map(addNDWI)
        
        count = collection.size().getInfo()
        if count == 0:
            print("No images found. Exiting.")
            return
    
    # Create median composite
    medianImage = collection.select(['LST_Celsius', 'NDVI', 'NDBI', 'NDWI']).median()
    
    # Extract at asset points
    extracted = medianImage.sampleRegions(
        collection=asset_points,
        scale=30,
        geometries=True
    )
    
    # Create timestamp for filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    description = f'Asset_Temps_{timestamp}'
    
    # Create export task
    task = ee.batch.Export.table.toDrive(
        collection=extracted,
        description=description,
        fileFormat='CSV',
        folder='GEE_Exports'
    )
    
    # Start the task (AUTO-ACCEPT - no manual click needed)
    task.start()
    print(f"\nExport task started: {description}")
    print("Task is running in the cloud. Waiting for completion...")
    
    # Wait for task to complete and download
    # Create download folder if it doesn't exist
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
    
    # Download using eedl (AUTO-DOWNLOAD)
    try:
        output_file = eedl.download(task, DOWNLOAD_FOLDER)
        print(f"\n File downloaded successfully to: {output_file}")
    except Exception as e:
        print(f"\n Download failed: {e}")
        print("You can manually download from Google Drive later.")
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    run_pipeline()