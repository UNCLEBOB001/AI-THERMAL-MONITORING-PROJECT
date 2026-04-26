import ee

ee.Initialize(project='thermal-monitoring-gee')

cities = {
    'Lagos':         ee.Geometry.Rectangle([3.1, 6.3, 3.7, 6.7]),
    'Abuja':         ee.Geometry.Rectangle([7.2, 8.8, 7.7, 9.3]),
    'Kano':          ee.Geometry.Rectangle([8.4, 11.9, 8.7, 12.2]),
    'Port Harcourt': ee.Geometry.Rectangle([6.9, 4.7, 7.1, 4.9]),
}

ASPHALT_RISK    = 50
ASPHALT_FAILURE = 60
TRANSFORMER_RISK = 40

def landsat_to_celsius(image):
    lst = image.select('ST_B10') \
        .multiply(0.00341802) \
        .add(149.0) \
        .subtract(273.15) \
        .rename('LST_Celsius')
    return image.addBands(lst)

# Land mask — excludes water pixels
worldcover  = ee.Image('ESA/WorldCover/v200/2021')
land_mask   = worldcover.neq(80)  # class 80 = water

print("🗺️  Infrastructure Heat Risk Mapping (Land Only)")
print("=" * 60)

for city_name, geometry in cities.items():
    print(f"\n Mapping {city_name}... please wait")

    # Load collection
    landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
        .filterBounds(geometry) \
        .filterDate('2023-03-01', '2023-05-31') \
        .filter(ee.Filter.lt('CLOUD_COVER', 20)) \
        .map(landsat_to_celsius)

    # ── Check for empty collection ─────────────────────────────────────────
    count = landsat.size().getInfo()
    if count == 0:
        print(f" No Landsat images found — trying wider date range...")

        # Try wider date range
        landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
            .filterBounds(geometry) \
            .filterDate('2023-01-01', '2023-12-31') \
            .filter(ee.Filter.lt('CLOUD_COVER', 30)) \
            .map(landsat_to_celsius)

        count = landsat.size().getInfo()

        if count == 0:
            print(f"  Still no images found for {city_name} — skipping")
            continue

        print(f"   Found {count} images with wider range")

    # ── Apply land mask ────────────────────────────────────────────────────
    mean_lst = landsat.select('LST_Celsius').mean() \
                      .updateMask(land_mask)

    # ── Risk classification ────────────────────────────────────────────────
    risk_map = mean_lst \
        .where(mean_lst.lt(ASPHALT_RISK), 0) \
        .where(mean_lst.gte(ASPHALT_RISK).And(mean_lst.lt(ASPHALT_FAILURE)), 1) \
        .where(mean_lst.gte(ASPHALT_FAILURE).And(mean_lst.lt(65)), 2) \
        .where(mean_lst.gte(65), 3) \
        .rename('Risk_Zone')

    # ── Risk zone percentages ──────────────────────────────────────────────
    total_pixels = risk_map.reduceRegion(
        reducer=ee.Reducer.count(),
        geometry=geometry,
        scale=30,
        maxPixels=1e9
    ).getInfo().get('Risk_Zone', 0)

    if total_pixels == 0:
        print(f"   No land pixels found — skipping")
        continue

    for risk_level, label in enumerate(['Low (<50°C)', 'Medium (50-60°C)',
                                         'High (60-65°C)', 'Critical (>65°C)']):
        zone_pixels = risk_map.eq(risk_level).reduceRegion(
            reducer=ee.Reducer.sum(),
            geometry=geometry,
            scale=30,
            maxPixels=1e9
        ).getInfo().get('Risk_Zone', 0)

        pct = (zone_pixels / total_pixels * 100)
        bar = '█' * int(pct / 5)
        print(f"   {label:<20} {pct:>5.1f}%  {bar}")

    # ── City stats ─────────────────────────────────────────────────────────
    stats = mean_lst.reduceRegion(
        reducer=ee.Reducer.mean() \
            .combine(ee.Reducer.max(), '', True) \
            .combine(ee.Reducer.percentile([90]), '', True),
        geometry=geometry,
        scale=30,
        maxPixels=1e9
    ).getInfo()

    avg = stats.get('LST_Celsius_mean', 0)
    mx  = stats.get('LST_Celsius_max', 0)
    p90 = stats.get('LST_Celsius_p90', 0)

    print(f"\n   Avg LST (land) : {avg:.2f}°C")
    print(f"   Max LST        : {mx:.2f}°C")
    print(f"   90th percentile: {p90:.2f}°C")

    if avg >= TRANSFORMER_RISK:
        print(f"  Transformer risk ACTIVE — avg exceeds {TRANSFORMER_RISK}°C")
    else:
        print(f"  Transformer risk LOW — avg below {TRANSFORMER_RISK}°C")

print("\n Infrastructure heat risk mapping complete")