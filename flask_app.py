"""
LoadMind Analytics - Flask Backend API
RESTful API for training load prediction and optimization
"""

from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
import pandas as pd
import os
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
import json
import numpy as np
import re

# Import modules
from modules.data_import import DataImporter
from modules.data_processing import DataProcessor
from modules.analysis import TrainingAnalyzer
from modules.forecasting import LoadForecaster
from modules.recommendations import RecommendationEngine
from modules.storage import DataStorage
from config import DB_PATH


# Helper function to convert numpy/pandas types to Python native types
def convert_to_python_types(obj):
    """Recursively convert numpy and pandas types to native Python types"""
    # Handle None and NaN values first
    if obj is None:
        return None
    if isinstance(obj, float) and np.isnan(obj):
        return None
    
    if isinstance(obj, dict):
        return {key: convert_to_python_types(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_to_python_types(item) for item in obj]
    elif isinstance(obj, (np.integer, np.int64, np.int32, np.int16, np.int8)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32)):
        return float(obj)
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif isinstance(obj, np.generic):
        return obj.item()
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (pd.Timestamp, np.datetime64)):
        return str(obj)
    elif isinstance(obj, (datetime, date)):
        return obj.isoformat()
    else:
        return obj


# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)
app.config['SECRET_KEY'] = os.environ.get('LOADMIND_SECRET_KEY', 'loadmind-dev-secret-change-me')

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'json', 'xls'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Initialize services
storage = DataStorage()
forecaster = LoadForecaster()

# Store loaded data in memory per authenticated user
user_session_data = {}


def _log_activity(action: str, target_user_id: int = None, details=None, actor_user_id: int = None):
    """Store a best-effort activity log entry."""
    try:
        storage.log_activity(actor_user_id if actor_user_id is not None else _current_user_id(), action, target_user_id=target_user_id, details=details)
    except Exception:
        pass


def _current_user_id():
    """Return current authenticated user id from session."""
    return session.get('user_id')


def _require_auth():
    """Require authenticated user and return user id or JSON response."""
    user_id = _current_user_id()
    if not user_id:
        return None, (jsonify({'error': 'Authentication required'}), 401)

    user = storage.get_user_by_id(user_id)
    if not user:
        session.pop('user_id', None)
        return None, (jsonify({'error': 'Authentication required'}), 401)

    if not bool(user.get('is_active', 1)):
        session.pop('user_id', None)
        return None, (jsonify({'error': 'Account is blocked'}), 403)

    return user_id, None


def _require_admin():
    """Require an authenticated admin user."""
    user_id, error_response = _require_auth()
    if error_response:
        return None, error_response

    user = storage.get_user_by_id(user_id)
    if not user or user.get('role') != 'admin':
        return None, (jsonify({'error': 'Admin access required'}), 403)

    return user_id, None


def _get_user_state(user_id: int):
    """Get in-memory state bucket for a specific user."""
    if user_id not in user_session_data:
        user_session_data[user_id] = {
            'df': None,
            'analysis': None,
            'forecast': None,
        }
    return user_session_data[user_id]


def _ensure_user_state_with_data(user_id: int):
    """Ensure in-memory user state has a DataFrame, restoring from storage when needed."""
    user_state = _get_user_state(user_id)
    if user_state.get('df') is not None and not user_state['df'].empty:
        return user_state

    persisted_df = storage.get_stored_data(days=3650, user_id=user_id)
    if persisted_df is None or persisted_df.empty:
        return user_state

    persisted_df = persisted_df.drop(columns=['id', 'user_id', 'created_at', 'updated_at'], errors='ignore')
    persisted_df = DataProcessor.clean_data(
        persisted_df,
        remove_duplicates_flag=False,
        handle_missing='mean',
        remove_anomalies_flag=False,
    )

    user_state['df'] = persisted_df
    user_state['analysis'] = None
    user_state['forecast'] = None
    return user_state


def _to_float(value):
    """Convert value to float or return None when not possible."""
    try:
        if value is None or value == '':
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _build_profile_effect(user: dict) -> dict:
    """Build profile-based load and recovery adjustment factors."""
    if not user:
        return {
            'forecast_factor': 1.0,
            'recovery_day_delta': 0,
            'risk_flags': [],
            'has_profile_data': False,
            'profile_risk_index': 0,
        }

    factor = 1.0
    recovery_day_delta = 0
    flags = []

    height_cm = _to_float(user.get('height_cm'))
    weight_kg = _to_float(user.get('weight_kg'))
    systolic = _to_float(user.get('blood_pressure_systolic'))
    diastolic = _to_float(user.get('blood_pressure_diastolic'))
    resting_hr = _to_float(user.get('resting_heart_rate'))
    hrv_baseline = _to_float(user.get('hrv_baseline'))

    bmi = None
    if height_cm and weight_kg and height_cm > 0:
        bmi = weight_kg / ((height_cm / 100) ** 2)
        if bmi >= 30:
            factor *= 0.92
            recovery_day_delta += 1
            flags.append('high_bmi')
        elif bmi >= 25:
            factor *= 0.96
            flags.append('elevated_bmi')

    if systolic and diastolic and (systolic >= 140 or diastolic >= 90):
        factor *= 0.9
        recovery_day_delta += 1
        flags.append('high_blood_pressure')

    if resting_hr and resting_hr >= 75:
        factor *= 0.94
        recovery_day_delta += 1
        flags.append('high_resting_hr')

    if hrv_baseline and hrv_baseline >= 60 and resting_hr and resting_hr <= 60:
        factor *= 1.04
        flags.append('good_recovery_profile')

    # Build a continuous profile risk index to avoid always neutral (0%) display
    # when profile data exists but hard thresholds are not crossed.
    risk_index = 0.0

    if bmi is not None:
        risk_index += min(22.0, abs(bmi - 22.0) * 2.1)

    if systolic is not None:
        risk_index += max(0.0, min(18.0, (systolic - 120.0) * 0.45))

    if diastolic is not None:
        risk_index += max(0.0, min(16.0, (diastolic - 80.0) * 0.55))

    if resting_hr is not None:
        risk_index += max(0.0, min(22.0, (resting_hr - 58.0) * 0.9))

    if hrv_baseline is not None:
        risk_index += max(0.0, min(16.0, (40.0 - hrv_baseline) * 0.8))
        risk_index -= max(0.0, min(10.0, (hrv_baseline - 58.0) * 0.35))

    risk_index = max(0.0, min(100.0, risk_index))

    if risk_index > 0:
        factor *= max(0.88, min(1.08, 1.0 - (risk_index / 520.0)))

    if risk_index >= 46:
        recovery_day_delta = max(recovery_day_delta, 2)
    elif risk_index >= 26:
        recovery_day_delta = max(recovery_day_delta, 1)

    factor = max(0.8, min(1.1, factor))

    # Distinguish neutral profile effect from genuinely missing profile metrics.
    has_profile_data = any(
        value is not None and value > 0
        for value in [height_cm, weight_kg, systolic, diastolic, resting_hr, hrv_baseline]
    )

    return {
        'forecast_factor': factor,
        'recovery_day_delta': recovery_day_delta,
        'risk_flags': flags,
        'has_profile_data': has_profile_data,
        'profile_risk_index': int(round(risk_index)) if has_profile_data else 0,
    }


