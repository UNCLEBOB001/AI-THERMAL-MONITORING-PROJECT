import ee

ee.Initialize(project='thermal-monitoring-gee')

print("🌆 Urban Heat Island (UHI) Delta Analysis")


cities = {
    'Lagos':         ee.Geometry.Rectangle([3.1, 6.3, 3.7, 6.7]),
    'Abuja':         ee.Geometry.Rectangle([7.2, 8.8, 7.7, 9.3]),
    'Kano':          ee.Geometry.Rectangle([8.4, 11.9, 8.7, 12.2]),
    'Port Harcourt': ee.Geometry.Rectangle([6.9, 4.7, 7.1, 4.9]),
}

def landsat_to_celsius(image):
    lst = image.select('ST_B10') \
        .multiply(0.00341802) \
        .add(149.0) \
        .subtract(273.15) \
        .rename('LST_Celsius')
    return image.addBands(lst)

worldcover = ee.Image('ESA/WorldCover/v200/2021')

for city_name, geometry in cities.items():
    print(f"\n📍 {city_name} UHI Analysis... please wait")

    # ── Load collection with empty check ──────────────────────────────────
    landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
        .filterBounds(geometry) \
        .filterDate('2023-03-01', '2023-05-31') \
        .filter(ee.Filter.lt('CLOUD_COVER', 20)) \
        .map(landsat_to_celsius)

    count = landsat.size().getInfo()

    if count == 0:
        print(f"     No images in dry season — trying full year...")
        landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
            .filterBounds(geometry) \
            .filterDate('2023-01-01', '2023-12-31') \
            .filter(ee.Filter.lt('CLOUD_COVER', 30)) \
            .map(landsat_to_celsius)

        count = landsat.size().getInfo()

        if count == 0:
            print(f"    No images found for {city_name} — skipping")
            continue

        print(f"    Found {count} images with wider range")

    mean_lst = landsat.select('LST_Celsius').mean()

    # ── Urban mask (WorldCover class 50 = built-up) ────────────────────────
    urban_mask = worldcover.eq(50)

    # ── Vegetation mask (trees, shrubland, grassland) ──────────────────────
    veg_mask = worldcover.eq(10) \
        .Or(worldcover.eq(20)) \
        .Or(worldcover.eq(30))

    # ── Urban LST ─────────────────────────────────────────────────────────
    urban_lst = mean_lst.updateMask(urban_mask).reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=geometry,
        scale=30,
        maxPixels=1e9
    ).getInfo()

    # ── Vegetation LST ─────────────────────────────────────────────────────
    veg_lst = mean_lst.updateMask(veg_mask).reduceRegion(
        reducer=ee.Reducer.mean(),
        geometry=geometry,
        scale=30,
        maxPixels=1e9
    ).getInfo()

    urban_temp = urban_lst.get('LST_Celsius')
    veg_temp   = veg_lst.get('LST_Celsius')

    if urban_temp and veg_temp:
        uhi_delta = urban_temp - veg_temp
        print(f"   Urban LST      : {urban_temp:.2f}°C")
        print(f"   Vegetation LST : {veg_temp:.2f}°C")
        print(f"   UHI Delta      : +{uhi_delta:.2f}°C")

        if uhi_delta >= 5:
            print(f"   🔴 Severe UHI — infrastructure at elevated risk")
        elif uhi_delta >= 3:
            print(f"   🟡 Moderate UHI — monitor closely")
        else:
            print(f"   🟢 Low UHI — within manageable range")
    else:
        print(f"     Insufficient urban or vegetation pixels for UHI calculation")

print("\n UHI analysis complete")