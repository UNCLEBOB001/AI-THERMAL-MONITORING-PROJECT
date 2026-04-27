import pandas as pd
import numpy as np
import joblib
import os
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Load model and scaler
model_path = "ai_model/models/urban_heat_model.pkl"
scaler_path = "ai_model/models/scaler.pkl"
data_path = "ai_model/data/Nigeria_Training_Full.csv"

model = joblib.load(model_path)
scaler = joblib.load(scaler_path)
df = pd.read_csv(data_path)

# Clean data
df = df.dropna()

# Prepare features
df['city_code'] = df['city'].map({'Lagos': 1, 'Abuja': 0})
df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)

features = ['NDVI', 'NDBI', 'NDWI', 'month', 'month_sin', 'month_cos', 'city_code']
X = df[features]
y = df['LST_C']

# Scale features
X_scaled = scaler.transform(X)

# Predict
predictions = model.predict(X_scaled)

# Calculate metrics
mae = mean_absolute_error(y, predictions)
rmse = np.sqrt(mean_squared_error(y, predictions))
r2 = r2_score(y, predictions)

print("="*50)
print("MODEL ACCURACY ON ALL DATA")
print("="*50)
print(f"Mean Absolute Error (MAE): {mae:.2f}°C")
print(f"Root Mean Square Error (RMSE): {rmse:.2f}°C")
print(f"R-squared (R2): {r2:.3f}")
print(f"Accuracy within 2°C: {(abs(y - predictions) <= 2).mean() * 100:.1f}%")
print(f"Accuracy within 3°C: {(abs(y - predictions) <= 3).mean() * 100:.1f}%")
print(f"Accuracy within 5°C: {(abs(y - predictions) <= 5).mean() * 100:.1f}%")

# By city
print("\n" + "="*50)
print("ACCURACY BY CITY")
print("="*50)
for city in ['Lagos', 'Abuja']:
    city_mask = df['city'] == city
    city_y = y[city_mask]
    city_pred = predictions[city_mask]
    city_mae = mean_absolute_error(city_y, city_pred)
    print(f"{city}: MAE = {city_mae:.2f}°C ({len(city_y)} samples)")

# By temperature range
print("\n" + "="*50)
print("ACCURACY BY TEMPERATURE RANGE")
print("="*50)

ranges = [(30, 35), (35, 40), (40, 45), (45, 50), (50, 55)]
for low, high in ranges:
    mask = (y >= low) & (y < high)
    if mask.sum() > 0:
        range_mae = mean_absolute_error(y[mask], predictions[mask])
        print(f"{low}-{high}°C: MAE = {range_mae:.2f}°C ({mask.sum()} samples)")