def _build_profile_recommendations(user: dict) -> list:
    """Generate profile-aware recommendations."""
    if not user:
        return []

    recommendations = []
    height_cm = _to_float(user.get('height_cm'))
    weight_kg = _to_float(user.get('weight_kg'))
    systolic = _to_float(user.get('blood_pressure_systolic'))
    diastolic = _to_float(user.get('blood_pressure_diastolic'))
    resting_hr = _to_float(user.get('resting_heart_rate'))
    hrv_baseline = _to_float(user.get('hrv_baseline'))

    if height_cm and weight_kg and height_cm > 0:
        bmi = weight_kg / ((height_cm / 100) ** 2)
        if bmi >= 30:
            recommendations.append('BMI indicates higher risk. Prioritize moderate intensity and daily mobility work.')
        elif bmi < 18.5:
            recommendations.append('BMI is low. Keep intensity moderate and monitor fatigue and recovery closely.')

    if systolic and diastolic and (systolic >= 140 or diastolic >= 90):
        recommendations.append('Blood pressure is elevated. Prefer low-to-moderate sessions and add recovery days.')

    if resting_hr and resting_hr >= 75:
        recommendations.append('Resting heart rate is elevated. Reduce load peaks for 2-3 sessions and focus on easy aerobic work.')

    if hrv_baseline and hrv_baseline < 35:
        recommendations.append('Baseline HRV is low. Increase sleep quality and reduce high-intensity frequency this week.')

    return recommendations


def _build_personal_recommendations(analysis: dict, profile: dict, profile_effect: dict, recovery_days: int, outlook: dict = None) -> list:
    """Build additional user-specific recommendations from profile, trends, and forecast outlook."""
    recommendations = []
    recovery = analysis.get('recovery') or {}
    trends = analysis.get('trends') or {}
    intensity = analysis.get('intensity_distribution') or {}

    readiness_score = float(recovery.get('readiness_score') or 0.0)
    high_intensity_share = 0.0
    intensity_total = sum(intensity.values()) if intensity else 0
    if intensity_total > 0:
        high_intensity_share = (float(intensity.get('high', 0)) / float(intensity_total)) * 100.0

    has_profile_data = bool(profile_effect.get('has_profile_data'))
    if not has_profile_data:
        recommendations.append('Complete your profile (weight, blood pressure, resting HR) to unlock more precise personal recommendations.')

    if readiness_score > 0 and readiness_score < 45:
        recommendations.append(f'Your readiness is low ({int(round(readiness_score))}%). Keep the next 24h low-intensity and prioritize sleep.')

    if high_intensity_share >= 40:
        recommendations.append('Your high-intensity share is elevated. Add one easy session between hard workouts.')

    heart_rate_trend = (trends.get('heart_rate') or {}).get('direction', 'stable')
    if heart_rate_trend == 'up':
        recommendations.append('Resting cardiovascular strain may be rising. Keep 1-2 sessions this week in Zone 2.')

    if recovery_days >= 2:
        recommendations.append('Recovery demand is elevated. Plan at least one full recovery day in the next 3 days.')

    if outlook:
        overload_level = (outlook.get('training') or {}).get('overload_level')
        if overload_level == 'high':
            recommendations.append('Predicted overload risk is high. Avoid aggressive progression and emphasize recovery quality.')

        weight_status = ((outlook.get('weight_projection') or {}).get('status') or 'stable').lower()
        if weight_status == 'gain':
            recommendations.append('Likely weight gain trend. Reduce meal portions by 5-10% and avoid late high-calorie snacks.')
        elif weight_status == 'loss':
            recommendations.append('Likely energy deficit trend. Add a post-workout protein-carb snack.')

    if not recommendations:
        recommendations.append('Personal signals are stable. Keep your current plan and monitor readiness daily.')

    deduplicated = []
    for item in recommendations:
        if item not in deduplicated:
            deduplicated.append(item)
    return deduplicated


def _clamp(value: float, min_value: float, max_value: float) -> float:
    return max(min_value, min(max_value, value))


