"""
Urban Heat AI Model Training Script
Trains a Random Forest model to predict Land Surface Temperature (LST_C)
from satellite-derived features (NDVI, NDBI, NDWI, month, city)

Output: model.pkl and scaler.pkl for FastAPI backend
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os

# Configuration
DATA_PATH = "../data/Nigeria_Training_Full.csv"  # Update with your actual file name
MODEL_PATH = "../models/urban_heat_model.pkl"
SCALER_PATH = "../models/scaler.pkl"

def load_data():
    """Load the CSV file from GEE export"""
    if not os.path.exists(DATA_PATH):
        print(f"Error: Data file not found at {DATA_PATH}")
        print("Please place your GEE exported CSV in the ai_model/data/ folder")
        return None
    
    df = pd.read_csv(DATA_PATH)
    print(f"Loaded {len(df)} records")
    print(f"Columns: {df.columns.tolist()}")
    return df

def preprocess_data(df):
    """Prepare features and target for training"""
    
    # Drop rows with missing values
    df = df.dropna()
    print(f"After dropping NaN: {len(df)} records")
    
    # Encode city as binary (Lagos=1, Abuja=0)
    df['city_code'] = df['city'].map({'Lagos': 1, 'Abuja': 0})
    
    # Select features for training
    feature_columns = ['NDVI', 'NDBI', 'NDWI', 'month', 'month_sin', 'month_cos', 'city_code']
    target_column = 'LST_C'
    
    # Check if all features exist
    missing = [col for col in feature_columns if col not in df.columns]
    if missing:
        print(f"Warning: Missing columns {missing}")
        print("Using available columns only")
        feature_columns = [col for col in feature_columns if col in df.columns]
    
    X = df[feature_columns]
    y = df[target_column]
    
    print(f"Features: {feature_columns}")
    print(f"Target: {target_column}")
    print(f"X shape: {X.shape}")
    print(f"y shape: {y.shape}")
    
    return X, y, feature_columns

def train_model(X, y):
    """Train Random Forest model"""
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train model
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train_scaled, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test_scaled)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)
    
    # Cross-validation
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='r2')
    
    print("\n" + "="*50)
    print("MODEL PERFORMANCE")
    print("="*50)
    print(f"Mean Absolute Error (MAE): {mae:.2f}°C")
    print(f"Root Mean Square Error (RMSE): {rmse:.2f}°C")
    print(f"R-squared (R2): {r2:.3f}")
    print(f"Cross-validation R2 (mean): {cv_scores.mean():.3f} (+/- {cv_scores.std():.3f})")
    print("="*50)
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\nFEATURE IMPORTANCE:")
    print(feature_importance.to_string(index=False))
    
    return model, scaler

def save_model(model, scaler):
    """Save model and scaler for FastAPI backend"""
    
    # Create models directory if it doesn't exist
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    
    # Save
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    
    print(f"\nModel saved to: {MODEL_PATH}")
    print(f"Scaler saved to: {SCALER_PATH}")

def main():
    print("="*50)
    print("URBAN HEAT AI MODEL TRAINING")
    print("="*50)
    
    # Load data
    df = load_data()
    if df is None:
        return
    
    # Preview data
    print("\nDATA PREVIEW:")
    print(df.head())
    print("\nDATA STATISTICS:")
    print(df[['LST_C', 'NDVI', 'NDBI', 'NDWI']].describe())
    
    # Preprocess
    X, y, features = preprocess_data(df)
    
    # Train
    model, scaler = train_model(X, y)
    
    # Save
    save_model(model, scaler)
    
    print("\n" + "="*50)
    print("TRAINING COMPLETE")
    print("="*50)

if __name__ == "__main__":
    main()
