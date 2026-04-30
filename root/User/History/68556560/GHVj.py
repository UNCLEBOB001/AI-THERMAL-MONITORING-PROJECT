import ee
import os
import json
import csv
from datetime import datetime

# Initialize with your project
ee.Initialize(project='heat-train-dataset')

# Create output folders
os.makedirs('outputs/maps', exist_ok=True)
os.makedirs('outputs/reports', exist_ok=True)

# ============================================================================
# CONFIGURATION - ADJUST THESE AS NEEDED
# ============================================================================

# Date range: Last 6 months by default (change as needed)
USE_RECENT_DATA = True  # If True, uses last 6 months. If False, uses 2023-2024
RECENT_MONTHS = 6       # Number of months to look back
FALLBACK_YEAR = 2024    # If recent has no images, use this year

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
# CLOUD MASKING FUNCTION (CRITICAL - removes bad pixels)
# ============================================================================

def maskL8sr(image):
    """Mask clouds and shadows at the pixel level"""
    qa = image.select('QA_PIXEL')
    
    # Bit 3 = Cloud Shadow, Bit 4 = Cloud
    cloudShadowBitMask = 1 << 3
    cloudBitMask = 1 << 4
    
    # Pixel is good if both bits are 0
    mask = qa.bitwiseAnd(cloudShadowBitMask).eq(0).And(qa.bitwiseAnd(cloudBitMask).eq(0))
    
    return image.updateMask(mask)

# ============================================================================
# TEMPERATURE CONVERSION (USGS official formula)
# ============================================================================

def landsatToCelsius(image):
    """Convert Landsat ST_B10 to Celsius using official USGS formula"""
    # ST_B10 to Kelvin: (Band * 0.00341802) + 149.0
    lstKelvin = image.select('ST_B10').multiply(0.00341802).add(149.0)
    
    # Kelvin to Celsius
    lstCelsius = lstKelvin.subtract(273.15).rename('LST_Celsius')
    
    return image.addBands(lstCelsius)

# ============================================================================
# SPECTRAL INDICES
# ============================================================================

def addNDVI(image):
    """Normalized Difference Vegetation Index"""
    ndvi = image.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI')
    return image.addBands(ndvi)

def addNDBI(image):
    """Normalized Difference Built-up Index"""
    ndbi = image.normalizedDifference(['SR_B6', 'SR_B5']).rename('NDBI')
    return image.addBands(ndbi)

def addNDWI(image):
    """Normalized Difference Water Index"""
    ndwi = image.normalizedDifference(['SR_B3', 'SR_B5']).rename('NDWI')
    return image.addBands(ndwi)

# ============================================================================
# MAIN PIPELINE
# ============================================================================

def get_date_range():
    """Get dynamic date range based on configuration"""
    if USE_RECENT_DATA:
        endDate = ee.Date(datetime.now().isoformat())
        startDate = endDate.advance(-RECENT_MONTHS, 'month')
        return startDate, endDate
    else:
        startDate = ee.Date('2023-01-01')
        endDate = ee.Date('2024-12-31')
        return startDate, endDate

def create_asset_points():
    """Convert asset list to GEE FeatureCollection"""
    points = []
    for a in assets:
        point = ee.Feature(ee.Geometry.Point([a['lon'], a['lat']]), {
            'asset_id': a['asset_id'],
            'type': a['type'],
            'city': a['city']
        })
        points.append(point)
    return ee.FeatureCollection(points)

def process_city(city_name, city_assets):
    """Process assets for a specific city"""
    print(f"\n Processing {city_name}...")
    
    # Create GEE points for this city
    points = []
    for a in city_assets:
        point = ee.Feature(ee.Geometry.Point([a['lon'], a['lat']]), {
            'asset_id': a['asset_id'],
            'type': a['type'],
            'city': a['city']
        })
        points.append(point)
    
    asset_points = ee.FeatureCollection(points)
    
    # Get date range
    startDate, endDate = get_date_range()
    
    print(f"   Date range: {startDate.format('YYYY-MM-dd').getInfo()} to {endDate.format('YYYY-MM-dd').getInfo()}")
    
    # Load Landsat with all corrections
    landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
        .filterBounds(asset_points) \
        .filterDate(startDate, endDate) \
        .filter(ee.Filter.lt('CLOUD_COVER', 50)) \
        .map(maskL8sr) \
        .map(landsatToCelsius) \
        .map(addNDVI) \
        .map(addNDBI) \
        .map(addNDWI)
    
    count = landsat.size().getInfo()
    print(f"   Found {count} usable images")
    
    if count == 0:
        print(f"   No images found. Trying fallback (2024)...")
        
        # Fallback to 2024
        fallbackLandsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
            .filterBounds(asset_points) \
            .filterDate(f'{FALLBACK_YEAR}-01-01', f'{FALLBACK_YEAR}-12-31') \
            .filter(ee.Filter.lt('CLOUD_COVER', 50)) \
            .map(maskL8sr) \
            .map(landsatToCelsius) \
            .map(addNDVI) \
            .map(addNDBI) \
            .map(addNDWI)
        
        count = fallbackLandsat.size().getInfo()
        if count == 0:
            print(f"   No images found for {city_name}. Skipping.")
            return None
        
        landsat = fallbackLandsat
    
    # Use median to reduce noise
    medianImage = landsat.select(['LST_Celsius', 'NDVI', 'NDBI', 'NDWI']).median()
    
    # Extract at asset points
    extracted = medianImage.sampleRegions(
        collection=asset_points,
        scale=30,
        geometries=True
    )
    
    return extracted

def main():
    print("=" * 60)
    print("LANDSAT DATA EXTRACTION PIPELINE - RELIABLE TEMPERATURES")
    print("=" * 60)
    
    # Group assets by city
    lagos_assets = [a for a in assets if a['city'] == 'Lagos']
    abuja_assets = [a for a in assets if a['city'] == 'Abuja']
    
    all_extracted = []
    
    if lagos_assets:
        result = process_city('Lagos', lagos_assets)
        if result:
            all_extracted.append(result)
    
    if abuja_assets:
        result = process_city('Abuja', abuja_assets)
        if result:
            all_extracted.append(result)
    
    if not all_extracted:
        print("\n No data extracted. Check your connection and try again.")
        return
    
    # Combine all results
    combined = all_extracted[0]
    for extra in all_extracted[1:]:
        combined = combined.merge(extra)
    
    # Export combined CSV
    date_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    export_task = ee.batch.Export.table.toDrive(
        collection=combined,
        description=f'Asset_Temperatures_{date_str}',
        fileFormat='CSV',
        folder='GEE_Exports'
    )
    export_task.start()
    
    print(f"\n Export started: Asset_Temperatures_{date_str}")
    print(" Check the export status at: https://code.earthengine.google.com/tasks")
    print(" Download CSV from: https://drive.google.com (GEE_Exports folder)")
    
    # Preview results (fixed syntax)
    print("\n Preview of extracted data:")
    try:
        preview_data = combined.limit(6).getInfo()
        if preview_data and 'features' in preview_data:
            for f in preview_data['features']:
                props = f['properties']
                asset_id = props.get('asset_id', 'Unknown')
                lst = props.get('LST_Celsius', 'N/A')
                ndvi = props.get('NDVI', 'N/A')
                ndbi = props.get('NDBI', 'N/A')
                print(f"   {asset_id}: LST={lst}°C, NDVI={ndvi}, NDBI={ndbi}")
    except Exception as e:
        print(f"   Could not preview: {e}")
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    main()