def _build_forecast_outlook(analysis: dict, forecasts: list, profile_effect: dict, profile: dict = None) -> dict:
    """Build interpretable health and training outlook for forecast UI."""
    recovery = analysis.get('recovery') or {}
    trends = analysis.get('trends') or {}

    readiness_score = float(recovery.get('readiness_score') or 0.0)
    profile_risk_index = float(profile_effect.get('profile_risk_index') or 0.0)

    avg_hr = float((analysis.get('heart_rate') or {}).get('avg') or 0.0)
    avg_duration = float(analysis.get('avg_duration') or 0.0)
    # Keep baseline in the same scale as forecaster target_load: (hr - 60) * duration.
    current_load_model_scale = max(0.0, (avg_hr - 60.0) * avg_duration)

    predicted_loads = [float(item.get('predicted_load') or 0.0) for item in (forecasts or [])]
    expected_avg_load = float(np.mean(predicted_loads)) if predicted_loads else current_load_model_scale
    expected_end_load = predicted_loads[-1] if predicted_loads else expected_avg_load
    expected_start_load = predicted_loads[0] if predicted_loads else expected_avg_load

    baseline_load = current_load_model_scale if current_load_model_scale >= 250.0 else expected_start_load
    load_change_percent = 0.0
    if baseline_load > 0:
        load_change_percent = ((expected_avg_load - baseline_load) / baseline_load) * 100.0
    load_change_percent = _clamp(load_change_percent, -95.0, 250.0)

    if load_change_percent >= 12:
        training_status = 'intensifying'
    elif load_change_percent <= -12:
        training_status = 'deloading'
    else:
        training_status = 'stable'

    forecast_trend = 'stable'
    if expected_start_load > 0:
        ratio = expected_end_load / expected_start_load
        if ratio > 1.08:
            forecast_trend = 'up'
        elif ratio < 0.92:
            forecast_trend = 'down'

    hr_direction = (trends.get('heart_rate') or {}).get('direction', 'stable')
    load_direction = (trends.get('training_load') or {}).get('direction', 'stable')

    health_signal = readiness_score - (profile_risk_index * 0.55)
    if hr_direction == 'up':
        health_signal -= 8.0
    elif hr_direction == 'down':
        health_signal += 5.0

    if load_direction == 'up' and load_change_percent > 8:
        health_signal -= 7.0
    elif load_direction == 'down' and load_change_percent <= 0:
        health_signal += 4.0

    health_score = int(round(_clamp(health_signal, 0.0, 100.0)))
    if health_score >= 55:
        health_status = 'improving'
    elif health_score >= 35:
        health_status = 'stable'
    else:
        health_status = 'worsening'

    overload_risk = (profile_risk_index * 0.65) + max(0.0, load_change_percent - 5.0) * 1.8
    if load_direction == 'up' and hr_direction == 'up':
        overload_risk += 18.0
    overload_risk -= readiness_score * 0.3
    overload_risk = int(round(_clamp(overload_risk, 0.0, 100.0)))

    if overload_risk >= 65:
        overload_level = 'high'
    elif overload_risk >= 30:
        overload_level = 'medium'
    else:
        overload_level = 'low'

    actions = []
    if health_status == 'worsening' or overload_level == 'high':
        actions.append('prioritize_recovery')
    if training_status == 'intensifying' and overload_level != 'low':
        actions.append('avoid_aggressive_progression')
    if health_status == 'improving' and overload_level == 'low':
        actions.append('progress_gradually')
    if not actions:
        actions.append('maintain_consistency')

    current_avg_hr = float((analysis.get('heart_rate') or {}).get('avg') or 0.0)
    current_avg_calories = float((analysis.get('calories') or {}).get('avg') or 0.0)

    hr_multiplier = 1.0 + _clamp(load_change_percent, -25.0, 25.0) * 0.0035
    predicted_avg_hr = current_avg_hr * hr_multiplier if current_avg_hr > 0 else 0.0
    hr_change_bpm = predicted_avg_hr - current_avg_hr
    if hr_change_bpm >= 3.0:
        cardio_status = 'up'
    elif hr_change_bpm <= -3.0:
        cardio_status = 'down'
    else:
        cardio_status = 'stable'

    calories_multiplier = 1.0 + (load_change_percent / 100.0) * 0.8
    calories_multiplier = _clamp(calories_multiplier, 0.65, 1.45)
    predicted_session_calories = current_avg_calories * calories_multiplier if current_avg_calories > 0 else 0.0
    calories_change_percent = ((predicted_session_calories - current_avg_calories) / current_avg_calories * 100.0) if current_avg_calories > 0 else 0.0

    horizon_days = max(1, len(predicted_loads) if predicted_loads else 7)
    current_weight = _to_float((profile or {}).get('weight_kg'))

    delta_kcal_per_day = predicted_session_calories - current_avg_calories
    projected_weight_change_kg = (delta_kcal_per_day * horizon_days) / 7700.0 if current_avg_calories > 0 else 0.0
    if projected_weight_change_kg >= 0.15:
        weight_status = 'gain'
    elif projected_weight_change_kg <= -0.15:
        weight_status = 'loss'
    else:
        weight_status = 'stable'

    if weight_status == 'gain' and overload_level != 'low':
        meal_adjustment = 'reduce'
    elif weight_status == 'loss' and training_status == 'intensifying':
        meal_adjustment = 'increase'
    else:
        meal_adjustment = 'maintain'

    nutrition_actions = []
    if meal_adjustment == 'reduce':
        nutrition_actions.append('reduce_meal_size')
    elif meal_adjustment == 'increase':
        nutrition_actions.append('add_recovery_snack')
    else:
        nutrition_actions.append('keep_balanced_intake')

    if overload_level == 'high':
        nutrition_actions.append('hydrate_and_protein_focus')

    if meal_adjustment == 'reduce' and 'reduce_meal_size' not in actions:
        actions.append('reduce_meal_size')
    elif meal_adjustment == 'increase' and 'add_recovery_snack' not in actions:
        actions.append('add_recovery_snack')

    return {
        'health': {
            'status': health_status,
            'score': health_score,
            'readiness_score': round(readiness_score, 1),
            'profile_risk_index': int(round(profile_risk_index)),
            'heart_rate_trend': hr_direction,
        },
        'training': {
            'status': training_status,
            'current_load': round(baseline_load, 1),
            'expected_avg_load': round(expected_avg_load, 1),
            'change_percent': round(load_change_percent, 1),
            'forecast_trend': forecast_trend,
            'overload_risk': overload_risk,
            'overload_level': overload_level,
        },
        'cardio': {
            'status': cardio_status,
            'predicted_avg_hr': round(predicted_avg_hr, 1),
            'change_bpm': round(hr_change_bpm, 1),
        },
        'calories': {
            'predicted_session_calories': round(predicted_session_calories, 1),
            'change_percent': round(calories_change_percent, 1),
        },
        'weight_projection': {
            'current_weight_kg': round(current_weight, 1) if current_weight else None,
            'status': weight_status,
            'expected_change_kg': round(projected_weight_change_kg, 2),
            'horizon_days': horizon_days,
            'assumption': 'intake_constant',
        },
        'nutrition': {
            'meal_adjustment': meal_adjustment,
            'actions': nutrition_actions,
        },
        'next_steps': actions,
    }


def _support_fallback_suggestions(lang: str) -> list:
    """Return default support prompts for quick actions."""
    if lang == 'en':
        return [
            'How is my recovery status today?',
            'What load should I target in the next workout?',
            'Give me a short plan for the next 3 days.',
        ]
    return [
        'Який у мене стан відновлення сьогодні?',
        'Яке навантаження краще обрати на наступне тренування?',
        'Дай короткий план на наступні 3 дні.',
    ]


