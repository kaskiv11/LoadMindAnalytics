"""
Analysis Module
Calculates training activity indicators and statistics
"""

import pandas as pd
import numpy as np
from typing import Dict, List
from datetime import timedelta


class TrainingAnalyzer:
    """Analyzes training activity metrics"""

    @staticmethod
    def _safe_mean(df: pd.DataFrame, column: str) -> float:
        """Return mean for column or 0.0 when unavailable."""
        if column in df.columns:
            return float(df[column].mean())
        return 0.0

    @staticmethod
    def _safe_max(df: pd.DataFrame, column: str) -> float:
        """Return max for column or 0.0 when unavailable."""
        if column in df.columns:
            return float(df[column].max())
        return 0.0

    @staticmethod
    def _safe_sum(df: pd.DataFrame, column: str) -> float:
        """Return sum for column or 0.0 when unavailable."""
        if column in df.columns:
            return float(df[column].sum())
        return 0.0
    
    @staticmethod
    def calculate_avg_heart_rate(df: pd.DataFrame) -> float:
        """Calculate average heart rate"""
        if 'heart_rate' in df.columns:
            return df['heart_rate'].mean()
        return 0.0
    
    @staticmethod
    def calculate_max_heart_rate(df: pd.DataFrame) -> float:
        """Calculate maximum heart rate"""
        if 'heart_rate' in df.columns:
            return df['heart_rate'].max()
        return 0.0
    
    @staticmethod
    def calculate_min_heart_rate(df: pd.DataFrame) -> float:
        """Calculate minimum heart rate"""
        if 'heart_rate' in df.columns:
            return df['heart_rate'].min()
        return 0.0
    
    @staticmethod
    def calculate_total_duration(df: pd.DataFrame) -> float:
        """Calculate total training duration in minutes"""
        if 'duration' in df.columns:
            return df['duration'].sum()
        return 0.0
    
    @staticmethod
    def calculate_avg_duration(df: pd.DataFrame) -> float:
        """Calculate average training duration"""
        if 'duration' in df.columns:
            return df['duration'].mean()
        return 0.0
    
    @staticmethod
    def calculate_session_count(df: pd.DataFrame) -> int:
        """Calculate number of training sessions"""
        return len(df)
    
    @staticmethod
    def calculate_total_steps(df: pd.DataFrame) -> int:
        """Calculate total steps"""
        if 'steps' in df.columns:
            return int(df['steps'].sum())
        return 0
    
    @staticmethod
    def calculate_avg_steps(df: pd.DataFrame) -> float:
        """Calculate average steps per session"""
        if 'steps' in df.columns:
            return df['steps'].mean()
        return 0.0
    
    @staticmethod
    def calculate_total_distance(df: pd.DataFrame) -> float:
        """Calculate total distance in km"""
        if 'distance' in df.columns:
            return df['distance'].sum()
        return 0.0
    
    @staticmethod
    def calculate_avg_distance(df: pd.DataFrame) -> float:
        """Calculate average distance"""
        if 'distance' in df.columns:
            return df['distance'].mean()
        return 0.0
    
    @staticmethod
    def calculate_total_calories(df: pd.DataFrame) -> float:
        """Calculate total calories burned"""
        if 'calories' in df.columns:
            return df['calories'].sum()
        return 0.0
    
    @staticmethod
    def calculate_avg_calories(df: pd.DataFrame) -> float:
        """Calculate average calories per session"""
        if 'calories' in df.columns:
            return df['calories'].mean()
        return 0.0
    
    @staticmethod
    def calculate_training_load(df: pd.DataFrame) -> float:
        """
        Calculate normalized training load score.
        Uses session-level HR reserve model and returns average load per session
        to keep values comparable across datasets of different lengths.
        """
        if 'heart_rate' not in df.columns or 'duration' not in df.columns:
            return 0.0

        session = df[['heart_rate', 'duration']].copy()
        session['heart_rate'] = pd.to_numeric(session['heart_rate'], errors='coerce')
        session['duration'] = pd.to_numeric(session['duration'], errors='coerce')
        session = session.dropna()
        if session.empty:
            return 0.0

        if 'resting_heart_rate' in df.columns:
            resting_hr = float(pd.to_numeric(df['resting_heart_rate'], errors='coerce').dropna().mean())
            if np.isnan(resting_hr):
                resting_hr = 60.0
        else:
            resting_hr = 60.0

        hr_max = 190.0
        reserve = max(1.0, hr_max - resting_hr)
        intensity_factor = ((session['heart_rate'] - resting_hr) / reserve).clip(lower=0.0, upper=1.5)
        session_load = intensity_factor * session['duration']

        return float(session_load.mean())

    @staticmethod
    def calculate_daily_training_load(df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate daily training load.
        Formula: ((avg_hr - resting_hr) / (hr_max - resting_hr)) * total_duration_per_day.
        """
        if 'date' not in df.columns or 'heart_rate' not in df.columns or 'duration' not in df.columns:
            return pd.DataFrame()

        daily = df.copy()
        if not pd.api.types.is_datetime64_any_dtype(daily['date']):
            daily['date'] = pd.to_datetime(daily['date'])

        by_day = daily.groupby(daily['date'].dt.date).agg({
            'heart_rate': 'mean',
            'duration': 'sum'
        }).reset_index()
        resting_hr = 60.0
        if 'resting_heart_rate' in daily.columns:
            candidate = pd.to_numeric(daily['resting_heart_rate'], errors='coerce').dropna().mean()
            if pd.notna(candidate):
                resting_hr = float(candidate)

        hr_max = 190.0
        reserve = max(1.0, hr_max - resting_hr)
        by_day['training_load'] = ((by_day['heart_rate'] - resting_hr) / reserve).clip(lower=0.0, upper=1.5) * by_day['duration']
        by_day.columns = ['date', 'avg_heart_rate', 'total_duration', 'training_load']
        return by_day

    @staticmethod
    def calculate_trends(df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
        """
        Compare recent 3-day average to recent 7-day average for key metrics.
        """
        if 'date' not in df.columns:
            return {}

        trends = {}
        df_copy = df.copy()
        if not pd.api.types.is_datetime64_any_dtype(df_copy['date']):
            df_copy['date'] = pd.to_datetime(df_copy['date'])
        df_copy = df_copy.sort_values('date')

        metric_columns = ['heart_rate', 'duration', 'steps', 'distance', 'training_load']

        if 'training_load' not in df_copy.columns and {'heart_rate', 'duration'}.issubset(df_copy.columns):
            resting_hr = 60.0
            if 'resting_heart_rate' in df_copy.columns:
                candidate = pd.to_numeric(df_copy['resting_heart_rate'], errors='coerce').dropna().mean()
                if pd.notna(candidate):
                    resting_hr = float(candidate)

            hr_max = 190.0
            reserve = max(1.0, hr_max - resting_hr)
            df_copy['training_load'] = ((df_copy['heart_rate'] - resting_hr) / reserve).clip(lower=0.0, upper=1.5) * df_copy['duration']

        for metric in metric_columns:
            if metric not in df_copy.columns:
                continue

            recent_3 = float(df_copy[metric].tail(3).mean()) if len(df_copy) >= 3 else 0.0
            recent_7 = float(df_copy[metric].tail(7).mean()) if len(df_copy) >= 7 else 0.0
            direction = 'stable'
            if recent_7 > 0:
                ratio = recent_3 / recent_7
                if ratio > 1.05:
                    direction = 'up'
                elif ratio < 0.95:
                    direction = 'down'

            trends[metric] = {
                'avg_3d': recent_3,
                'avg_7d': recent_7,
                'direction': direction
            }

        return trends

    @staticmethod
    def get_indicator_coverage(df: pd.DataFrame) -> Dict[str, Dict[str, List[str]]]:
        """
        Return grouped indicator coverage to show what the system sees in uploaded data.
        """
        columns = set(df.columns)

        def _present(names: List[str]) -> List[str]:
            return [name for name in names if name in columns]

        def _missing(names: List[str]) -> List[str]:
            return [name for name in names if name not in columns]

        groups = {
            'physiological': ['heart_rate', 'resting_heart_rate', 'max_heart_rate', 'hrv'],
            'activity': ['steps', 'distance', 'duration', 'workout_count', 'calories', 'activity_type'],
            'recovery': ['sleep', 'sleep_quality', 'sleep_rem', 'sleep_deep', 'recovery_score'],
            'derived': ['training_load', 'intensity']
        }

        return {
            group: {
                'present': _present(fields),
                'missing': _missing(fields)
            }
            for group, fields in groups.items()
        }

    @staticmethod
    def get_recovery_metrics(df: pd.DataFrame) -> Dict[str, float]:
        """
        Build recovery/readiness metrics from sleep and cardio recovery signals.
        """
        metrics = {
            'sleep_duration_avg': TrainingAnalyzer._safe_mean(df, 'sleep'),
            'sleep_quality_avg': TrainingAnalyzer._safe_mean(df, 'sleep_quality'),
            'hrv_avg': TrainingAnalyzer._safe_mean(df, 'hrv'),
            'resting_hr_avg': TrainingAnalyzer._safe_mean(df, 'resting_heart_rate')
        }

        score_components = []
        if metrics['sleep_duration_avg'] > 0:
            score_components.append(min(metrics['sleep_duration_avg'] / 8.0, 1.0) * 100)
        if metrics['sleep_quality_avg'] > 0:
            score_components.append(min(metrics['sleep_quality_avg'] / 100.0, 1.0) * 100)
        if metrics['hrv_avg'] > 0:
            score_components.append(min(metrics['hrv_avg'] / 70.0, 1.0) * 100)
        if metrics['resting_hr_avg'] > 0:
            score_components.append(max(0.0, min((80.0 - metrics['resting_hr_avg']) / 25.0, 1.0)) * 100)

        metrics['readiness_score'] = float(np.mean(score_components)) if score_components else 0.0
        return metrics
    
    @staticmethod
    def calculate_intensity_distribution(df: pd.DataFrame) -> Dict[str, int]:
        """
        Calculate distribution of training intensities
        Low: <120 bpm, Medium: 120-155 bpm, High: >155 bpm
        """
        if 'heart_rate' not in df.columns:
            return {}
        
        low = len(df[df['heart_rate'] < 120])
        medium = len(df[(df['heart_rate'] >= 120) & (df['heart_rate'] <= 155)])
        high = len(df[df['heart_rate'] > 155])
        
        return {
            'low': low,
            'medium': medium,
            'high': high
        }
    
    @staticmethod
    def get_full_analysis(df: pd.DataFrame, period_name: str = "Period") -> Dict:
        """
        Generate comprehensive analysis report
        
        Args:
            df: Input DataFrame
            period_name: Name of the analysis period
            
        Returns:
            Dictionary with complete analysis
        """
        analysis = {
            'period': period_name,
            'sessions': TrainingAnalyzer.calculate_session_count(df),
            'total_duration': TrainingAnalyzer.calculate_total_duration(df),
            'avg_duration': TrainingAnalyzer.calculate_avg_duration(df),
            'heart_rate': {
                'avg': TrainingAnalyzer.calculate_avg_heart_rate(df),
                'max': TrainingAnalyzer.calculate_max_heart_rate(df),
                'min': TrainingAnalyzer.calculate_min_heart_rate(df),
                'resting_avg': TrainingAnalyzer._safe_mean(df, 'resting_heart_rate'),
                'hrv_avg': TrainingAnalyzer._safe_mean(df, 'hrv')
            },
            'steps': {
                'total': TrainingAnalyzer.calculate_total_steps(df),
                'avg': TrainingAnalyzer.calculate_avg_steps(df)
            },
            'distance': {
                'total': TrainingAnalyzer.calculate_total_distance(df),
                'avg': TrainingAnalyzer.calculate_avg_distance(df)
            },
            'calories': {
                'total': TrainingAnalyzer.calculate_total_calories(df),
                'avg': TrainingAnalyzer.calculate_avg_calories(df)
            },
            'sleep': {
                'avg_duration': TrainingAnalyzer._safe_mean(df, 'sleep'),
                'avg_quality': TrainingAnalyzer._safe_mean(df, 'sleep_quality'),
                'deep_avg': TrainingAnalyzer._safe_mean(df, 'sleep_deep'),
                'rem_avg': TrainingAnalyzer._safe_mean(df, 'sleep_rem')
            },
            'training_load': TrainingAnalyzer.calculate_training_load(df),
            'daily_training_load': TrainingAnalyzer.calculate_daily_training_load(df).to_dict('records'),
            'intensity_distribution': TrainingAnalyzer.calculate_intensity_distribution(df),
            'trends': TrainingAnalyzer.calculate_trends(df),
            'recovery': TrainingAnalyzer.get_recovery_metrics(df),
            'indicator_coverage': TrainingAnalyzer.get_indicator_coverage(df),
            'minimum_required_for_core_forecast': {
                'required': ['heart_rate', 'duration', 'steps_or_distance'],
                'has_heart_rate': 'heart_rate' in df.columns,
                'has_duration': 'duration' in df.columns,
                'has_steps_or_distance': 'steps' in df.columns or 'distance' in df.columns
            }
        }
        
        return analysis
    
    @staticmethod
    def get_daily_statistics(df: pd.DataFrame) -> pd.DataFrame:
        """
        Get daily aggregated statistics
        
        Args:
            df: Input DataFrame (must have 'date' column)
            
        Returns:
            DataFrame with daily statistics
        """
        if 'date' not in df.columns:
            return pd.DataFrame()
        
        daily_stats = df.groupby(df['date'].dt.date).agg({
            'duration': 'sum',
            'heart_rate': 'mean',
            'steps': 'sum',
            'distance': 'sum' if 'distance' in df.columns else lambda x: 0,
            'calories': 'sum' if 'calories' in df.columns else lambda x: 0
        }).reset_index()
        
        daily_stats.columns = ['date', 'total_duration', 'avg_heart_rate', 'total_steps', 'total_distance', 'total_calories']
        
        return daily_stats
    
    @staticmethod
    def get_weekly_statistics(df: pd.DataFrame) -> pd.DataFrame:
        """
        Get weekly aggregated statistics
        
        Args:
            df: Input DataFrame (must have 'date' column)
            
        Returns:
            DataFrame with weekly statistics
        """
        if 'date' not in df.columns:
            return pd.DataFrame()
        
        df_copy = df.copy()
        df_copy['week'] = df_copy['date'].dt.isocalendar().week
        df_copy['year'] = df_copy['date'].dt.isocalendar().year
        
        weekly_stats = df_copy.groupby(['year', 'week']).agg({
            'duration': 'sum',
            'heart_rate': 'mean',
            'steps': 'sum',
            'distance': 'sum' if 'distance' in df_copy.columns else lambda x: 0,
            'calories': 'sum' if 'calories' in df_copy.columns else lambda x: 0
        }).reset_index()
        
        weekly_stats.columns = ['year', 'week', 'total_duration', 'avg_heart_rate', 'total_steps', 'total_distance', 'total_calories']
        
        return weekly_stats
