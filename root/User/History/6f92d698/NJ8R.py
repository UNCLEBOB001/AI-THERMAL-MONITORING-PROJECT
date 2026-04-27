import pandas as pd
import xgboost as xgb
import joblib
import os

project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
data_folder = os.path.join(project_root, 'ai_model', 'data')
models_folder = os.path.join(project_root, 'ai_model', 'models')

df = pd.read_csv(os.path.join(data_folder, 'Nigeria_Training_Full.csv'))

# Drop missing
df = df.dropna()

# Create risk labels from temperature
def assign_risk(temp):
    if temp < 35:
        return 0  # Low
    elif temp < 45:
        return 1  # Moderate
    elif temp < 55:
        return 2  # High
    else:
        return 3  # Critical

df['risk'] = df['LST_C'].apply(assign_risk)

# Features
features = ['NDVI', 'NDBI', 'NDWI', 'month', 'month_sin', 'month_cos']
city_code = [1 if c == 'Lagos' else 0 for c in df['city']]
df['city_code'] = city_code
features.append('city_code')

X = df[features]
y = df['risk']

# Train XGBoost
model = xgb.XGBClassifier(
    n_estimators=100,
    max_depth=6,
    learning_rate=0.1,
    random_state=42
)
model.fit(X, y)

# Save
joblib.dump(model, os.path.join(models_folder, 'risk_classifier.pkl'))
print("XGBoost model saved")