import ee

#Initialize GEE
ee.Initialize(project='thermal-monitoring-gee')

#Define Lagos boundary using coordinates
lagos = ee.Geometry.Rectangle([3.1,6.3,3.7,6.7])

#Load Landsat 9 image collection
landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
    .filterBounds(lagos) \
    .filterDate('2023-01-01', '2023-12-31') \
    .filter(ee.Filter.lt('CLOUD_COVER', 20)) \
    

count = landsat.size().getInfo()
print(f" Found {count} Landsat 9 images for Lagos in 2023 with less than 20% cloud cover")


# Get the most recent single image
image = landsat.sort('DATE_ACQUIRED', False).first()

#Get the first image from the collection
info = image.getInfo()
print(f"📅 Most recent image date: {info['properties']['DATE_ACQUIRED']}")
print(f"☁️  Cloud cover: {info['properties']['CLOUD_COVER']}%")
print(f"🛰️  Satellite: {info['properties']['SPACECRAFT_ID']}")