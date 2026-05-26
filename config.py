# Configuration settings for LoadMindAnalytics
import os

# Database configuration
DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'loadmind_analytics.db')
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

# Supported file formats
SUPPORTED_FORMATS = ['csv', 'xlsx', 'json']

# Required fields in data
REQUIRED_FIELDS = ['date', 'heart_rate', 'duration', 'steps']

# Optional fields
OPTIONAL_FIELDS = [
    'calories',
    'distance',
    'sleep',
    'sleep_quality',
    'sleep_rem',
    'sleep_deep',
    'recovery_score',
    'hrv',
    'resting_heart_rate',
    'max_heart_rate',
    'pace',
    'intensity',
    'activity_type'
]

# Thresholds for anomaly detection
ANOMALY_THRESHOLDS = {
    'heart_rate_min': 30,
    'heart_rate_max': 220,
    'duration_max': 480,  # 8 hours
    'steps_max': 100000,
    'calories_max': 5000
}

# Load classification thresholds
LOAD_THRESHOLDS = {
    'low': 40,
    'medium': 75,
    'high': 100
}

# App configuration
APP_TITLE = "LoadMind Analytics"
APP_LAYOUT = "wide"
PAGE_ICON = "💪"
