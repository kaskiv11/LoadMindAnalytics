"""
Data Processing Module
Handles data cleaning, validation, and preprocessing
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Tuple, Dict, List
from config import ANOMALY_THRESHOLDS, REQUIRED_FIELDS


class DataProcessor:
    """Handles data cleaning and processing"""
    
    @staticmethod
    def validate_structure(df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate that required fields exist in dataset
        
        Args:
            df: Input DataFrame
            
        Returns:
            Tuple of (is_valid, missing_fields)
        """
        df_columns = [col.lower().strip() for col in df.columns]
        missing_fields = []
        
        for field in REQUIRED_FIELDS:
            if field.lower() not in df_columns:
                missing_fields.append(field)
        
        is_valid = len(missing_fields) == 0
        return is_valid, missing_fields
    
    @staticmethod
    def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
        """
        Normalize column names to lowercase
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with normalized column names
        """
        df.columns = [col.lower().strip() for col in df.columns]
        return df
    
    @staticmethod
    def handle_missing_values(df: pd.DataFrame, strategy: str = 'mean') -> pd.DataFrame:
        """
        Handle missing values in dataset
        
        Args:
            df: Input DataFrame
            strategy: 'mean', 'median', 'forward_fill', or 'drop'
            
        Returns:
            DataFrame with missing values handled
        """
        df = df.copy()
        
        if strategy == 'drop':
            df = df.dropna()
        elif strategy == 'mean':
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
        elif strategy == 'median':
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
        elif strategy == 'forward_fill':
            df = df.fillna(method='ffill').fillna(method='bfill')
        
        return df
    
    @staticmethod
    def remove_duplicates(df: pd.DataFrame, subset: List[str] = None) -> pd.DataFrame:
        """
        Remove duplicate rows
        
        Args:
            df: Input DataFrame
            subset: Columns to consider for duplicates
            
        Returns:
            DataFrame without duplicates
        """
        original_count = len(df)
        df = df.drop_duplicates(subset=subset)
        removed_count = original_count - len(df)
        
        return df
    
    @staticmethod
    def remove_anomalies(df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove anomalous values based on thresholds
        
        Args:
            df: Input DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        df = df.copy()
        
        for col, (min_val, max_val) in {
            'heart_rate': (ANOMALY_THRESHOLDS['heart_rate_min'], ANOMALY_THRESHOLDS['heart_rate_max']),
            'duration': (0, ANOMALY_THRESHOLDS['duration_max']),
            'steps': (0, ANOMALY_THRESHOLDS['steps_max']),
            'calories': (0, ANOMALY_THRESHOLDS['calories_max'])
        }.items():
            if col in df.columns:
                df = df[(df[col] >= min_val) & (df[col] <= max_val)]
        
        return df
    
    @staticmethod
    def convert_date_format(df: pd.DataFrame, date_column: str = 'date') -> pd.DataFrame:
        """
        Convert date column to datetime format
        
        Args:
            df: Input DataFrame
            date_column: Name of date column
            
        Returns:
            DataFrame with converted date
        """
        df = df.copy()
        
        if date_column in df.columns:
            df[date_column] = pd.to_datetime(df[date_column])
        
        return df
    
    @staticmethod
    def get_data_statistics(df: pd.DataFrame) -> Dict:
        """
        Get basic statistics about the dataset
        
        Args:
            df: Input DataFrame
            
        Returns:
            Dictionary with statistics
        """
        return {
            'total_records': len(df),
            'total_columns': len(df.columns),
            'missing_values': df.isnull().sum().to_dict(),
            'date_range': {
                'start': df['date'].min() if 'date' in df.columns else None,
                'end': df['date'].max() if 'date' in df.columns else None
            },
            'numeric_summary': df.describe().to_dict()
        }
    
    @staticmethod
    def clean_data(df: pd.DataFrame, remove_duplicates_flag: bool = True,
                  handle_missing: str = 'mean', remove_anomalies_flag: bool = True) -> pd.DataFrame:
        """
        Full data cleaning pipeline
        
        Args:
            df: Input DataFrame
            remove_duplicates_flag: Whether to remove duplicates
            handle_missing: Strategy for missing values
            remove_anomalies_flag: Whether to remove anomalies
            
        Returns:
            Cleaned DataFrame
        """
        df = DataProcessor.normalize_columns(df)
        df = DataProcessor.convert_date_format(df)
        
        if remove_duplicates_flag:
            df = DataProcessor.remove_duplicates(df)
        
        df = DataProcessor.handle_missing_values(df, strategy=handle_missing)
        
        if remove_anomalies_flag:
            df = DataProcessor.remove_anomalies(df)
        
        return df
