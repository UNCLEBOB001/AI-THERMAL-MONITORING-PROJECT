import pandas as pd
import numpy as np
import os
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib

# Get the absolute path to the project root
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
data_folder = os.path.join(project_root, 'ai_model', 'data')
models_folder = os.path.join(project_root, 'ai_model', 'models')

# Look for any CSV file in the data folder
csv_files = [f for f in os.listdir(data_folder) if f.endswith('.csv')]

if csv_files:
    DATA_PATH = os.path.join(data_folder, csv_files[0])
    print(f"Found data file: {csv_files[0]}")
else:
    DATA_PATH = None
    print("No CSV files found in ai_model/data/")

MODEL_PATH = os.path.join(models_folder, 'urban_heat_model.pkl')
SCALER_PATH = os.path.join(models_folder, 'scaler.pkl')

def load_data():
    """Load the CSV file"""
    if DATA_PATH is None or not os.path.exists(DATA_PATH):
        print(f"Error: No CSV file found in {data_folder}")
        print("Please place your GEE exported CSV in the ai_model/data/ folder")
        return None
    
    df = pd.read_csv(DATA_PATH)
    print(f"Loaded {len(df)} records from {os.path.basename(DATA_PATH)}")
    print(f"Columns: {df.columns.tolist()}")
    return df

def preprocess_data(df):
    """Prepare features and target for training"""
    
    # Drop rows with missing values
    df = df.dropna()
    print(f"After dropping NaN: {len(df)} records")
    
    # Check if city column exists and encode it
    if 'city' in df.columns:
        df['city_code'] = df['city'].map({'Lagos': 1, 'Abuja': 0})
    else:
        print("Warning: No 'city' column found. Using default city_code=0")
        df['city_code'] = 0
    
    # Select features for training (using available columns)
    possible_features = ['NDVI', 'NDBI', 'NDWI', 'month', 'month_sin', 'month_cos', 'city_code']
    feature_columns = [col for col in possible_features if col in df.columns]
    target_column = 'LST_C' if 'LST_C' in df.columns else 'LST_Celsius'
    
    if target_column not in df.columns:
        print(f"Error: Target column not found. Available columns: {df.columns.tolist()}")
        return None, None, None
    
    X = df[feature_columns]
    y = df[target_column]
    
    print(f"Features ({len(feature_columns)}): {feature_columns}")
    print(f"Target: {target_column}")
    print(f"X shape: {X.shape}")
    print(f"y shape: {y.shape}")
    
    return X, y, feature_columns

def train_model(X, y):
    """Train Random Forest model"""
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train_scaled, y_train)
    
    y_pred = model.predict(X_test_scaled)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)
    
    print("\n" + "="*50)
    print("MODEL PERFORMANCE")
    print("="*50)
    print(f"Mean Absolute Error (MAE): {mae:.2f}°C")
    print(f"Root Mean Square Error (RMSE): {rmse:.2f}°C")
    print(f"R-squared (R2): {r2:.3f}")
    
    if len(X.columns) > 0:
        feature_importance = pd.DataFrame({
            'feature': X.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        print("\nFEATURE IMPORTANCE:")
        print(feature_importance.to_string(index=False))
    
    return model, scaler

def save_model(model, scaler):
    """Save model and scaler"""
    os.makedirs(models_folder, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    print(f"\nModel saved to: {MODEL_PATH}")
    print(f"Scaler saved to: {SCALER_PATH}")

def main():
    print("="*50)
    print("URBAN HEAT AI MODEL TRAINING")
    print("="*50)
    
    df = load_data()
    if df is None:
        return
    
    print("\nDATA PREVIEW:")
    print(df.head())
    
    X, y, features = preprocess_data(df)
    if X is None:
        return
    
    model, scaler = train_model(X, y)
    save_model(model, scaler)
    
    print("\n" + "="*50)
    print("TRAINING COMPLETE")
    print("="*50)


if __name__ == "__main__":
    main()