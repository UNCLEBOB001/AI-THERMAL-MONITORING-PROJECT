import ee

ee.Initialize(project='thermal-monitoring-gee')

#  Lagos boundary
lagos = ee.Geometry.Rectangle([3.1, 6.3, 3.7, 6.7])

# ─ LANDSAT 9 LST ─

# Load Landsat 9 collection
landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
    .filterBounds(lagos) \
    .filterDate('2023-01-01', '2023-12-31') \
    .filter(ee.Filter.lt('CLOUD_COVER', 20))

# Function to convert raw thermal band to Celsius
def convert_to_celsius(image):
    lst = image.select('ST_B10') \
        .multiply(0.00341802) \
        .add(149.0) \
        .subtract(273.15) \
        .rename('LST_Celsius')
    return image.addBands(lst)

# Apply conversion to entire collection
landsat_lst = landsat.map(convert_to_celsius)

# Get seasonal mean LST (entire 2023)
mean_lst = landsat_lst.select('LST_Celsius').mean()

# Getting the temp statistics for Lagos
stats = mean_lst.reduceRegion(
    reducer=ee.Reducer.mean() \
        .combine(ee.Reducer.min(), '', True) \
        .combine(ee.Reducer.max(), '', True),
    geometry=lagos,
    scale=30,
    maxPixels=1e9
)

result = stats.getInfo()
print("🌡️  LANDSAT 9 — Lagos Mean LST (2023)")
print(f"   Average : {result['LST_Celsius_mean']:.2f}°C")
print(f"   Minimum : {result['LST_Celsius_min']:.2f}°C")
print(f"   Maximum : {result['LST_Celsius_max']:.2f}°C")

# ── MODIS LST ──────────────────────────────────────────────────────────────

# Load MODIS LST collection
modis = ee.ImageCollection('MODIS/061/MOD11A1') \
    .filterBounds(lagos) \
    .filterDate('2023-01-01', '2023-12-31') \
    .select('LST_Day_1km')

# MODIS LST conversion 
def modis_to_celsius(image):
    lst = image.select('LST_Day_1km') \
        .multiply(0.02) \
        .subtract(273.15) \
        .rename('LST_Celsius')
    return image.addBands(lst)

modis_lst = modis.map(modis_to_celsius)
modis_mean = modis_lst.select('LST_Celsius').mean()

# Extract MODIS statistics
modis_stats = modis_mean.reduceRegion(
    reducer=ee.Reducer.mean() \
        .combine(ee.Reducer.min(), '', True) \
        .combine(ee.Reducer.max(), '', True),
    geometry=lagos,
    scale=1000,
    maxPixels=1e9
)

modis_result = modis_stats.getInfo()
print("\n🌡️  MODIS — Lagos Mean LST (2023)")
print(f"   Average : {modis_result['LST_Celsius_mean']:.2f}°C")
print(f"   Minimum : {modis_result['LST_Celsius_min']:.2f}°C")
print(f"   Maximum : {modis_result['LST_Celsius_max']:.2f}°C")

print("\n✅ LST extraction complete for Lagos")