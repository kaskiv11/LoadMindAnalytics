"""
Recommendations Module
Generates training recommendations based on analysis and forecasts
"""

import pandas as pd
from typing import List, Dict


class RecommendationEngine:
    """Generates recommendations for training optimization"""
    
    @staticmethod
    def get_load_recommendations(current_load: float, forecasted_load: float) -> Dict:
        """
        Generate load adjustment recommendations
        
        Args:
            current_load: Current training load value
            forecasted_load: Forecasted training load
            
        Returns:
            Dictionary with recommendations
        """
        change_percent = ((forecasted_load - current_load) / current_load * 100) if current_load > 0 else 0
        
        if forecasted_load < current_load * 0.8:
            action = 'Reduce Load'
            reasoning = f"Load is expected to decrease by {abs(change_percent):.1f}%. Consider reducing intensity or duration."
            priority = 'High'
        elif forecasted_load > current_load * 1.2:
            action = 'Increase Load'
            reasoning = f"Load is expected to increase by {change_percent:.1f}%. You're ready for more challenging workouts."
            priority = 'Medium'
        else:
            action = 'Maintain Current Load'
            reasoning = "Load is expected to remain stable. Continue your current training plan."
            priority = 'Low'
        
        return {
            'action': action,
            'reasoning': reasoning,
            'priority': priority,
            'change_percent': change_percent
        }
    
    @staticmethod
    def get_recovery_recommendations(df: pd.DataFrame) -> List[str]:
        """
        Generate recovery recommendations
        
        Args:
            df: Training data
            
        Returns:
            List of recovery recommendations
        """
        recommendations = []
        
        if len(df) < 3:
            return ["Insufficient data for recovery analysis. Keep tracking your workouts."]
        
        # Check recent heart rate
        recent_avg_hr = df['heart_rate'].tail(3).mean()
        
        if recent_avg_hr > 160:
            recommendations.append("Your recent heart rates are very high. Consider adding more recovery days.")
        
        # Check training frequency
        if len(df) >= 7:
            weekly_sessions = len(df.tail(7))
            if weekly_sessions > 6:
                recommendations.append(f"You've had {weekly_sessions} sessions this week. Consider taking a rest day.")
        
        # Check duration trends
        if 'duration' in df.columns:
            avg_duration = df['duration'].tail(3).mean()
            if avg_duration > 90:
                recommendations.append("Your recent workouts are quite long. Mix in some shorter sessions for variety.")
        
        if not recommendations:
            recommendations.append("Your training load appears balanced. Keep up the consistent effort!")
        
        return recommendations
    
    @staticmethod
    def get_intensity_recommendations(intensity_dict: Dict[str, int]) -> List[str]:
        """
        Generate intensity distribution recommendations
        
        Args:
            intensity_dict: Dictionary with intensity counts
            
        Returns:
            List of intensity recommendations
        """
        recommendations = []
        
        total = sum(intensity_dict.values())
        if total == 0:
            return ["Start tracking your workouts to get intensity recommendations."]
        
        high_percent = (intensity_dict.get('high', 0) / total) * 100
        low_percent = (intensity_dict.get('low', 0) / total) * 100
        
        if high_percent > 60:
            recommendations.append("You're doing a lot of high-intensity training. Mix in more moderate-intensity sessions.")
        
        if low_percent > 50:
            recommendations.append("Most of your training is low-intensity. Gradually increase intensity for better gains.")
        
        if 40 <= high_percent <= 60 and 20 <= low_percent <= 40:
            recommendations.append("Your intensity distribution is well-balanced. Excellent training variety!")
        
        return recommendations
    
    @staticmethod
    def get_volume_recommendations(df: pd.DataFrame) -> List[str]:
        """
        Generate volume-based recommendations
        
        Args:
            df: Training data
            
        Returns:
            List of volume recommendations
        """
        recommendations = []
        
        if 'steps' in df.columns:
            avg_daily_steps = df.groupby(df['date'].dt.date)['steps'].sum().mean()
            
            if avg_daily_steps < 5000:
                recommendations.append("Consider aiming for at least 5,000 steps daily for basic activity.")
            elif avg_daily_steps < 10000:
                recommendations.append("Great! You're averaging 5,000-10,000 steps. Try to increase to 10,000.");
            else:
                recommendations.append("Excellent step count! You're maintaining very good daily activity.")
        
        if 'duration' in df.columns:
            avg_duration = df.groupby(df['date'].dt.date)['duration'].sum().mean()
            
            if avg_duration < 30:
                recommendations.append("Aim for at least 30 minutes of daily activity.")
            elif avg_duration < 60:
                recommendations.append("Good! You're averaging 30-60 minutes. Try to reach 60 minutes for optimal health.")
            else:
                recommendations.append("Excellent! You're maintaining 60+ minutes of daily activity.")
        
        return recommendations
    
    @staticmethod
    def generate_ultimate_recommendation(analysis: Dict, forecast: Dict, recovery_days: int) -> str:
        """
        Generate one comprehensive recommendation
        
        Args:
            analysis: Results from analysis module
            forecast: Results from forecasting module
            recovery_days: Recommended recovery days
            
        Returns:
            Single comprehensive recommendation text
        """
        load_rec = RecommendationEngine.get_load_recommendations(
            analysis['training_load'],
            forecast.get('predicted_load', analysis['training_load'])
        )
        
        base_rec = f"{load_rec['action']}: {load_rec['reasoning']}"
        
        if recovery_days > 0:
            base_rec += f" Plan {recovery_days} recovery day(s) in the next week."
        
        return base_rec
    
    @staticmethod
    def get_all_recommendations(df: pd.DataFrame, analysis: Dict) -> Dict[str, List[str]]:
        """
        Get all types of recommendations
        
        Args:
            df: Training data
            analysis: Analysis results
            
        Returns:
            Dictionary with all recommendations
        """
        return {
            'recovery': RecommendationEngine.get_recovery_recommendations(df),
            'intensity': RecommendationEngine.get_intensity_recommendations(analysis.get('intensity_distribution', {})),
            'volume': RecommendationEngine.get_volume_recommendations(df)
        }
