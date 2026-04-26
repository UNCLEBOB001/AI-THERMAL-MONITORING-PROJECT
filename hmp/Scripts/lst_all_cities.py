import ee

ee.Initialize(project='thermal-monitoring-gee')

# Define all four target cities
cities = {
    'Lagos':         ee.Geometry.Rectangle([3.1, 6.3, 3.7, 6.7]),
    'Abuja':         ee.Geometry.Rectangle([7.2, 8.8, 7.7, 9.3]),
    'Kano':          ee.Geometry.Rectangle([8.4, 11.9, 8.7, 12.2]),
    'Port Harcourt': ee.Geometry.Rectangle([6.9, 4.7, 7.1, 4.9]),
}

# Conversion function
def convert_to_celsius(image):
    lst = image.select('ST_B10') \
        .multiply(0.00341802) \
        .add(149.0) \
        .subtract(273.15) \
        .rename('LST_Celsius')
    return image.addBands(lst)

print("🌍 LST Analysis — All Target Cities (2023)\n")
print(f"{'City':<20} {'Avg LST':>10} {'Min LST':>10} {'Max LST':>10}")
print("-" * 55)

for city_name, geometry in cities.items():
    collection = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
        .filterBounds(geometry) \
        .filterDate('2023-01-01', '2023-12-31') \
        .filter(ee.Filter.lt('CLOUD_COVER', 20)) \
        .map(convert_to_celsius)

    mean_lst = collection.select('LST_Celsius').mean()

    stats = mean_lst.reduceRegion(
        reducer=ee.Reducer.mean() \
            .combine(ee.Reducer.min(), '', True) \
            .combine(ee.Reducer.max(), '', True),
        geometry=geometry,
        scale=30,
        maxPixels=1e9
    ).getInfo()

    avg = stats.get('LST_Celsius_mean', 'N/A')
    mn  = stats.get('LST_Celsius_min', 'N/A')
    mx  = stats.get('LST_Celsius_max', 'N/A')

    if avg != 'N/A':
        print(f"{city_name:<20} {avg:>9.2f}°C {mn:>9.2f}°C {mx:>9.2f}°C")
    else:
        print(f"{city_name:<20} {'No data':>10}")

print("\n✅ Multi-city LST extraction complete")