"""
Visualization Module
Creates charts and graphs for training data analysis
"""

import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List


class DataVisualizer:
    """Creates visualizations for training data"""
    
    @staticmethod
    def plot_heart_rate_over_time(df: pd.DataFrame) -> go.Figure:
        """
        Plot heart rate over time
        
        Args:
            df: DataFrame with 'date' and 'heart_rate' columns
            
        Returns:
            Plotly figure
        """
        if 'date' not in df.columns or 'heart_rate' not in df.columns:
            return None
        
        fig = px.line(df, x='date', y='heart_rate',
                     title='Heart Rate Over Time',
                     labels={'date': 'Date', 'heart_rate': 'Heart Rate (bpm)'},
                     markers=True)
        
        fig.update_layout(
            hovermode='x unified',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def plot_duration_by_date(df: pd.DataFrame) -> go.Figure:
        """
        Plot training duration by date
        
        Args:
            df: DataFrame with 'date' and 'duration' columns
            
        Returns:
            Plotly figure
        """
        if 'date' not in df.columns or 'duration' not in df.columns:
            return None
        
        daily_duration = df.groupby(df['date'].dt.date)['duration'].sum().reset_index()
        daily_duration.columns = ['date', 'duration']
        
        fig = px.bar(daily_duration, x='date', y='duration',
                    title='Daily Training Duration',
                    labels={'date': 'Date', 'duration': 'Duration (minutes)'},
                    color='duration',
                    color_continuous_scale='Viridis')
        
        fig.update_layout(
            hovermode='x unified',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def plot_steps_distance(df: pd.DataFrame) -> go.Figure:
        """
        Plot steps and distance over time
        
        Args:
            df: DataFrame with 'date', 'steps', and optional 'distance' columns
            
        Returns:
            Plotly figure
        """
        if 'date' not in df.columns or 'steps' not in df.columns:
            return None
        
        daily_steps = df.groupby(df['date'].dt.date)['steps'].sum().reset_index()
        daily_steps.columns = ['date', 'steps']
        
        fig = px.bar(daily_steps, x='date', y='steps',
                    title='Daily Steps',
                    labels={'date': 'Date', 'steps': 'Steps'},
                    color='steps',
                    color_continuous_scale='Turbo')
        
        fig.update_layout(
            hovermode='x unified',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def plot_calories_burned(df: pd.DataFrame) -> go.Figure:
        """
        Plot calories burned over time
        
        Args:
            df: DataFrame with 'date' and 'calories' columns
            
        Returns:
            Plotly figure
        """
        if 'date' not in df.columns or 'calories' not in df.columns:
            return None
        
        daily_calories = df.groupby(df['date'].dt.date)['calories'].sum().reset_index()
        daily_calories.columns = ['date', 'calories']
        
        fig = px.bar(daily_calories, x='date', y='calories',
                    title='Daily Calories Burned',
                    labels={'date': 'Date', 'calories': 'Calories (kcal)'},
                    color='calories',
                    color_continuous_scale='Plasma')
        
        fig.update_layout(
            hovermode='x unified',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def plot_intensity_distribution(intensity_dict: Dict[str, int]) -> go.Figure:
        """
        Plot training intensity distribution as pie chart
        
        Args:
            intensity_dict: Dictionary with 'low', 'medium', 'high' keys
            
        Returns:
            Plotly figure
        """
        labels = list(intensity_dict.keys())
        values = list(intensity_dict.values())
        colors = ['#2ECC71', '#F39C12', '#E74C3C']  # Green, Orange, Red
        
        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            marker=dict(colors=colors)
        )])
        
        fig.update_layout(
            title='Training Intensity Distribution',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def plot_weekly_comparison(df: pd.DataFrame) -> go.Figure:
        """
        Plot weekly training statistics
        
        Args:
            df: DataFrame with weekly statistics
            
        Returns:
            Plotly figure
        """
        if 'week' not in df.columns:
            return None
        
        fig = px.bar(df, x='week', y=['total_duration', 'avg_heart_rate'],
                    title='Weekly Training Statistics',
                    labels={'week': 'Week', 'value': 'Value'},
                    barmode='group')
        
        fig.update_layout(
            hovermode='x unified',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def plot_correlation_heatmap(df: pd.DataFrame) -> go.Figure:
        """
        Plot correlation heatmap of numeric columns
        
        Args:
            df: DataFrame with numeric columns
            
        Returns:
            Plotly figure
        """
        numeric_df = df.select_dtypes(include=['number'])
        
        if len(numeric_df.columns) < 2:
            return None
        
        correlation = numeric_df.corr()
        
        fig = go.Figure(data=go.Heatmap(
            z=correlation.values,
            x=correlation.columns,
            y=correlation.columns,
            colorscale='RdBu',
            zmid=0
        ))
        
        fig.update_layout(
            title='Metrics Correlation Heatmap',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def plot_load_distribution(df: pd.DataFrame) -> go.Figure:
        """
        Plot training load distribution as histogram
        
        Args:
            df: DataFrame with 'duration' and 'heart_rate' columns
            
        Returns:
            Plotly figure
        """
        if 'duration' not in df.columns or 'heart_rate' not in df.columns:
            return None
        
        resting_hr = 60
        df_copy = df.copy()
        df_copy['load'] = (df_copy['heart_rate'] - resting_hr) * df_copy['duration']
        
        fig = px.histogram(df_copy, x='load',
                          title='Training Load Distribution',
                          labels={'load': 'Training Load'},
                          nbins=30,
                          color_discrete_sequence=['#3498DB'])
        
        fig.update_layout(
            hovermode='x unified',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def create_dashboard(analysis_results: Dict) -> Dict[str, str]:
        """
        Build summary metric values for a dashboard renderer.
        
        Args:
            analysis_results: Dictionary with analysis results

        Returns:
            Dictionary of formatted metric values
        """
        return {
            "total_sessions": str(analysis_results.get("sessions", 0)),
            "avg_heart_rate": f"{analysis_results.get('heart_rate', {}).get('avg', 0):.1f} bpm",
            "total_duration": f"{analysis_results.get('total_duration', 0):.0f} min",
            "total_steps": f"{analysis_results.get('steps', {}).get('total', 0):,}",
        }
