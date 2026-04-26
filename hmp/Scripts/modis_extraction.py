import ee

ee.Initialize(project='thermal-monitoring-gee')

#Lagos boundary using coordinates
lagos = ee.Geometry.Rectangle([3.1, 6.3, 3.7, 6.7])

# Load MODIS image collection
modis = ee.ImageCollection('MODIS/061/MOD11A1') \
    .filterBounds(lagos) \
    .filterDate('2023-01-01', '2023-12-31') \
    .select('LST_Day_1km') 

#Count image found
count = modis.size().getInfo()
print(f"✅ Found {count} MODIS LST images for Lagos in 2023")

# Get the most recent single image
image = modis.size().getInfo()
print(f"✅ Found {count} MODIS LST images for Lagos in 2023")

#Get the first image from the collection
image = modis.first()
info = image.getInfo()
print(f"📅 Most recent image date: {info['properties']['system:time_start']}")
print(f"🛰️  Satellite: {info['properties']['system:index']}"    )