# LoadMind Analytics

## 📱 Training Load Prediction & Optimization System

A comprehensive Python web application for analyzing, predicting, and optimizing training load based on smart device data. Built with Python and Flask for mobile-friendly web access.

## 🎯 Key Features

### 1. **Data Import & Management**
- Support for multiple formats: CSV, XLSX, JSON
- Drag-and-drop file upload
- Automatic data validation
- Preview and inspection tools

### 2. **Data Processing**
- Automatic data cleaning
- Missing value handling (mean, median, forward fill)
- Duplicate removal
- Anomaly detection and filtering
- Data normalization

### 3. **Training Analysis**
- Heart rate metrics (avg, max, min)
- Training duration tracking
- Activity metrics (steps, distance)
- Calorie calculation
- Training load computation
- Intensity distribution analysis
- Daily and weekly statistics

### 4. **Visualizations**
- Heart rate trends
- Daily workout duration
- Steps and distance tracking
- Calories burned charts
- Intensity distribution pie charts
- Training load histograms
- Correlation heatmaps

### 5. **Load Forecasting**
- Multiple ML models (Linear Regression, Random Forest, Gradient Boosting)
- Next session load prediction
- Multi-day forecasts (7, 14, 30 days)
- Model confidence metrics
- Load category prediction (Low/Medium/High)

### 6. **Smart Recommendations**
- Recovery optimization
- Intensity distribution guidance
- Volume adjustment suggestions
- Personalized training advice

### 7. **Data Storage**
- SQLite database for persistent storage
- Import history tracking
- Analysis results archiving
- Forecast history
- Recommendations log

## 📋 Requirements

### Data Format
The system works with training data containing:

**Required Fields:**
- `date` - Training date/time
- `heart_rate` - Heart rate in BPM
- `duration` - Training duration in minutes
- `steps` - Step count

**Optional Fields:**
- `distance` - Distance in kilometers
- `calories` - Calories burned
- `intensity` - Training intensity level
- `sleep` - Sleep duration
- `hrv` - Heart rate variability
- `pace` - Pace information

## 🚀 Getting Started

### Installation

1. **Clone or extract the project:**
   ```bash
   cd LoadMindAnalytics
   ```

2. **Create virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Deployment guide

If you want step-by-step deployment instructions for local or server setup, see [DEPLOYMENT.md](DEPLOYMENT.md).

### Running the Application

```bash
python app.py
```

The application will start at `http://localhost:5000` and is accessible from any device on your network.

### Using Demo Data

1. Open the application
2. Click "Get Started with Demo Data" on the home page
3. Preview the sample workout data
4. Explore all features

## 📊 Application Structure

```
LoadMindAnalytics/
├── app.py                    # Compatibility entrypoint (starts Flask app)
├── flask_app.py              # Main Flask web application
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── modules/
│   ├── __init__.py
│   ├── data_import.py        # Data loading functionality
│   ├── data_processing.py    # Data cleaning & validation
│   ├── analysis.py           # Training metrics & analysis
│   ├── visualization.py      # Charts & graphs
│   ├── forecasting.py        # ML-based load prediction
│   ├── recommendations.py    # Training recommendations
│   └── storage.py            # Database operations
└── data/
    ├── sample_workout_data.csv
    └── loadmind_analytics.db  # Created after first import
```

## 🔧 Configuration

Edit `config.py` to customize:
- Database path
- Supported file formats
- Required and optional fields
- Anomaly detection thresholds
- Load classification ranges

Example:
```python
# Anomaly detection thresholds
ANOMALY_THRESHOLDS = {
    'heart_rate_min': 30,
    'heart_rate_max': 220,
    'duration_max': 480,  # 8 hours
}

# Load categories
LOAD_THRESHOLDS = {
    'low': 40,
    'medium': 75,
    'high': 100
}
```

## 📈 Features in Detail

### Data Import Page
- Upload files in CSV, XLSX, or JSON format
- Load sample data for testing
- Validate data structure
- Preview data before processing

### Analysis Page
- View comprehensive training metrics
- Explore daily and weekly statistics
- Analyze heart rate trends
- Track activity progress
- Understand intensity distribution
- Monitor training load

### Forecasting Page
- Choose forecasting model
- Set forecast period (1, 7, 14, 30 days)
- View predicted load values
- See load categories
- Analyze model confidence

### Recommendations Page
- Get recovery suggestions
- Receive intensity advice
- Get volume recommendations
- Follow personalized guidance

### History Page
- View import history
- Access past analysis results
- Check forecast records
- Review recommendation history

## 💾 Data Storage

The system uses SQLite database with the following tables:
- `training_data` - Raw training records
- `analysis_results` - Calculated metrics
- `forecasts` - Model predictions
- `recommendations` - Generated advice
- `import_history` - File imports log

## 🤖 Forecasting Models

### Linear Regression
Simple and fast, good for linear trends.

### Random Forest
Captures non-linear patterns, handles complex relationships.

### Gradient Boosting
Advanced model for high accuracy predictions.

## 📊 Key Metrics

### Training Load
Calculated as:
```
Load = (Average HR - Resting HR) × Total Duration
```
Resting HR assumed as 60 BPM.

### Intensity Categories
- **Low**: HR < 120 BPM
- **Medium**: HR 120-155 BPM
- **High**: HR > 155 BPM

## 🔐 Privacy & Security

- All data stored locally on your device
- No cloud uploads (optional)
- SQLite database for secure storage
- No external API calls for analysis

## 🐛 Troubleshooting

### "Missing required fields" error
- Ensure your CSV has: `date`, `heart_rate`, `duration`, `steps`
- Check column names are lowercase
- Ensure data types are correct

### Forecast not generating
- Need at least 3 data points
- Check for missing values
- Verify date format is correct

### Database errors
- Delete `data/loadmind_analytics.db` and restart
- Ensure write permissions in the `data/` folder
- Check disk space availability

## 📚 Technology Stack

- **Python 3.8+** - Core language
- **Flask** - Web interface and REST API
- **Pandas** - Data manipulation
- **Scikit-learn** - Machine learning
- **Plotly** - Interactive visualizations
- **SQLite** - Data persistence
- **NumPy** - Numerical computing

## 🎓 Diploma Project Information

This system was developed according to master's degree requirements for an information system that provides:
- Data import from smart devices
- Data cleaning and validation
- Training activity analysis
- Load forecasting
- Recommendation generation
- User-friendly interface

## 🚀 Future Enhancements

- REST API for mobile apps
- Real-time data sync from smartwatches
- Advanced ML models (LSTM, XGBoost)
- Training plan generation
- Comparison of training periods
- Export functionality
- Multi-user support
- Cloud backup option

## 📞 Support

For issues or questions:
1. Check the README and application help pages
2. Review sample data format
3. Check logs for error messages
4. Verify all dependencies are installed

## 📄 License

This project is provided for educational purposes.

## ✨ Version

**LoadMind Analytics v1.0**

---

**Last Updated:** April 2026
**Status:** Production Ready MVP
