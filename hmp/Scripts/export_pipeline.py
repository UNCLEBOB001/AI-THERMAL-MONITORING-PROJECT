import ee
import os
import json
import csv

ee.Initialize(project='thermal-monitoring-gee')

# ── OUTPUT FOLDER ──────────────────────────────────────────────────────────
os.makedirs('outputs/maps', exist_ok=True)
os.makedirs('outputs/reports', exist_ok=True)

cities = {
    'Lagos':         ee.Geometry.Rectangle([3.1, 6.3, 3.7, 6.7]),
    'Abuja':         ee.Geometry.Rectangle([7.2, 8.8, 7.7, 9.3]),
    'Kano':          ee.Geometry.Rectangle([8.4, 11.9, 8.7, 12.2]),
    'Port Harcourt': ee.Geometry.Rectangle([6.9, 4.7, 7.1, 4.9]),
}

ASPHALT_RISK     = 50
ASPHALT_FAILURE  = 60
TRANSFORMER_RISK = 40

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

worldcover = ee.Image('ESA/WorldCover/v200/2021')
land_mask  = worldcover.neq(80)

print("📦 Export Pipeline — Nigerian Infrastructure Heat Data")
print("=" * 60)

# ── COLLECT ALL RESULTS ────────────────────────────────────────────────────
all_results = []

for city_name, geometry in cities.items():
    print(f"\n📍 Processing {city_name}...")

    result = {
        'city': city_name,
        'landsat_avg_lst':  None,
        'landsat_max_lst':  None,
        'landsat_p90_lst':  None,
        'modis_avg_lst':    None,
        'modis_max_lst':    None,
        'uhi_delta':        None,
        'transformer_risk': None,
        'dominant_risk_zone': None,
        'images_used':      None,
    }

    # ── Landsat ───────────────────────────────────────────────────────────
    landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
        .filterBounds(geometry) \
        .filterDate('2023-03-01', '2023-05-31') \
        .filter(ee.Filter.lt('CLOUD_COVER', 20)) \
        .map(landsat_to_celsius)

    count = landsat.size().getInfo()

    if count == 0:
        landsat = ee.ImageCollection('LANDSAT/LC09/C02/T1_L2') \
            .filterBounds(geometry) \
            .filterDate('2023-01-01', '2023-12-31') \
            .filter(ee.Filter.lt('CLOUD_COVER', 30)) \
            .map(landsat_to_celsius)
        count = landsat.size().getInfo()

    result['images_used'] = count

    if count > 0:
        mean_lst = landsat.select('LST_Celsius').mean() \
                          .updateMask(land_mask)

        stats = mean_lst.reduceRegion(
            reducer=ee.Reducer.mean() \
                .combine(ee.Reducer.max(), '', True) \
                .combine(ee.Reducer.percentile([90]), '', True),
            geometry=geometry,
            scale=30,
            maxPixels=1e9
        ).getInfo()

        result['landsat_avg_lst'] = round(stats.get('LST_Celsius_mean', 0), 2)
        result['landsat_max_lst'] = round(stats.get('LST_Celsius_max', 0), 2)
        result['landsat_p90_lst'] = round(stats.get('LST_Celsius_p90', 0), 2)

        # Risk zone classification
        risk_map = mean_lst \
            .where(mean_lst.lt(ASPHALT_RISK), 0) \
            .where(mean_lst.gte(ASPHALT_RISK).And(mean_lst.lt(ASPHALT_FAILURE)), 1) \
            .where(mean_lst.gte(ASPHALT_FAILURE).And(mean_lst.lt(65)), 2) \
            .where(mean_lst.gte(65), 3) \
            .rename('Risk_Zone')

        total = risk_map.reduceRegion(
            reducer=ee.Reducer.count(),
            geometry=geometry,
            scale=30,
            maxPixels=1e9
        ).getInfo().get('Risk_Zone', 1)

        zone_labels = ['Low', 'Medium', 'High', 'Critical']
        zone_pcts   = []

        for i in range(4):
            px = risk_map.eq(i).reduceRegion(
                reducer=ee.Reducer.sum(),
                geometry=geometry,
                scale=30,
                maxPixels=1e9
            ).getInfo().get('Risk_Zone', 0)
            zone_pcts.append(px / total * 100)

        result['dominant_risk_zone'] = zone_labels[zone_pcts.index(max(zone_pcts))]
        result['transformer_risk']   = 'ACTIVE' \
            if result['landsat_avg_lst'] >= TRANSFORMER_RISK else 'LOW'

        # UHI delta
        urban_mask = worldcover.eq(50)
        veg_mask   = worldcover.eq(10).Or(worldcover.eq(20)).Or(worldcover.eq(30))

        urban_temp = mean_lst.updateMask(urban_mask).reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=geometry,
            scale=30,
            maxPixels=1e9
        ).getInfo().get('LST_Celsius')

        veg_temp = mean_lst.updateMask(veg_mask).reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=geometry,
            scale=30,
            maxPixels=1e9
        ).getInfo().get('LST_Celsius')

        if urban_temp and veg_temp:
            result['uhi_delta'] = round(urban_temp - veg_temp, 2)

    # ── MODIS ─────────────────────────────────────────────────────────────
    modis = ee.ImageCollection('MODIS/061/MOD11A1') \
        .filterBounds(geometry) \
        .filterDate('2023-03-01', '2023-05-31') \
        .select('LST_Day_1km') \
        .map(modis_to_celsius)

    modis_stats = modis.select('LST_Celsius').mean().reduceRegion(
        reducer=ee.Reducer.mean().combine(ee.Reducer.max(), '', True),
        geometry=geometry,
        scale=1000,
        maxPixels=1e9
    ).getInfo()

    result['modis_avg_lst'] = round(modis_stats.get('LST_Celsius_mean', 0), 2)
    result['modis_max_lst'] = round(modis_stats.get('LST_Celsius_max', 0), 2)

    all_results.append(result)
    print(f"   ✅ {city_name} processed")

