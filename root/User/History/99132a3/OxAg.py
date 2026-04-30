import pandas as pd
import os
from supabase import create_client, Client

# Supabase configuration
SUPABASE_URL = "https://noxgskxbpmcglneecrpw.supabase.co/rest/v1/"  # REPLACE THIS
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5veGdza3hicG1jZ2xuZWVjcnB3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3Nzc1MzEzNTAsImV4cCI6MjA5MzEwNzM1MH0.iIKfWHrnL2qFWAR5tP-wHDJv5HC6GzItpeoRNQC9yg0"  # REPLACE THIS

# Initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Load assets from CSV
df = pd.read_csv('ai_model/data/substation/all_substations_gee.csv')
print(f"Loaded {len(df)} assets from CSV")

# Insert assets into Supabase
success_count = 0
error_count = 0

for idx, row in df.iterrows():
    asset_id = f"SUB-{idx:03d}"
    name = row.get('name', asset_id)
    if pd.isna(name):
        name = asset_id
    
    voltage = row.get('voltage', 'Unknown')
    if pd.isna(voltage):
        voltage = 'Unknown'
    
    longitude = float(row['longitude'])
    latitude = float(row['latitude'])
    
    # Create PostGIS point
    location = f"POINT({longitude} {latitude})"
    
    try:
        data = {
            'asset_id': asset_id,
            'name': str(name),
            'type': 'transformer',
            'city': 'Nigeria',
            'voltage_kv': str(voltage),
            'longitude': longitude,
            'latitude': latitude,
            'location': location,
            'ndvi': 0.15,
            'ndbi': 0.40,
            'ndwi': -0.10,
            'lst_celsius': 35.0
        }
        
        result = supabase.table('assets').insert(data).execute()
        success_count += 1
        print(f"✓ Imported {asset_id}: {name}")
        
    except Exception as e:
        error_count += 1
        print(f"✗ Failed {asset_id}: {e}")

print(f"\nImport complete: {success_count} succeeded, {error_count} failed")
EOF
