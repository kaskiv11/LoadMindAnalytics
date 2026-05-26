"""
Data Import Module
Handles loading and importing data from various formats (CSV, XLSX, JSON)
"""

import pandas as pd
import json
from pathlib import Path
from typing import Tuple, Optional


class DataImporter:
    """Handles data import from various file formats"""
    
    SUPPORTED_FORMATS = ['csv', 'xlsx', 'json']
    
    @staticmethod
    def load_csv(file_path: str) -> pd.DataFrame:
        """Load data from CSV file"""
        try:
            df = pd.read_csv(file_path)
            return df
        except Exception as e:
            raise ValueError(f"Error loading CSV file: {str(e)}")
    
    @staticmethod
    def load_xlsx(file_path: str) -> pd.DataFrame:
        """Load data from XLSX file"""
        try:
            df = pd.read_excel(file_path)
            return df
        except Exception as e:
            raise ValueError(f"Error loading XLSX file: {str(e)}")
    
    @staticmethod
    def load_json(file_path: str) -> pd.DataFrame:
        """Load data from JSON file"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            df = pd.DataFrame(data)
            return df
        except Exception as e:
            raise ValueError(f"Error loading JSON file: {str(e)}")
    
    @staticmethod
    def load_file(file_path: str) -> Tuple[pd.DataFrame, str]:
        """
        Load file based on extension
        
        Args:
            file_path: Path to the file
            
        Returns:
            Tuple of (DataFrame, message)
        """
        file_ext = Path(file_path).suffix.lower().strip('.')
        
        if file_ext not in DataImporter.SUPPORTED_FORMATS:
            raise ValueError(f"Unsupported file format: {file_ext}")
        
        if file_ext == 'csv':
            df = DataImporter.load_csv(file_path)
        elif file_ext == 'xlsx':
            df = DataImporter.load_xlsx(file_path)
        elif file_ext == 'json':
            df = DataImporter.load_json(file_path)
        
        return df, f"Successfully loaded {len(df)} records from file"
    
    @staticmethod
    def import_from_uploaded_file(uploaded_file):
        """
        Import data from an uploaded file-like object.
        
        Args:
            uploaded_file: File-like object with a name attribute
            
        Returns:
            Tuple of (DataFrame, message)
        """
        try:
            filename = getattr(uploaded_file, 'filename', None) or getattr(uploaded_file, 'name', '')
            file_ext = Path(str(filename)).suffix.lower().strip('.')

            if file_ext not in DataImporter.SUPPORTED_FORMATS and file_ext != 'xls':
                raise ValueError(f"Unsupported file format: {file_ext or 'unknown'}")
            
            if file_ext == 'csv':
                df = pd.read_csv(uploaded_file)
            elif file_ext in ['xlsx', 'xls']:
                df = pd.read_excel(uploaded_file)
            elif file_ext == 'json':
                df = pd.read_json(uploaded_file)
            else:
                raise ValueError(f"Unsupported file format: {file_ext}")
            
            return df, f"Successfully loaded {len(df)} records"
        except Exception as e:
            raise ValueError(f"Error importing file: {str(e)}")
    
    @staticmethod
    def preview_data(df: pd.DataFrame, rows: int = 5) -> pd.DataFrame:
        """Preview first N rows of data"""
        return df.head(rows)
