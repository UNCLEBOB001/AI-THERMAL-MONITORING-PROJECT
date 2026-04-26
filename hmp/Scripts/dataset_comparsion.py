import ee

ee.Initialize(project='thermal-monitoring-gee')

# Define cities
cities = {
    'Lagos':         ee.Geometry.Rectangle([3.1, 6.3, 3.7, 6.7]),
    'Abuja':         ee.Geometry.Rectangle([7.2, 8.8, 7.7, 9.3]),
    'Kano':          ee.Geometry.Rectangle([8.4, 11.9, 8.7, 12.2]),
    'Port Harcourt': ee.Geometry.Rectangle([6.9, 4.7, 7.1, 4.9]),
}

# Conversion functions
def landsat_to_celsius(image):
    lst = image.select('ST_B10') \
        .multiply(0.00341802) \
        .add(149.0) \
        .subtract(273.15) \
        .rename('LST_Celsius')
    return image.addBands(lst)

def modis_to_celsius(image):
    lst = image.select('LST_Day_1km') \
        .multiply(0.02) \
        .subtract(273.15) \
        .rename('LST_Celsius')
    return image.addBands(lst)

print("LANDSAT 9 vs MODIS — LST Comparison (2023)")
print("=" * 70)

# Process ONE city at a time
for city_name, geometry in cities.items():
    print(f"\n Processing {city_name}... please wait")

    # ── Landsat ──
    print(f"   🔄 Fetching Landsat for {city_name}...")
    landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
        .filterBounds(geometry) \
        .filterDate('2023-03-01', '2023-05-31') \
        .filter(ee.Filter.lt('CLOUD_COVER', 20)) \
        .map(landsat_to_celsius)

    landsat_count = landsat.size().getInfo()
    print(f"    Landsat images: {landsat_count}")

    landsat_stats = landsat.select('LST_Celsius').mean().reduceRegion(
        reducer=ee.Reducer.mean().combine(ee.Reducer.max(), '', True),
        geometry=geometry,
        scale=30,
        maxPixels=1e9
    ).getInfo()

    # ── MODIS ──
    print(f"   Fetching MODIS for {city_name}...")
    modis = ee.ImageCollection('MODIS/061/MOD11A1') \
        .filterBounds(geometry) \
        .filterDate('2023-03-01', '2023-05-31') \
        .select('LST_Day_1km') \
        .map(modis_to_celsius)

    modis_count = modis.size().getInfo()
    print(f"   ✅ MODIS images: {modis_count}")

    modis_stats = modis.select('LST_Celsius').mean().reduceRegion(
        reducer=ee.Reducer.mean().combine(ee.Reducer.max(), '', True),
        geometry=geometry,
        scale=1000,
        maxPixels=1e9
    ).getInfo()

    # ── Print results ──
    l_avg = landsat_stats.get('LST_Celsius_mean', 0)
    l_max = landsat_stats.get('LST_Celsius_max', 0)
    m_avg = modis_stats.get('LST_Celsius_mean', 0)
    m_max = modis_stats.get('LST_Celsius_max', 0)

    print(f"\n  {'Metric':<25} {'Landsat 9':>12} {'MODIS':>12}")
    print(f"  {'─'*50}")
    print(f"  {'Resolution':<25} {'30m':>12} {'1km':>12}")
    print(f"  {'Images found':<25} {landsat_count:>12} {modis_count:>12}")
    print(f"  {'Avg LST (°C)':<25} {l_avg:>11.2f}° {m_avg:>11.2f}°")
    print(f"  {'Max LST (°C)':<25} {l_max:>11.2f}° {m_max:>11.2f}°")
    print(f"  {'Revisit time':<25} {'16 days':>12} {'Daily':>12}")

print("\n Comparison complete across all four cities")