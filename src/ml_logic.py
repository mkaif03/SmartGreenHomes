import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import IsolationForest
import joblib
import os

class ResourceBrain:
    def __init__(self, resource_name):
        self.resource_name = resource_name
        self.forecast_model = LinearRegression()
        self.anomaly_model = IsolationForest(contamination=0.05) # Assume 5% of data is "unusual"
        
    def prepare_features(self, df):
        """Convert timestamps into numerical features for ML."""
        df = df.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        return df[['hour', 'day_of_week']], df[self.resource_name]

    def train(self, df):
        """Train both Forecasting and Anomaly Detection models."""
        X, y = self.prepare_features(df)
        
        # 1. Train Forecasting (Regression)
        self.forecast_model.fit(X, y)
        
        # 2. Train Anomaly Detection
        # We use the raw value and the hour to detect if a spike is 'weird' for that time
        features_for_anomaly = X.copy()
        features_for_anomaly['value'] = y
        self.anomaly_model.fit(features_for_anomaly)
        
        print(f"✅ Brain for {self.resource_name} has been trained.")

    def check_consumption(self, hour, day_of_week, current_value):
        """
        Returns:
        - Prediction for this hour
        - Anomaly Status (True if unusual)
        """
        input_data = pd.DataFrame([[hour, day_of_week]], columns=['hour', 'day_of_week'])
        prediction = self.forecast_model.predict(input_data)[0]
        
        # Check for anomaly
        anomaly_input = pd.DataFrame([[hour, day_of_week, current_value]], 
                                     columns=['hour', 'day_of_week', 'value'])
        # IsolationForest returns -1 for anomalies
        is_anomaly = self.anomaly_model.predict(anomaly_input)[0] == -1
        
        return max(0, prediction), is_anomaly

# --- Testing the Logic ---
if __name__ == "__main__":
    # Create models directory if it doesn't exist
    if not os.path.exists('models'):
        os.makedirs('models')

    data_path = os.path.join('data', 'raw_usage.csv')
    
    if os.path.exists(data_path):
        df = pd.read_csv(data_path)
        resources = ['electricity_kwh', 'water_liters', 'gas_m3']
        
        for res in resources:
            # 1. Train
            brain = ResourceBrain(res)
            brain.train(df)
            
            # 2. Save (Persistence)
            # This 'freezes' the brain so the UI can use it later
            model_filename = f'models/{res}_model.pkl'
            joblib.dump(brain, model_filename)
            print(f"💾 Saved {res} model to {model_filename}")

        print("\n🚀 ALL MODELS ARE READY FOR THE UI!")