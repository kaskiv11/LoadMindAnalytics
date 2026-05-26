"""
Forecasting Module
Predicts future training load using machine learning models
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from typing import Dict, Tuple, List
import joblib


class LoadForecaster:
    """Forecasts training load for future sessions"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = []
    
    @staticmethod
    def prepare_features(df: pd.DataFrame) -> Tuple[pd.DataFrame, np.ndarray]:
        """
        Prepare features for forecasting
        
        Args:
            df: DataFrame with training data
            
        Returns:
            Tuple of (features DataFrame, target array)
        """
        df_copy = df.copy()
        
        # Calculate load as target
        resting_hr = 60
        df_copy['target_load'] = (df_copy['heart_rate'] - resting_hr) * df_copy['duration']
        
        # Create features
        features = pd.DataFrame()
        
        if 'heart_rate' in df_copy.columns:
            features['avg_hr'] = df_copy['heart_rate'].rolling(window=3, min_periods=1).mean()
            features['max_hr'] = df_copy['heart_rate'].rolling(window=3, min_periods=1).max()
        
        if 'duration' in df_copy.columns:
            features['avg_duration'] = df_copy['duration'].rolling(window=3, min_periods=1).mean()
        
        if 'steps' in df_copy.columns:
            features['avg_steps'] = df_copy['steps'].rolling(window=3, min_periods=1).mean()
        
        if 'calories' in df_copy.columns:
            features['avg_calories'] = df_copy['calories'].rolling(window=3, min_periods=1).mean()
        
        # Add day of week if date is available
        if 'date' in df_copy.columns:
            features['day_of_week'] = df_copy['date'].dt.dayofweek
        
        # Fill NaN values
        features = features.fillna(features.mean())
        
        target = df_copy['target_load'].values
        
        return features, target
    
    def train(self, df: pd.DataFrame, model_type: str = 'linear') -> Dict:
        """
        Train forecasting model
        
        Args:
            df: Training DataFrame
            model_type: 'linear', 'random_forest', or 'gradient_boost'
            
        Returns:
            Dictionary with training results
        """
        features, target = self.prepare_features(df)
        self.feature_names = features.columns.tolist()
        
        # Scale features
        X_scaled = self.scaler.fit_transform(features)
        
        # Select model
        if model_type == 'linear':
            self.model = LinearRegression()
        elif model_type == 'random_forest':
            self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        elif model_type == 'gradient_boost':
            self.model = GradientBoostingRegressor(n_estimators=100, random_state=42)
        else:
            self.model = LinearRegression()
        
        # Train model
        self.model.fit(X_scaled, target)
        
        # Calculate R-squared
        r_squared = self.model.score(X_scaled, target)
        
        return {
            'model_type': model_type,
            'r_squared': r_squared,
            'features': self.feature_names,
            'status': 'trained'
        }
    
    def predict_next_load(self, df: pd.DataFrame) -> Dict:
        """
        Predict training load for next session
        
        Args:
            df: Historical training data
            
        Returns:
            Dictionary with forecast
        """
        if self.model is None:
            self.train(df)
        
        features, _ = self.prepare_features(df)
        
        # Use last row as basis for prediction
        last_features = features.iloc[-1:].copy()
        X_scaled = self.scaler.transform(last_features)
        
        predicted_load = self.model.predict(X_scaled)[0]
        
        return {
            'predicted_load': float(predicted_load),
            'load_category': LoadForecaster.categorize_load(predicted_load)
        }
    
    def predict_next_n_days(self, df: pd.DataFrame, n_days: int = 7) -> List[Dict]:
        """
        Predict training load for next N days
        
        Args:
            df: Historical training data
            n_days: Number of days to forecast
            
        Returns:
            List of forecasts
        """
        if self.model is None:
            self.train(df)
        
        features, _ = self.prepare_features(df)
        forecasts = []
        
        current_features = features.iloc[-1:].copy()
        
        for day in range(n_days):
            X_scaled = self.scaler.transform(current_features)
            predicted_load = self.model.predict(X_scaled)[0]
            
            forecasts.append({
                'day': day + 1,
                'predicted_load': float(predicted_load),
                'load_category': LoadForecaster.categorize_load(predicted_load)
            })
            
            # Update features for next day (simple approach)
            current_features.iloc[0, 0] = min(current_features.iloc[0, 0] * 0.95, 150)
        
        return forecasts
    
    @staticmethod
    def categorize_load(load_value: float) -> str:
        """
        Categorize load value as Low / Medium / High
        
        Args:
            load_value: Numeric load value
            
        Returns:
            Load category
        """
        if load_value < 800:
            return 'Low'
        elif load_value < 1600:
            return 'Medium'
        else:
            return 'High'
    
    @staticmethod
    def predict_recovery_days(df: pd.DataFrame) -> int:
        """
        Predict recommended recovery days based on training patterns
        
        Args:
            df: Training data
            
        Returns:
            Number of recommended recovery days
        """
        if len(df) < 3:
            return 1
        
        avg_hr = df['heart_rate'].tail(3).mean()
        avg_duration = df['duration'].tail(3).mean()
        
        load_index = (avg_hr - 60) * avg_duration / 100
        
        if load_index > 2000:
            return 2
        elif load_index > 1000:
            return 1
        else:
            return 0
    
    def save_model(self, path: str) -> None:
        """Save trained model to disk"""
        joblib.dump(self.model, path)
    
    def load_model(self, path: str) -> None:
        """Load model from disk"""
        self.model = joblib.load(path)