def _localize_recommendation_text(text: str, lang: str) -> str:
    """Localize recommendation snippets for support chat replies."""
    source = str(text or '').strip()
    if not source:
        return source

    if lang == 'en':
        return source

    normalized = source.replace("You're", 'You are').replace('You\'re', 'You are').replace('You\'ve', 'You have')

    exact_map = {
        'Insufficient data for recovery analysis. Keep tracking your workouts.': 'Недостатньо даних для аналізу відновлення. Продовжуйте відстежувати тренування.',
        'Your recent heart rates are very high. Consider adding more recovery days.': 'Останні значення пульсу дуже високі. Додайте більше днів відновлення.',
        'Your recent workouts are quite long. Mix in some shorter sessions for variety.': 'Останні тренування були досить довгими. Додайте кілька коротших сесій для різноманітності.',
        'Your training load appears balanced. Keep up the consistent effort!': 'Ваше тренувальне навантаження виглядає збалансованим. Продовжуйте в тому ж ритмі!',
        'Start tracking your workouts to get intensity recommendations.': 'Почніть відстежувати тренування, щоб отримувати рекомендації з інтенсивності.',
        'You are doing a lot of high-intensity training. Mix in more moderate-intensity sessions.': 'У вас багато високоінтенсивних тренувань. Додайте більше помірних сесій.',
        'Most of your training is low-intensity. Gradually increase intensity for better gains.': 'Більшість тренувань низькоінтенсивні. Поступово підвищуйте інтенсивність для кращого прогресу.',
        'Your intensity distribution is well-balanced. Excellent training variety!': 'Розподіл інтенсивності добре збалансований. Відмінна різноманітність тренувань!',
        'Consider aiming for at least 5,000 steps daily for basic activity.': 'Спробуйте тримати щонайменше 5 000 кроків на день для базової активності.',
        'Great! You are averaging 5,000-10,000 steps. Try to increase to 10,000.': 'Чудово! У середньому у вас 5 000-10 000 кроків. Спробуйте вийти на 10 000.',
        'Excellent step count! You are maintaining very good daily activity.': 'Відмінна кількість кроків! Ви підтримуєте дуже добрий рівень щоденної активності.',
        'Aim for at least 30 minutes of daily activity.': 'Спробуйте мати щонайменше 30 хвилин активності на день.',
        'Good! You are averaging 30-60 minutes. Try to reach 60 minutes for optimal health.': 'Добре! У середньому у вас 30-60 хвилин. Спробуйте вийти на 60 хвилин для оптимального ефекту.',
        'Excellent! You are maintaining 60+ minutes of daily activity.': 'Відмінно! Ви підтримуєте 60+ хвилин щоденної активності.',
    }
    if normalized in exact_map:
        return exact_map[normalized]

    sessions_match = re.match(r'^You(?: have)? had (\d+) sessions this week\. Consider taking a rest day\.$', normalized)
    if sessions_match:
        return f"Цього тижня у вас {sessions_match.group(1)} сесій. Варто запланувати день відпочинку."

    load_reduce_match = re.match(r'^Load is expected to decrease by ([\d.]+)%\. Consider reducing intensity or duration\.$', normalized)
    if load_reduce_match:
        return f"Навантаження має знизитися на {load_reduce_match.group(1)}%. Розгляньте зменшення інтенсивності або тривалості."

    load_increase_match = re.match(r'^Load is expected to increase by ([\d.]+)%\. You are ready for more challenging workouts\.$', normalized)
    if load_increase_match:
        return f"Навантаження має зрости на {load_increase_match.group(1)}%. Ви готові до складніших тренувань."

    return source


def _build_support_reply(message: str, lang: str, analysis: dict, profile_effect: dict, recommendations: dict) -> tuple:
    """Generate a compact AI-style support reply from available training context."""
    text = (message or '').strip().lower()

    readiness = int(round((analysis.get('recovery') or {}).get('readiness_score') or 0))
    avg_hr = int(round((analysis.get('heart_rate') or {}).get('avg') or 0))
    load = int(round(analysis.get('training_load') or 0))
    profile_delta = int(profile_effect.get('recovery_day_delta') or 0)
    risk_flags = profile_effect.get('risk_flags') or []

    intensity_recs = [_localize_recommendation_text(item, lang) for item in (recommendations.get('intensity') or [])[:2]]
    recovery_recs = [_localize_recommendation_text(item, lang) for item in (recommendations.get('recovery') or [])[:2]]
    volume_recs = [_localize_recommendation_text(item, lang) for item in (recommendations.get('volume') or [])[:2]]

    if lang == 'en':
        if any(token in text for token in ['recovery', 'rest', 'sleep', 'recover']):
            level = 'high' if readiness >= 70 else 'medium' if readiness >= 45 else 'low'
            advice = recovery_recs[0] if recovery_recs else 'Prioritize sleep and a low-intensity day.'
            reply = (
                f"Recovery status: {level} (readiness {readiness}%). "
                f"Profile adds +{profile_delta} recovery day(s).\n"
                f"Best next step: {advice}"
            )
            return reply, _support_fallback_suggestions(lang)

        if any(token in text for token in ['forecast', 'load', 'intensity', 'workout', 'training']):
            intensity_hint = intensity_recs[0] if intensity_recs else 'Keep effort moderate and avoid sudden spikes.'
            reply = (
                f"Current load context: training load {load}, avg HR {avg_hr} bpm. "
                f"Profile factor is {profile_effect.get('forecast_factor', 1.0):.2f}x.\n"
                f"Recommendation: {intensity_hint}"
            )
            return reply, _support_fallback_suggestions(lang)

        if any(token in text for token in ['plan', 'week', '3 day', 'three day']):
            day1 = recovery_recs[0] if recovery_recs else 'Day 1: recovery-focused session.'
            day2 = intensity_recs[0] if intensity_recs else 'Day 2: moderate aerobic work.'
            day3 = volume_recs[0] if volume_recs else 'Day 3: controlled volume with easy finish.'
            reply = f"3-day micro-plan:\n1) {day1}\n2) {day2}\n3) {day3}"
            return reply, _support_fallback_suggestions(lang)

        flags_text = ', '.join(risk_flags) if risk_flags else 'no critical profile flags'
        reply = (
            f"Quick summary: readiness {readiness}%, load {load}, avg HR {avg_hr} bpm, {flags_text}.\n"
            f"Ask me about recovery, workout intensity, or a short 3-day plan."
        )
        return reply, _support_fallback_suggestions(lang)

    if any(token in text for token in ['віднов', 'сон', 'recover', 'recovery', 'rest']):
        level = 'високий' if readiness >= 70 else 'середній' if readiness >= 45 else 'низький'
        advice = recovery_recs[0] if recovery_recs else 'Сфокусуйтесь на сні та легкому тренувальному дні.'
        reply = (
            f"Стан відновлення: {level} (readiness {readiness}%). "
            f"Профіль додає +{profile_delta} дн. відновлення.\n"
            f"Оптимальний крок: {advice}"
        )
        return reply, _support_fallback_suggestions(lang)

    if any(token in text for token in ['прогноз', 'навантаж', 'інтенсив', 'тренув']):
        intensity_hint = intensity_recs[0] if intensity_recs else 'Тримайте помірне навантаження без різких піків.'
        reply = (
            f"Поточний контекст: тренувальне навантаження {load}, середній пульс {avg_hr} bpm. "
            f"Профільний множник {profile_effect.get('forecast_factor', 1.0):.2f}x.\n"
            f"Рекомендація: {intensity_hint}"
        )
        return reply, _support_fallback_suggestions(lang)

    if any(token in text for token in ['план', 'тижд', '3 дн', '3 дні']):
        day1 = recovery_recs[0] if recovery_recs else 'День 1: відновлювальна сесія.'
        day2 = intensity_recs[0] if intensity_recs else 'День 2: помірна аеробна робота.'
        day3 = volume_recs[0] if volume_recs else 'День 3: контрольований обсяг без перевантаження.'
        reply = f"Мікро-план на 3 дні:\n1) {day1}\n2) {day2}\n3) {day3}"
        return reply, _support_fallback_suggestions(lang)

    flags_text = ', '.join(risk_flags) if risk_flags else 'критичних профільних ризиків не виявлено'
    reply = (
        f"Коротко: readiness {readiness}%, навантаження {load}, середній пульс {avg_hr} bpm, {flags_text}.\n"
        f"Можеш запитати про відновлення, інтенсивність або план на 3 дні."
    )
    return reply, _support_fallback_suggestions(lang)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve main page"""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'api_version': 'auth-enabled-2026-04-01',
        'timestamp': datetime.now().isoformat(),
        'database': os.path.exists(DB_PATH),
        'authenticated': bool(_current_user_id())
    })


# === Authentication APIs ===

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Create new user account."""
    try:
        payload = request.get_json(silent=True) or {}
        username = (payload.get('username') or '').strip()
        email = (payload.get('email') or '').strip().lower()
        password = payload.get('password') or ''

        if not username or not email or not password:
            return jsonify({'error': 'username, email and password are required'}), 400

        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400

        if storage.get_user_by_email(email):
            return jsonify({'error': 'User with this email already exists'}), 409

        admin_emails = {
            admin_email.strip().lower()
            for admin_email in os.environ.get('LOADMIND_ADMIN_EMAILS', '').split(',')
            if admin_email.strip()
        }
        role = 'admin' if not storage.has_admin_user() or email in admin_emails else 'user'

        user_id = storage.create_user(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role=role,
            is_active=1,
        )

        session['user_id'] = user_id
        user = storage.get_user_by_id(user_id)
        _log_activity('auth_register', target_user_id=user_id, details={'email': email, 'role': role}, actor_user_id=user_id)

        return jsonify({'success': True, 'user': user})
    except Exception as e:
        return jsonify({'error': f'Failed to register: {str(e)}'}), 500


