import geopandas as gpd
import pandas as pd
from shapely.geometry import LineString, MultiLineString

# Load the shapefile
gdf = gpd.read_file('Nigeria Electricity Transmission Network.shp')

print('Columns:', gdf.columns.tolist())
print()
print('Number of features:', len(gdf))
print()

# Extract all endpoints from LineString and MultiLineString
points = []

for idx, row in gdf.iterrows():
    geom = row.geometry
    
    # Handle different geometry types
    if geom.geom_type == 'LineString':
        coords = list(geom.coords)
        if coords:
            # Start point
            points.append({
                'longitude': coords[0][0],
                'latitude': coords[0][1],
                'from_substation': row.get('FROM_NM', 'Unknown'),
                'to_substation': row.get('TO_NM', 'Unknown'),
                'voltage_kv': row.get('VOLTAGE_KV', 'Unknown'),
                'status': row.get('STATUS', 'Unknown'),
                'country': row.get('CNTRY_NAME', 'Unknown')
            })
            # End point
            points.append({
                'longitude': coords[-1][0],
                'latitude': coords[-1][1],
                'from_substation': row.get('FROM_NM', 'Unknown'),
                'to_substation': row.get('TO_NM', 'Unknown'),
                'voltage_kv': row.get('VOLTAGE_KV', 'Unknown'),
                'status': row.get('STATUS', 'Unknown'),
                'country': row.get('CNTRY_NAME', 'Unknown')
            })
    
    elif geom.geom_type == 'MultiLineString':
        # For MultiLineString, iterate through each line part
        for line in geom.geoms:
            coords = list(line.coords)
            if coords:
                # Start point of this line part
                points.append({
                    'longitude': coords[0][0],
                    'latitude': coords[0][1],
                    'from_substation': row.get('FROM_NM', 'Unknown'),
                    'to_substation': row.get('TO_NM', 'Unknown'),
                    'voltage_kv': row.get('VOLTAGE_KV', 'Unknown'),
                    'status': row.get('STATUS', 'Unknown'),
                    'country': row.get('CNTRY_NAME', 'Unknown')
                })
                # End point of this line part
                points.append({
                    'longitude': coords[-1][0],
                    'latitude': coords[-1][1],
                    'from_substation': row.get('FROM_NM', 'Unknown'),
                    'to_substation': row.get('TO_NM', 'Unknown'),
                    'voltage_kv': row.get('VOLTAGE_KV', 'Unknown'),
                    'status': row.get('STATUS', 'Unknown'),
                    'country': row.get('CNTRY_NAME', 'Unknown')
                })

print(f'Extracted {len(points)} raw points (including duplicates)')

# Remove duplicates (same coordinates)
points_df = pd.DataFrame(points)
points_df = points_df.drop_duplicates(subset=['longitude', 'latitude'])

print(f'Unique points after deduplication: {len(points_df)}')

# Filter to Nigeria only
nigeria_points = points_df[points_df['country'].str.contains('Nigeria', case=False, na=False)]
print(f'Points in Nigeria: {len(nigeria_points)}')

# Save to CSV
nigeria_points.to_csv('extracted_substations.csv', index=False)
print(f'\nSaved to extracted_substations.csv')

print('\nPreview (first 10 rows):')
print(nigeria_points.head(10))

# Also save a clean version with just coordinates for FastAPI
clean_df = nigeria_points[['longitude', 'latitude', 'from_substation', 'to_substation', 'voltage_kv']].copy()
clean_df.to_csv('substations_clean.csv', index=False)
print(f'\nSaved clean version to substations_clean.csv')