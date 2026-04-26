import ee

ee.Initialize(project='thermal-monitoring-gee')

print("🔄 Starting test...")

# Test with Lagos only first
lagos = ee.Geometry.Rectangle([3.1, 6.3, 3.7, 6.7])

# Step 1 — Landsat only
print("🔄 Fetching Landsat data...")

landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
    .filterBounds(lagos) \
    .filterDate('2023-03-01', '2023-05-31') \
    .filter(ee.Filter.lt('CLOUD_COVER', 20))

count = landsat.size().getInfo()
print(f"✅ Landsat images found: {count}")

# Step 2 — MODIS only
print("🔄 Fetching MODIS data...")

modis = ee.ImageCollection('MODIS/061/MOD11A1') \
    .filterBounds(lagos) \
    .filterDate('2023-03-01', '2023-05-31') \
    .select('LST_Day_1km')

count2 = modis.size().getInfo()
print(f"✅ MODIS images found: {count2}")

print("\n✅ Test complete — both datasets responding")