@app.route('/api/auth/login', methods=['POST'])
def login():
    """Authenticate existing user."""
    try:
        payload = request.get_json(silent=True) or {}
        email = (payload.get('email') or '').strip().lower()
        password = payload.get('password') or ''

        if not email or not password:
            return jsonify({'error': 'email and password are required'}), 400

        user = storage.get_user_by_email(email)
        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({'error': 'Invalid email or password'}), 401

        if not bool(user.get('is_active', 1)):
            return jsonify({'error': 'Account is blocked'}), 403

        session['user_id'] = user['id']
        public_user = storage.get_user_by_id(user['id'])
        _log_activity('auth_login', target_user_id=user['id'], details={'email': email}, actor_user_id=user['id'])
        return jsonify({'success': True, 'user': public_user})
    except Exception as e:
        return jsonify({'error': f'Failed to login: {str(e)}'}), 500


@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """Log out current user."""
    actor_user_id = _current_user_id()
    if actor_user_id:
        _log_activity('auth_logout', target_user_id=actor_user_id, actor_user_id=actor_user_id)
    session.pop('user_id', None)
    return jsonify({'success': True})


@app.route('/api/auth/me', methods=['GET'])
def me():
    """Return current authenticated user."""
    user_id = _current_user_id()
    if not user_id:
        return jsonify({'authenticated': False, 'user': None})
    user = storage.get_user_by_id(user_id)
    if not user or not bool(user.get('is_active', 1)):
        session.pop('user_id', None)
        return jsonify({'authenticated': False, 'user': None})
    return jsonify({'authenticated': bool(user), 'user': user})


@app.route('/api/profile', methods=['GET', 'PUT'])
def profile():
    """Get or update current user profile."""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        if request.method == 'GET':
            user = storage.get_user_by_id(user_id)
            return jsonify({'success': True, 'user': user})

        payload = request.get_json(silent=True) or {}
        update_data = {
            'username': (payload.get('username') or '').strip() or None,
            'email': (payload.get('email') or '').strip().lower() or None,
            'height_cm': payload.get('height_cm') or None,
            'weight_kg': payload.get('weight_kg') or None,
            'age': payload.get('age') or None,
            'sex': (payload.get('sex') or '').strip() or None,
            'blood_pressure_systolic': payload.get('blood_pressure_systolic') or None,
            'blood_pressure_diastolic': payload.get('blood_pressure_diastolic') or None,
            'resting_heart_rate': payload.get('resting_heart_rate') or None,
            'hrv_baseline': payload.get('hrv_baseline') or None,
        }

        update_data = {key: value for key, value in update_data.items() if value is not None}

        if not update_data:
            return jsonify({'error': 'No profile data provided'}), 400

        if 'email' in update_data:
            existing_user = storage.get_user_by_email(update_data['email'])
            if existing_user and existing_user['id'] != user_id:
                return jsonify({'error': 'User with this email already exists'}), 409

        updated_user = storage.update_user_profile(user_id, update_data)
        _log_activity('profile_update', target_user_id=user_id, details={'fields': list(update_data.keys())}, actor_user_id=user_id)
        return jsonify({'success': True, 'user': updated_user})
    except Exception as e:
        return jsonify({'error': f'Failed to update profile: {str(e)}'}), 500


@app.route('/api/admin/users', methods=['GET'])
def admin_get_users():
    """Return all users for admin management."""
    try:
        admin_user_id, error_response = _require_admin()
        if error_response:
            return error_response

        users_df = storage.get_all_users()
        return jsonify({
            'success': True,
            'users': convert_to_python_types(users_df.to_dict('records')) if not users_df.empty else [],
        })
    except Exception as e:
        return jsonify({'error': f'Failed to load users: {str(e)}'}), 500