# ── EXPORT 1: CSV ──────────────────────────────────────────────────────────
csv_path = 'outputs/reports/nigeria_lst_report.csv'
fieldnames = list(all_results[0].keys())

with open(csv_path, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(all_results)

print(f"\n📄 CSV exported → {csv_path}")

# ── EXPORT 2: GeoJSON ──────────────────────────────────────────────────────
city_coords = {
    'Lagos':         [3.4,  6.5],
    'Abuja':         [7.45, 9.05],
    'Kano':          [8.55, 12.05],
    'Port Harcourt': [7.0,  4.8],
}

geojson = {
    "type": "FeatureCollection",
    "features": []
}

for r in all_results:
    feature = {
        "type": "Feature",
        "geometry": {
            "type": "Point",
            "coordinates": city_coords[r['city']]
        },
        "properties": r
    }
    geojson["features"].append(feature)

geojson_path = 'outputs/maps/nigeria_heat_risk.geojson'
with open(geojson_path, 'w') as f:
    json.dump(geojson, f, indent=2)

print(f"🗺️  GeoJSON exported → {geojson_path}")

# ── EXPORT 3: Summary report ───────────────────────────────────────────────
summary_path = 'outputs/reports/summary.txt'
with open(summary_path, 'w') as f:
    f.write("NIGERIA INFRASTRUCTURE HEAT RISK SUMMARY\n")
    f.write("AI-Driven Infrastructure Resilience Project\n")
    f.write("=" * 50 + "\n\n")

    for r in all_results:
        f.write(f"City: {r['city']}\n")
        f.write(f"  Landsat Avg LST  : {r['landsat_avg_lst']}°C\n")
        f.write(f"  Landsat Max LST  : {r['landsat_max_lst']}°C\n")
        f.write(f"  MODIS Avg LST    : {r['modis_avg_lst']}°C\n")
        f.write(f"  UHI Delta        : +{r['uhi_delta']}°C\n")
        f.write(f"  Dominant Risk    : {r['dominant_risk_zone']}\n")
        f.write(f"  Transformer Risk : {r['transformer_risk']}\n")
        f.write("\n")

print(f"📋 Summary report exported → {summary_path}")
print("\n✅ All exports complete")