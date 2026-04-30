import ee
import os

# Initialize with your project
ee.Initialize(project='heat-train-dataset')

# Create output folders
os.makedirs('outputs/maps', exist_ok=True)
os.makedirs('outputs/reports', exist_ok=True)

# Define asset coordinates
assets = [
    {'asset_id': 'APAPA-TR-01', 'type': 'transformer', 'city': 'Lagos', 'lon': 3.3547, 'lat': 6.4471},
    {'asset_id': 'IKEJA-TR-01', 'type': 'transformer', 'city': 'Lagos', 'lon': 3.3490, 'lat': 6.6050},
    {'asset_id': 'KUKWABA-TR-01', 'type': 'transformer', 'city': 'Abuja', 'lon': 7.4680, 'lat': 9.0240},
    {'asset_id': 'THIRD-MAINLAND-01', 'type': 'road', 'city': 'Lagos', 'lon': 3.4440, 'lat': 6.4980},
    {'asset_id': 'MAKOKO-RF-01', 'type': 'iron_roof', 'city': 'Lagos', 'lon': 3.3890, 'lat': 6.5020},
    {'asset_id': 'ABUJA-RAIL-01', 'type': 'rail', 'city': 'Abuja', 'lon': 7.4780, 'lat': 9.0460},
]

# Functions
def landsat_to_celsius(image):
    lst = image.select('ST_B10') \
        .multiply(0.00341802) \
        .add(149.0) \
        .subtract(273.15) \
        .rename('LST_Celsius')
    return image.addBands(lst)

def add_ndvi(image):
    ndvi = image.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI')
    return image.addBands(ndvi)

def add_ndbi(image):
    ndbi = image.normalizedDifference(['SR_B6', 'SR_B5']).rename('NDBI')
    return image.addBands(ndbi)

def add_ndwi(image):
    ndwi = image.normalizedDifference(['SR_B3', 'SR_B5']).rename('NDWI')
    return image.addBands(ndwi)

# Process each city
for city in ['Lagos', 'Abuja']:
    print(f"\n Processing {city}...")
    
    # Filter assets for this city
    city_assets = [a for a in assets if a['city'] == city]
    
    # Create GEE points as a list
    point_list = []
    for a in city_assets:
        point = ee.Feature(ee.Geometry.Point([a['lon'], a['lat']]), {
            'asset_id': a['asset_id'],
            'type': a['type'],
            'city': a['city']
        })
        point_list.append(point)
    
    # Convert list to FeatureCollection
    asset_points = ee.FeatureCollection(point_list)
    
    # Load Landsat
    landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
        .filterBounds(asset_points) \
        .filterDate('2023-03-01', '2023-05-31') \
        .filter(ee.Filter.lt('CLOUD_COVER', 20)) \
        .map(landsat_to_celsius) \
        .map(add_ndvi) \
        .map(add_ndbi) \
        .map(add_ndwi)
    
    count = landsat.size().getInfo()
    print(f"   Found {count} images")
    
    if count == 0:
        print(f"   No images, trying wider date range...")
        landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
            .filterBounds(asset_points) \
            .filterDate('2023-01-01', '2023-12-31') \
            .filter(ee.Filter.lt('CLOUD_COVER', 30)) \
            .map(landsat_to_celsius) \
            .map(add_ndvi) \
            .map(add_ndbi) \
            .map(add_ndwi)
        count = landsat.size().getInfo()
        print(f"   Found {count} images")
    
    if count > 0:
        mean_image = landsat.select(['LST_Celsius', 'NDVI', 'NDBI', 'NDWI']).mean()
        
        # Extract values - FIXED SYNTAX
        extracted = mean_image.sampleRegions(
            collection=asset_points,
            scale=30,
            geometries=True
        )
        
        # Export to CSV
        task = ee.batch.Export.table.toDrive(
            collection=extracted,
            description=f'{city}_Asset_Data_Fixed',
            fileFormat='CSV',
            folder='GEE_Exports'
        )
        task.start()
        print(f"   Export started: {city}_Asset_Data_Fixed")
        print(f"   Check Tasks tab in GEE Code Editor: https://code.earthengine.google.com/tasks")
    else:
        print(f"   No images found for {city}")

print("\n✅ Script complete. Check GEE Tasks tab to run the exports.")