@app.route('/api/admin/activity', methods=['GET'])
def admin_get_activity():
    """Return recent activity logs for admin monitoring."""
    try:
        admin_user_id, error_response = _require_admin()
        if error_response:
            return error_response

        limit = request.args.get('limit', 100, type=int)
        logs_df = storage.get_activity_logs(limit=limit)
        return jsonify({
            'success': True,
            'logs': convert_to_python_types(logs_df.to_dict('records')) if not logs_df.empty else [],
            'limit': limit,
        })
    except Exception as e:
        return jsonify({'error': f'Failed to load activity: {str(e)}'}), 500


@app.route('/api/admin/users/<int:target_user_id>', methods=['PUT'])
def admin_update_user(target_user_id):
    """Update another user's profile, role, or active state."""
    try:
        admin_user_id, error_response = _require_admin()
        if error_response:
            return error_response

        target_user = storage.get_user_by_id(target_user_id)
        if not target_user:
            return jsonify({'error': 'User not found'}), 404

        payload = request.get_json(silent=True) or {}
        update_data = {}

        for field in ['username', 'email', 'height_cm', 'weight_kg', 'age', 'sex', 'blood_pressure_systolic', 'blood_pressure_diastolic', 'resting_heart_rate', 'hrv_baseline']:
            if field in payload and payload.get(field) not in (None, ''):
                value = payload.get(field)
                update_data[field] = value.strip() if isinstance(value, str) else value

        if 'role' in payload and payload.get('role') not in (None, ''):
            role = str(payload.get('role')).strip().lower()
            if role not in {'user', 'admin'}:
                return jsonify({'error': 'Invalid role'}), 400
            update_data['role'] = role

        if 'is_active' in payload and payload.get('is_active') is not None:
            active_value = payload.get('is_active')
            if isinstance(active_value, str):
                update_data['is_active'] = 1 if active_value.strip().lower() in {'1', 'true', 'yes', 'on'} else 0
            else:
                update_data['is_active'] = 1 if bool(active_value) else 0

        if target_user_id == admin_user_id and any(key in update_data for key in ['role', 'is_active']):
            return jsonify({'error': 'You cannot change your own admin status here'}), 400

        if 'email' in update_data:
            existing_user = storage.get_user_by_email(update_data['email'])
            if existing_user and existing_user['id'] != target_user_id:
                return jsonify({'error': 'User with this email already exists'}), 409

        updated_user = storage.update_user_admin_fields(target_user_id, update_data)
        _log_activity('admin_update_user', target_user_id=target_user_id, details={'fields': list(update_data.keys())}, actor_user_id=admin_user_id)
        return jsonify({'success': True, 'user': updated_user})
    except Exception as e:
        return jsonify({'error': f'Failed to update user: {str(e)}'}), 500


@app.route('/api/admin/users/<int:target_user_id>', methods=['DELETE'])
def admin_delete_user(target_user_id):
    """Delete a user and their owned records."""
    try:
        admin_user_id, error_response = _require_admin()
        if error_response:
            return error_response

        if target_user_id == admin_user_id:
            return jsonify({'error': 'You cannot delete your own account from the admin panel'}), 400

        target_user = storage.get_user_by_id(target_user_id)
        if not target_user:
            return jsonify({'error': 'User not found'}), 404

        if storage.delete_user(target_user_id):
            _log_activity('admin_delete_user', target_user_id=target_user_id, details={'email': target_user.get('email')}, actor_user_id=admin_user_id)
            return jsonify({'success': True})

        return jsonify({'error': 'Failed to delete user'}), 500
    except Exception as e:
        return jsonify({'error': f'Failed to delete user: {str(e)}'}), 500


@app.route('/api/admin/users/<int:target_user_id>/block', methods=['POST'])
def admin_block_user(target_user_id):
    """Block a user account without deleting it."""
    try:
        admin_user_id, error_response = _require_admin()
        if error_response:
            return error_response

        if target_user_id == admin_user_id:
            return jsonify({'error': 'You cannot block your own admin account'}), 400

        target_user = storage.get_user_by_id(target_user_id)
        if not target_user:
            return jsonify({'error': 'User not found'}), 404

        updated_user = storage.update_user_admin_fields(target_user_id, {'is_active': 0})
        _log_activity('admin_block_user', target_user_id=target_user_id, details={'email': target_user.get('email')}, actor_user_id=admin_user_id)
        return jsonify({'success': True, 'user': updated_user})
    except Exception as e:
        return jsonify({'error': f'Failed to block user: {str(e)}'}), 500


@app.route('/api/admin/users/<int:target_user_id>/unblock', methods=['POST'])
def admin_unblock_user(target_user_id):
    """Restore access for a previously blocked user account."""
    try:
        admin_user_id, error_response = _require_admin()
        if error_response:
            return error_response

        target_user = storage.get_user_by_id(target_user_id)
        if not target_user:
            return jsonify({'error': 'User not found'}), 404

        updated_user = storage.update_user_admin_fields(target_user_id, {'is_active': 1})
        _log_activity('admin_unblock_user', target_user_id=target_user_id, details={'email': target_user.get('email')}, actor_user_id=admin_user_id)
        return jsonify({'success': True, 'user': updated_user})
    except Exception as e:
        return jsonify({'error': f'Failed to unblock user: {str(e)}'}), 500


@app.route('/api/workouts', methods=['POST'])
def add_workout():
    """Create a new manual workout entry."""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        payload = request.get_json(silent=True) or {}

        required_fields = ['date', 'heart_rate', 'duration']
        missing = [field for field in required_fields if payload.get(field) in (None, '')]
        if missing:
            return jsonify({'error': f"Missing required fields: {', '.join(missing)}"}), 400

        workout_row = {
            'date': pd.to_datetime(payload.get('date')),
            'workout_name': (payload.get('workout_name') or '').strip() or None,
            'activity_type': (payload.get('activity_type') or '').strip() or None,
            'heart_rate': float(payload.get('heart_rate')),
            'duration': float(payload.get('duration')),
            'steps': int(payload.get('steps') or 0),
            'distance': float(payload.get('distance') or 0),
            'calories': float(payload.get('calories') or 0),
            'intensity': (payload.get('intensity') or '').strip() or None,
            'source': 'manual',
            'notes': (payload.get('notes') or '').strip() or None,
        }

        df = pd.DataFrame([workout_row])
        df = DataProcessor.clean_data(df, remove_duplicates_flag=False, handle_missing='mean', remove_anomalies_flag=False)

        user_state = _get_user_state(user_id)
        if user_state['df'] is None:
            user_state['df'] = df
        else:
            user_state['df'] = pd.concat([user_state['df'], df], ignore_index=True)
        user_state['analysis'] = None
        user_state['forecast'] = None

        storage.save_training_data(df, user_id=user_id)
        storage.save_import_history('manual_workout', 0, 1, status='manual', user_id=user_id)
        _log_activity('workout_add', target_user_id=user_id, details={'source': 'manual'}, actor_user_id=user_id)

        row_data = convert_to_python_types(df.iloc[0].to_dict())

        return jsonify({
            'success': True,
            'message': 'Workout added successfully',
            'records': 1,
            'columns': list(df.columns),
            'preview': [row_data],
            'data': [row_data],
        })
    except Exception as e:
        return jsonify({'error': f'Failed to add workout: {str(e)}'}), 500


