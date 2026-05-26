"""
Storage Module
Handles data persistence using SQLite
"""

import json
import sqlite3
import pandas as pd
from datetime import datetime
from typing import Dict, Optional
from config import DB_PATH
import os


class DataStorage:
    """Manages data persistence using SQLite"""
    
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._create_tables()
    
    def _get_connection(self):
        """Get database connection"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _column_exists(self, conn, table_name: str, column_name: str) -> bool:
        """Check whether a table has a specific column."""
        columns = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
        return any(col[1] == column_name for col in columns)

    def _ensure_user_columns(self, conn):
        """Backfill user_id columns for existing installations."""
        tables = [
            "training_data",
            "analysis_results",
            "forecasts",
            "recommendations",
            "import_history",
        ]
        for table_name in tables:
            if not self._column_exists(conn, table_name, "user_id"):
                conn.execute(f"ALTER TABLE {table_name} ADD COLUMN user_id INTEGER")

        user_columns = [
            ("role", "TEXT"),
            ("is_active", "INTEGER"),
            ("height_cm", "REAL"),
            ("weight_kg", "REAL"),
            ("age", "INTEGER"),
            ("sex", "TEXT"),
            ("blood_pressure_systolic", "INTEGER"),
            ("blood_pressure_diastolic", "INTEGER"),
            ("resting_heart_rate", "REAL"),
            ("hrv_baseline", "REAL"),
            ("updated_at", "TIMESTAMP"),
        ]
        for column_name, column_type in user_columns:
            if not self._column_exists(conn, "users", column_name):
                conn.execute(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}")

        if self._column_exists(conn, "users", "role"):
            conn.execute("UPDATE users SET role = COALESCE(role, 'user')")
        if self._column_exists(conn, "users", "is_active"):
            conn.execute("UPDATE users SET is_active = COALESCE(is_active, 1)")

    def _ensure_training_columns(self, conn):
        """Backfill workout columns for existing installations."""
        training_columns = [
            ("workout_name", "TEXT"),
            ("activity_type", "TEXT"),
            ("source", "TEXT"),
            ("notes", "TEXT"),
        ]
        for column_name, column_type in training_columns:
            if not self._column_exists(conn, "training_data", column_name):
                conn.execute(f"ALTER TABLE training_data ADD COLUMN {column_name} {column_type}")

    def _ensure_default_admin(self, conn):
        """Promote the first user to admin when no active admin exists."""
        existing_admin = conn.execute(
            "SELECT 1 FROM users WHERE role = 'admin' AND COALESCE(is_active, 1) = 1 LIMIT 1"
        ).fetchone()
        if existing_admin:
            return

        row = conn.execute(
            "SELECT id FROM users ORDER BY created_at ASC, id ASC LIMIT 1"
        ).fetchone()
        if row:
            conn.execute("UPDATE users SET role = 'admin', is_active = COALESCE(is_active, 1) WHERE id = ?", (row[0],))
    
    def _create_tables(self):
        """Create database tables if they don't exist"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Training data table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS training_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                date TIMESTAMP NOT NULL,
                workout_name TEXT,
                activity_type TEXT,
                heart_rate REAL,
                duration REAL,
                steps INTEGER,
                distance REAL,
                calories REAL,
                intensity TEXT,
                source TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                height_cm REAL,
                weight_kg REAL,
                age INTEGER,
                sex TEXT,
                blood_pressure_systolic INTEGER,
                blood_pressure_diastolic INTEGER,
                resting_heart_rate REAL,
                hrv_baseline REAL,
                updated_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Analysis results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                analysis_date DATE NOT NULL,
                metric_name TEXT NOT NULL,
                metric_value REAL NOT NULL,
                period_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Forecasts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS forecasts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                forecast_date DATE NOT NULL,
                predicted_load REAL NOT NULL,
                load_category TEXT,
                model_type TEXT,
                confidence REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Recommendations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                recommendation_date DATE NOT NULL,
                recommendation_type TEXT NOT NULL,
                recommendation_text TEXT NOT NULL,
                priority TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Import history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS import_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                file_name TEXT NOT NULL,
                file_size INTEGER,
                record_count INTEGER,
                status TEXT,
                import_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Activity logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor_user_id INTEGER,
                action TEXT NOT NULL,
                target_user_id INTEGER,
                details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        self._ensure_user_columns(conn)
        self._ensure_training_columns(conn)
        self._ensure_default_admin(conn)
        
        conn.commit()
        conn.close()

    def create_user(self, username: str, email: str, password_hash: str, role: str = 'user', is_active: int = 1) -> int:
        """Create a new user account and return user id."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, email, password_hash, role, is_active) VALUES (?, ?, ?, ?, ?)",
            (username, email, password_hash, role, is_active),
        )
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id

    def has_admin_user(self) -> bool:
        """Return whether an active admin exists."""
        conn = self._get_connection()
        row = conn.execute(
            "SELECT 1 FROM users WHERE role = 'admin' AND COALESCE(is_active, 1) = 1 LIMIT 1"
        ).fetchone()
        conn.close()
        return row is not None

    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Return user record by email."""
        conn = self._get_connection()
        row = conn.execute(
            "SELECT id, username, email, password_hash, role, is_active, created_at, updated_at FROM users WHERE email = ?",
            (email,),
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Return user record by id."""
        conn = self._get_connection()
        row = conn.execute(
            "SELECT id, username, email, role, is_active, height_cm, weight_kg, age, sex, blood_pressure_systolic, blood_pressure_diastolic, resting_heart_rate, hrv_baseline, updated_at, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        conn.close()
        return dict(row) if row else None

    def update_user_profile(self, user_id: int, profile_data: Dict) -> Optional[Dict]:
        """Update editable user profile fields and return the refreshed user."""
        allowed_fields = {
            'username',
            'email',
            'height_cm',
            'weight_kg',
            'age',
            'sex',
            'blood_pressure_systolic',
            'blood_pressure_diastolic',
            'resting_heart_rate',
            'hrv_baseline',
        }

        updates = {key: value for key, value in profile_data.items() if key in allowed_fields}
        if not updates:
            return self.get_user_by_id(user_id)

        updates['id'] = user_id
        set_clause = ', '.join(f"{key} = :{key}" for key in updates.keys() if key != 'id')
        if not set_clause:
            return self.get_user_by_id(user_id)

        updates['updated_at'] = datetime.now().isoformat()

        conn = self._get_connection()
        try:
            conn.execute(
                f"UPDATE users SET {set_clause} WHERE id = :id",
                updates,
            )
            conn.commit()
        finally:
            conn.close()

        return self.get_user_by_id(user_id)

    def update_user_admin_fields(self, user_id: int, profile_data: Dict) -> Optional[Dict]:
        """Update profile and admin fields for a user."""
        allowed_fields = {
            'username',
            'email',
            'role',
            'is_active',
            'height_cm',
            'weight_kg',
            'age',
            'sex',
            'blood_pressure_systolic',
            'blood_pressure_diastolic',
            'resting_heart_rate',
            'hrv_baseline',
        }

        updates = {key: value for key, value in profile_data.items() if key in allowed_fields}
        if not updates:
            return self.get_user_by_id(user_id)

        updates['id'] = user_id
        set_clause = ', '.join(f"{key} = :{key}" for key in updates.keys() if key != 'id')
        if not set_clause:
            return self.get_user_by_id(user_id)

        updates['updated_at'] = datetime.now().isoformat()

        conn = self._get_connection()
        try:
            conn.execute(
                f"UPDATE users SET {set_clause} WHERE id = :id",
                updates,
            )
            conn.commit()
        finally:
            conn.close()

        return self.get_user_by_id(user_id)

    def get_all_users(self) -> pd.DataFrame:
        """Return all users for administrative views."""
        conn = self._get_connection()
        df = pd.read_sql_query(
            "SELECT id, username, email, role, is_active, height_cm, weight_kg, age, sex, blood_pressure_systolic, blood_pressure_diastolic, resting_heart_rate, hrv_baseline, created_at, updated_at FROM users ORDER BY created_at DESC",
            conn,
        )
        conn.close()
        return df

    def delete_user(self, user_id: int) -> bool:
        """Delete a user and their owned data."""
        conn = self._get_connection()
        try:
            for table_name in ["training_data", "analysis_results", "forecasts", "recommendations", "import_history"]:
                conn.execute(f"DELETE FROM {table_name} WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            return True
        except Exception as exc:
            print(f"Error deleting user: {exc}")
            return False
        finally:
            conn.close()

    def log_activity(
        self,
        actor_user_id: Optional[int],
        action: str,
        target_user_id: Optional[int] = None,
        details: Optional[object] = None,
    ) -> bool:
        """Persist an activity event for audit/monitoring."""
        conn = self._get_connection()
        try:
            details_text = None
            if details is not None:
                if isinstance(details, str):
                    details_text = details
                else:
                    details_text = json.dumps(details, ensure_ascii=False, default=str)

            conn.execute(
                '''
                    INSERT INTO activity_logs (actor_user_id, action, target_user_id, details)
                    VALUES (?, ?, ?, ?)
                ''',
                (actor_user_id, action, target_user_id, details_text),
            )
            conn.commit()
            return True
        except Exception as exc:
            print(f"Error logging activity: {exc}")
            return False
        finally:
            conn.close()

    def get_activity_logs(self, limit: int = 100) -> pd.DataFrame:
        """Return recent activity logs."""
        conn = self._get_connection()
        df = pd.read_sql_query(
            '''
                SELECT al.id, al.actor_user_id, al.action, al.target_user_id, al.details, al.created_at,
                       actor.username AS actor_username,
                       target.username AS target_username
                FROM activity_logs al
                LEFT JOIN users actor ON actor.id = al.actor_user_id
                LEFT JOIN users target ON target.id = al.target_user_id
                ORDER BY al.created_at DESC, al.id DESC
                LIMIT ?
            ''',
            conn,
            params=(limit,),
        )
        conn.close()
        return df
    
    def save_training_data(self, df: pd.DataFrame, user_id: Optional[int] = None) -> int:
        """
        Save training data to database
        
        Args:
            df: DataFrame with training data
            
        Returns:
            Number of records inserted
        """
        conn = self._get_connection()
        
        records_inserted = 0
        for _, row in df.iterrows():
            try:
                date_value = row.get('date')
                if isinstance(date_value, pd.Timestamp):
                    date_value = date_value.isoformat()

                def _to_native(value):
                    if isinstance(value, pd.Timestamp):
                        return value.isoformat()
                    if pd.isna(value):
                        return None
                    if hasattr(value, 'item'):
                        try:
                            return value.item()
                        except Exception:
                            return value
                    return value

                conn.execute('''
                    INSERT INTO training_data (user_id, date, workout_name, activity_type, heart_rate, duration, steps, distance, calories, intensity, source, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    user_id,
                    date_value,
                    _to_native(row.get('workout_name')),
                    _to_native(row.get('activity_type')),
                    _to_native(row.get('heart_rate')),
                    _to_native(row.get('duration')),
                    _to_native(row.get('steps')),
                    _to_native(row.get('distance')),
                    _to_native(row.get('calories')),
                    _to_native(row.get('intensity')),
                    _to_native(row.get('source')),
                    _to_native(row.get('notes')),
                ))
                records_inserted += 1
            except Exception as e:
                print(f"Error inserting record: {e}")
        
        conn.commit()
        conn.close()
        
        return records_inserted
    
    def save_analysis_results(
        self,
        analysis: Dict,
        period_name: str = "Custom Period",
        user_id: Optional[int] = None,
    ) -> int:
        """
        Save analysis results to database
        
        Args:
            analysis: Dictionary with analysis results
            period_name: Name of the analysis period
            
        Returns:
            Number of records inserted
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        today = datetime.now().date()
        records_inserted = 0
        
        # Flatten analysis dictionary and save individual metrics
        for key, value in analysis.items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    try:
                        cursor.execute('''
                            INSERT INTO analysis_results (user_id, analysis_date, metric_name, metric_value, period_name)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (user_id, today, f"{key}_{sub_key}", sub_value, period_name))
                        records_inserted += 1
                    except:
                        pass
            elif isinstance(value, (int, float)):
                try:
                    cursor.execute('''
                        INSERT INTO analysis_results (user_id, analysis_date, metric_name, metric_value, period_name)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (user_id, today, key, value, period_name))
                    records_inserted += 1
                except:
                    pass
        
        conn.commit()
        conn.close()
        
        return records_inserted
    
    def save_forecast(
        self,
        predicted_load: float,
        load_category: str,
        model_type: str = "linear",
        user_id: Optional[int] = None,
    ) -> bool:
        """
        Save forecast to database
        
        Args:
            predicted_load: Predicted load value
            load_category: Load category (Low/Medium/High)
            model_type: Type of forecasting model used
            
        Returns:
            Success status
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO forecasts (user_id, forecast_date, predicted_load, load_category, model_type)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, datetime.now().date(), predicted_load, load_category, model_type))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving forecast: {e}")
            return False
    
    def save_recommendation(
        self,
        recommendation_type: str,
        recommendation_text: str,
        priority: str = "Normal",
        user_id: Optional[int] = None,
    ) -> bool:
        """
        Save recommendation to database
        
        Args:
            recommendation_type: Type of recommendation (recovery, intensity, volume, etc.)
            recommendation_text: Recommendation text
            priority: Priority level
            
        Returns:
            Success status
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO recommendations (user_id, recommendation_date, recommendation_type, recommendation_text, priority)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, datetime.now().date(), recommendation_type, recommendation_text, priority))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving recommendation: {e}")
            return False
    
    def save_import_history(
        self,
        file_name: str,
        file_size: int,
        record_count: int,
        status: str = "success",
        user_id: Optional[int] = None,
    ) -> bool:
        """
        Save file import history
        
        Args:
            file_name: Name of imported file
            file_size: Size of file in bytes
            record_count: Number of records imported
            status: Import status (success/failed)
            
        Returns:
            Success status
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO import_history (user_id, file_name, file_size, record_count, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, file_name, file_size, record_count, status))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error saving import history: {e}")
            return False
    
    def get_stored_data(self, days: int = 30, user_id: Optional[int] = None) -> pd.DataFrame:
        """
        Retrieve stored training data
        
        Args:
            days: Number of days of data to retrieve
            
        Returns:
            DataFrame with training data
        """
        conn = self._get_connection()
        
        if user_id is None:
            query = '''
                SELECT * FROM training_data 
                WHERE date >= datetime('now', ?)
                ORDER BY date DESC
            '''
            params = (f'-{days} days',)
        else:
            query = '''
                SELECT * FROM training_data 
                WHERE user_id = ? AND date >= datetime('now', ?)
                ORDER BY date DESC
            '''
            params = (user_id, f'-{days} days')

        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        return df
    
    def get_analysis_history(self, days: int = 30, user_id: Optional[int] = None) -> pd.DataFrame:
        """Get analysis results history"""
        conn = self._get_connection()
        
        if user_id is None:
            query = '''
                SELECT * FROM analysis_results
                WHERE analysis_date >= date('now', ?)
                ORDER BY analysis_date DESC
            '''
            params = (f'-{days} days',)
        else:
            query = '''
                SELECT * FROM analysis_results
                WHERE user_id = ? AND analysis_date >= date('now', ?)
                ORDER BY analysis_date DESC
            '''
            params = (user_id, f'-{days} days')

        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        return df
    
    def get_forecast_history(self, days: int = 30, user_id: Optional[int] = None) -> pd.DataFrame:
        """Get forecast history"""
        conn = self._get_connection()
        
        if user_id is None:
            query = '''
                SELECT * FROM forecasts
                WHERE forecast_date >= date('now', ?)
                ORDER BY forecast_date DESC
            '''
            params = (f'-{days} days',)
        else:
            query = '''
                SELECT * FROM forecasts
                WHERE user_id = ? AND forecast_date >= date('now', ?)
                ORDER BY forecast_date DESC
            '''
            params = (user_id, f'-{days} days')

        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        return df
    
    def get_recommendations_history(self, days: int = 30, user_id: Optional[int] = None) -> pd.DataFrame:
        """Get recommendations history"""
        conn = self._get_connection()
        
        if user_id is None:
            query = '''
                SELECT * FROM recommendations
                WHERE recommendation_date >= date('now', ?)
                ORDER BY recommendation_date DESC
            '''
            params = (f'-{days} days',)
        else:
            query = '''
                SELECT * FROM recommendations
                WHERE user_id = ? AND recommendation_date >= date('now', ?)
                ORDER BY recommendation_date DESC
            '''
            params = (user_id, f'-{days} days')

        df = pd.read_sql_query(query, conn, params=params)
        conn.close()

        return df

    def get_import_history(self, days: int = 30, user_id: Optional[int] = None) -> pd.DataFrame:
        """Get import history."""
        conn = self._get_connection()
        if user_id is None:
            query = '''
                SELECT * FROM import_history
                WHERE import_date >= datetime('now', ?)
                ORDER BY import_date DESC
            '''
            params = (f'-{days} days',)
        else:
            query = '''
                SELECT * FROM import_history
                WHERE user_id = ? AND import_date >= datetime('now', ?)
                ORDER BY import_date DESC
            '''
            params = (user_id, f'-{days} days')

        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        
        return df
    
    def clear_data(self, table_name: str) -> bool:
        """Clear all data from a specific table"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(f'DELETE FROM {table_name}')
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error clearing data: {e}")
            return False
    
    def export_data(self, output_path: str) -> bool:
        """Export all stored data to CSV"""
        try:
            training_data = self.get_stored_data(days=365)
            if not training_data.empty:
                training_data.to_csv(os.path.join(output_path, 'training_data.csv'), index=False)
            
            return True
        except Exception as e:
            print(f"Error exporting data: {e}")
            return False