# === Data Import APIs ===

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload and process training data file"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': f'Unsupported file format. Allowed: {", ".join(ALLOWED_EXTENSIONS)}'}), 400
        
        # Import data
        df, message = DataImporter.import_from_uploaded_file(file)
        
        # Validate structure
        is_valid, missing_fields = DataProcessor.validate_structure(df)
        
        if not is_valid:
            return jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Clean data
        df_cleaned = DataProcessor.clean_data(df)

        user_state = _get_user_state(user_id)
        
        # Store in session
        user_state['df'] = df_cleaned
        user_state['analysis'] = None
        user_state['forecast'] = None
        
        # Save to storage
        storage.save_training_data(df_cleaned, user_id=user_id)
        storage.save_import_history(
            file.filename,
            file.content_length or 0,
            len(df_cleaned),
            user_id=user_id,
        )
        _log_activity('data_upload', target_user_id=user_id, details={'file': file.filename, 'records': len(df_cleaned)}, actor_user_id=user_id)
        
        return jsonify({
            'success': True,
            'message': f'Successfully loaded {len(df_cleaned)} records',
            'records': len(df_cleaned),
            'columns': list(df_cleaned.columns),
            'preview': convert_to_python_types(df_cleaned.head(5).to_dict('records')),
            'data': convert_to_python_types(df_cleaned.to_dict('records'))
        })
    
    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500


@app.route('/api/load-sample', methods=['GET'])
def load_sample_data():
    """Load sample training data"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        sample_path = os.path.join('data', 'sample_workout_data.csv')
        df = pd.read_csv(sample_path)
        df = DataProcessor.clean_data(df)

        user_state = _get_user_state(user_id)
        
        user_state['df'] = df
        user_state['analysis'] = None
        user_state['forecast'] = None

        storage.save_training_data(df, user_id=user_id)
        storage.save_import_history('sample_workout_data.csv', 0, len(df), status='sample', user_id=user_id)
        _log_activity('sample_data_loaded', target_user_id=user_id, details={'records': len(df)}, actor_user_id=user_id)
        
        return jsonify({
            'success': True,
            'message': f'Loaded {len(df)} sample records',
            'records': len(df),
            'columns': list(df.columns),
            'preview': convert_to_python_types(df.head(5).to_dict('records'))
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# === Analysis APIs ===

@app.route('/api/analysis', methods=['GET'])
def get_analysis():
    """Get full training analysis"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        user_state = _ensure_user_state_with_data(user_id)
        if user_state['df'] is None:
            return jsonify({'error': 'No data loaded'}), 400
        
        df = user_state['df']
        analysis = TrainingAnalyzer.get_full_analysis(df)
        user_state['analysis'] = analysis
        storage.save_analysis_results(analysis, period_name='Current Dataset', user_id=user_id)
        _log_activity('analysis_generated', target_user_id=user_id, details={'records': len(df)}, actor_user_id=user_id)
        
        return jsonify({
            'success': True,
            'analysis': convert_to_python_types(analysis)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/daily-stats', methods=['GET'])
def get_daily_stats():
    """Get daily statistics"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        user_state = _ensure_user_state_with_data(user_id)
        if user_state['df'] is None:
            return jsonify({'error': 'No data loaded'}), 400
        
        daily_stats = TrainingAnalyzer.get_daily_statistics(user_state['df'])
        
        return jsonify({
            'success': True,
            'data': convert_to_python_types(daily_stats.to_dict('records'))
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/weekly-stats', methods=['GET'])
def get_weekly_stats():
    """Get weekly statistics"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        user_state = _ensure_user_state_with_data(user_id)
        if user_state['df'] is None:
            return jsonify({'error': 'No data loaded'}), 400
        
        weekly_stats = TrainingAnalyzer.get_weekly_statistics(user_state['df'])
        
        return jsonify({
            'success': True,
            'data': convert_to_python_types(weekly_stats.to_dict('records'))
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# === Forecasting APIs ===

@app.route('/api/forecast', methods=['POST'])
def generate_forecast():
    """Generate training load forecast"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        user_state = _ensure_user_state_with_data(user_id)
        if user_state['df'] is None:
            return jsonify({'error': 'No data loaded'}), 400
        
        if len(user_state['df']) < 3:
            return jsonify({'error': 'Need at least 3 data points'}), 400
        
        data = request.json
        model_type = data.get('model', 'linear')
        days = int(data.get('days', 7))
        
        df = user_state['df']
        
        # Train model
        train_results = forecaster.train(df, model_type=model_type)
        
        # Get predictions
        next_forecast = forecaster.predict_next_load(df)
        future_forecasts = forecaster.predict_next_n_days(df, days)

        # Apply user profile-based adjustment
        profile = storage.get_user_by_id(user_id)
        profile_effect = _build_profile_effect(profile)
        analysis = user_state['analysis'] or TrainingAnalyzer.get_full_analysis(df)
        user_state['analysis'] = analysis

        next_forecast['predicted_load'] = float(next_forecast['predicted_load'] * profile_effect['forecast_factor'])
        next_forecast['load_category'] = LoadForecaster.categorize_load(next_forecast['predicted_load'])

        for item in future_forecasts:
            item['predicted_load'] = float(item['predicted_load'] * profile_effect['forecast_factor'])
            item['load_category'] = LoadForecaster.categorize_load(item['predicted_load'])

        outlook = _build_forecast_outlook(analysis, future_forecasts, profile_effect, profile)
        
        # Save results
        storage.save_forecast(
            next_forecast['predicted_load'],
            next_forecast['load_category'],
            model_type,
            user_id=user_id,
        )
        _log_activity('forecast_generated', target_user_id=user_id, details={'model': model_type, 'days': days}, actor_user_id=user_id)
        
        user_state['forecast'] = {
            'next': next_forecast,
            'future': future_forecasts,
            'train_results': train_results
        }
        
        return jsonify(convert_to_python_types({
            'success': True,
            'next_load': next_forecast,
            'forecasts': future_forecasts,
            'model': train_results,
            'r_squared': train_results['r_squared'],
            'profile_effect': profile_effect,
            'outlook': outlook,
        }))
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# === Recommendations APIs ===

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    """Get training recommendations"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        user_state = _ensure_user_state_with_data(user_id)
        if user_state['df'] is None:
            return jsonify({'error': 'No data loaded'}), 400
        
        df = user_state['df']
        analysis = user_state['analysis'] or TrainingAnalyzer.get_full_analysis(df)
        profile = storage.get_user_by_id(user_id)
        profile_effect = _build_profile_effect(profile)
        profile_recs = _build_profile_recommendations(profile)
        
        all_recs = RecommendationEngine.get_all_recommendations(df, analysis)
        recovery_days = LoadForecaster.predict_recovery_days(df) + profile_effect['recovery_day_delta']
        recovery_days = max(0, int(recovery_days))

        recovery_recs = list(all_recs['recovery'])
        if profile_recs:
            recovery_recs.extend(profile_recs)

        outlook = None
        if user_state.get('forecast') and user_state['forecast'].get('future'):
            outlook = _build_forecast_outlook(analysis, user_state['forecast']['future'], profile_effect, profile)
        personal_recs = _build_personal_recommendations(analysis, profile, profile_effect, recovery_days, outlook)

        _log_activity('recommendations_viewed', target_user_id=user_id, details={'recovery_days': recovery_days}, actor_user_id=user_id)
        
        return jsonify({
            'success': True,
            'recovery': recovery_recs,
            'intensity': all_recs['intensity'],
            'volume': all_recs['volume'],
            'personal': personal_recs,
            'recovery_days': recovery_days,
            'profile_effect': profile_effect,
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/save-recommendation', methods=['POST'])
def save_recommendation():
    """Save recommendation to database"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        data = request.json
        storage.save_recommendation(
            data.get('type', 'general'),
            data.get('text', ''),
            data.get('priority', 'Normal'),
            user_id=user_id,
        )
        _log_activity('recommendation_saved', target_user_id=user_id, details={'type': data.get('type', 'general')}, actor_user_id=user_id)
        
        return jsonify({'success': True, 'message': 'Recommendation saved'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/support-chat', methods=['POST'])
def support_chat():
    """AI-like support chat endpoint based on user training context."""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        payload = request.get_json(silent=True) or {}
        message = (payload.get('message') or '').strip()
        lang = 'en' if payload.get('lang') == 'en' else 'uk'

        if not message:
            return jsonify({'error': 'Message is required'}), 400

        user_state = _ensure_user_state_with_data(user_id)
        if user_state['df'] is None:
            no_data_reply = (
                'Please upload smartwatch data first so I can provide personalized advice.'
                if lang == 'en' else
                'Спочатку завантажте дані зі смарт-годинника, щоб я дав персональні поради.'
            )
            return jsonify({
                'success': True,
                'reply': no_data_reply,
                'suggestions': _support_fallback_suggestions(lang),
            })

        df = user_state['df']
        analysis = user_state['analysis'] or TrainingAnalyzer.get_full_analysis(df)
        user_state['analysis'] = analysis

        profile = storage.get_user_by_id(user_id)
        profile_effect = _build_profile_effect(profile)
        recommendations = RecommendationEngine.get_all_recommendations(df, analysis)

        reply, suggestions = _build_support_reply(message, lang, analysis, profile_effect, recommendations)
        _log_activity('support_chat', target_user_id=user_id, details={'lang': lang, 'message': message[:120]}, actor_user_id=user_id)

        return jsonify({
            'success': True,
            'reply': reply,
            'suggestions': suggestions,
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# === History APIs ===

@app.route('/api/history/imports', methods=['GET'])
def get_import_history():
    """Get import history"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        days = request.args.get('days', 30, type=int)
        df = storage.get_import_history(days, user_id=user_id)
        return jsonify({
            'success': True,
            'data': convert_to_python_types(df.to_dict('records')) if not df.empty else []
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history/analysis', methods=['GET'])
def get_analysis_history():
    """Get analysis results history"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        days = request.args.get('days', 30, type=int)
        df = storage.get_analysis_history(days, user_id=user_id)
        
        return jsonify({
            'success': True,
            'data': convert_to_python_types(df.to_dict('records')) if not df.empty else []
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history/forecasts', methods=['GET'])
def get_forecast_history():
    """Get forecast history"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        days = request.args.get('days', 30, type=int)
        df = storage.get_forecast_history(days, user_id=user_id)
        
        return jsonify({
            'success': True,
            'data': convert_to_python_types(df.to_dict('records')) if not df.empty else []
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history/recommendations', methods=['GET'])
def get_recommendations_history():
    """Get recommendations history"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        days = request.args.get('days', 30, type=int)
        df = storage.get_recommendations_history(days, user_id=user_id)
        
        return jsonify({
            'success': True,
            'data': convert_to_python_types(df.to_dict('records')) if not df.empty else []
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# === Data Export APIs ===

@app.route('/api/export/csv', methods=['GET'])
def export_csv():
    """Export current data as CSV"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        user_state = _get_user_state(user_id)
        if user_state['df'] is None:
            return jsonify({'error': 'No data loaded'}), 400
        
        csv_data = user_state['df'].to_csv(index=False)
        
        return csv_data, 200, {
            'Content-Disposition': 'attachment; filename=training_data.csv',
            'Content-Type': 'text/csv'
        }
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/export/json', methods=['GET'])
def export_json():
    """Export current data as JSON"""
    try:
        user_id, error_response = _require_auth()
        if error_response:
            return error_response

        user_state = _get_user_state(user_id)
        if user_state['df'] is None:
            return jsonify({'error': 'No data loaded'}), 400
        
        data = convert_to_python_types(user_state['df'].to_dict('records'))
        
        return jsonify({
            'success': True,
            'data': data
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# === Error Handlers ===

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error', 'details': str(error)}), 500


if __name__ == '__main__':
    debug_mode = os.environ.get('LOADMIND_DEBUG', '0') == '1'
    app.run(debug=debug_mode, host='0.0.0.0', port=5000)
