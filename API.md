# LoadMind Analytics - REST API Documentation

## 🔗 API Overview

**Base URL:** `http://localhost:5000/api`

**Response Format:** JSON

**Content-Type:** `application/json`

---

## 📋 Table of Contents

1. [Health Check](#health-check)
2. [Data Import](#data-import)
3. [Analysis](#analysis)
4. [Forecasting](#forecasting)
5. [Recommendations](#recommendations)
6. [History](#history)
7. [Export](#export)
8. [Error Handling](#error-handling)

---

## Health Check

### GET /api/health

Check if the system is running.

**Request:**
```bash
curl http://localhost:5000/api/health
```

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2024-03-15T14:30:00.000000",
  "database": true
}
```

**Status Codes:**
- `200 OK` - System is healthy

---

## Data Import

### POST /api/upload

Upload and process a training data file.

**Request:**
```bash
curl -X POST \
  -F "file=@training_data.csv" \
  http://localhost:5000/api/upload
```

**URL Parameters:**
- None

**Form Data:**
- `file` (file) - CSV, XLSX, or JSON file

**Response:**
```json
{
  "success": true,
  "message": "Successfully loaded 20 records",
  "records": 20,
  "columns": ["date", "heart_rate", "duration", "steps", "distance", "calories"]
}
```

**Error Response:**
```json
{
  "error": "Missing required fields: heart_rate"
}
```

**Status Codes:**
- `200 OK` - File uploaded successfully
- `400 Bad Request` - Invalid file or missing fields
- `500 Internal Server Error` - Processing error

---

### GET /api/load-sample

Load built-in sample data for testing.

**Request:**
```bash
curl http://localhost:5000/api/load-sample
```

**Response:**
```json
{
  "success": true,
  "message": "Loaded 20 sample records",
  "records": 20,
  "columns": ["date", "heart_rate", "duration", "steps", "distance", "calories"],
  "preview": [
    {
      "date": "2024-03-01",
      "heart_rate": 120,
      "duration": 45,
      "steps": 5200,
      "distance": 4.2,
      "calories": 350
    }
  ]
}
```

**Status Codes:**
- `200 OK` - Sample data loaded
- `500 Internal Server Error` - Loading error

---

## Analysis

### GET /api/analysis

Get comprehensive training analysis.

**Request:**
```bash
curl http://localhost:5000/api/analysis
```

**Required:**
- Data must be loaded first (via upload or load-sample)

**Response:**
```json
{
  "success": true,
  "analysis": {
    "period": "Current Dataset",
    "sessions": 20,
    "total_duration": 900,
    "avg_duration": 45,
    "heart_rate": {
      "avg": 125.5,
      "max": 145,
      "min": 110
    },
    "steps": {
      "total": 145000,
      "avg": 7250
    },
    "distance": {
      "total": 115.8,
      "avg": 5.79
    },
    "calories": {
      "total": 9500,
      "avg": 475
    },
    "training_load": 8975,
    "intensity_distribution": {
      "low": 5,
      "medium": 10,
      "high": 5
    }
  }
}
```

**Status Codes:**
- `200 OK` - Analysis successful
- `400 Bad Request` - No data loaded
- `500 Internal Server Error` - Analysis error

---

### GET /api/daily-stats

Get daily aggregated statistics.

**Request:**
```bash
curl http://localhost:5000/api/daily-stats
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "date": "2024-03-01",
      "total_duration": 90,
      "avg_heart_rate": 125,
      "total_steps": 8500,
      "total_distance": 6.8,
      "total_calories": 520
    }
  ]
}
```

**Status Codes:**
- `200 OK` - Stats retrieved
- `400 Bad Request` - No data loaded
- `500 Internal Server Error` - Error

---

### GET /api/weekly-stats

Get weekly aggregated statistics.

**Request:**
```bash
curl http://localhost:5000/api/weekly-stats
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "year": 2024,
      "week": 10,
      "total_duration": 450,
      "avg_heart_rate": 128,
      "total_steps": 65000,
      "total_distance": 52.4,
      "total_calories": 4200
    }
  ]
}
```

**Status Codes:**
- `200 OK` - Weekly stats retrieved
- `400 Bad Request` - No data loaded
- `500 Internal Server Error` - Error

---

## Forecasting

### POST /api/forecast

Generate training load forecast.

**Request:**
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "model": "linear",
    "days": 7
  }' \
  http://localhost:5000/api/forecast
```

**Request Parameters:**
- `model` (string) - ML model: `linear`, `random_forest`, or `gradient_boost`
- `days` (integer) - Forecast period: 1, 7, 14, or 30

**Response:**
```json
{
  "success": true,
  "next_load": {
    "predicted_load": 1250.5,
    "load_category": "Medium"
  },
  "forecasts": [
    {
      "day": 1,
      "predicted_load": 1250.5,
      "load_category": "Medium"
    }
  ],
  "model": {
    "model_type": "linear",
    "r_squared": 0.856,
    "features": ["avg_hr", "avg_duration", "avg_steps", "avg_calories", "day_of_week"]
  },
  "r_squared": 0.856
}
```

**Status Codes:**
- `200 OK` - Forecast generated
- `400 Bad Request` - Insufficient data (< 3 records)
- `500 Internal Server Error` - Forecast error

---

## Recommendations

### GET /api/recommendations

Get personalized training recommendations.

**Request:**
```bash
curl http://localhost:5000/api/recommendations
```

**Response:**
```json
{
  "success": true,
  "recovery": [
    "Your recent heart rates are very high. Consider adding more recovery days.",
    "You've had 6 sessions this week. Consider taking a rest day."
  ],
  "intensity": [
    "You're doing a lot of high-intensity training. Mix in more moderate-intensity sessions.",
    "Most of your training is low-intensity. Gradually increase intensity for better gains."
  ],
  "volume": [
    "Great! You're averaging 5,000-10,000 steps. Try to increase to 10,000.",
    "Good! You're averaging 30-60 minutes. Try to reach 60 minutes for optimal health."
  ],
  "recovery_days": 1
}
```

**Status Codes:**
- `200 OK` - Recommendations retrieved
- `400 Bad Request` - No data loaded
- `500 Internal Server Error` - Error

---

### POST /api/save-recommendation

Save a recommendation to history.

**Request:**
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "type": "recovery",
    "text": "Take 1 rest day this week",
    "priority": "High"
  }' \
  http://localhost:5000/api/save-recommendation
```

**Request Parameters:**
- `type` (string) - Type: recovery, intensity, volume, load
- `text` (string) - Recommendation text
- `priority` (string) - Priority: Low, Normal, High

**Response:**
```json
{
  "success": true,
  "message": "Recommendation saved"
}
```

**Status Codes:**
- `200 OK` - Saved
- `500 Internal Server Error` - Error

---

## History

### GET /api/history/imports

Get file import history.

**Request:**
```bash
curl "http://localhost:5000/api/history/imports?days=30"
```

**Query Parameters:**
- `days` (integer) - Number of days (default: 30)

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "file_name": "sample_workout_data.csv",
      "file_size": 2048,
      "record_count": 20,
      "status": "success",
      "import_date": "2024-03-15T14:30:00"
    }
  ]
}
```

---

### GET /api/history/analysis

Get analysis results history.

**Request:**
```bash
curl "http://localhost:5000/api/history/analysis?days=30"
```

**Query Parameters:**
- `days` (integer) - Number of days (default: 30)

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "analysis_date": "2024-03-15",
      "metric_name": "sessions",
      "metric_value": 5,
      "period_name": "Current Dataset"
    }
  ]
}
```

---

### GET /api/history/forecasts

Get forecast history.

**Request:**
```bash
curl "http://localhost:5000/api/history/forecasts?days=30"
```

**Query Parameters:**
- `days` (integer) - Number of days (default: 30)

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "forecast_date": "2024-03-15",
      "predicted_load": 1250.5,
      "load_category": "Medium",
      "model_type": "linear",
      "confidence": 0.856
    }
  ]
}
```

---

### GET /api/history/recommendations

Get recommendations history.

**Request:**
```bash
curl "http://localhost:5000/api/history/recommendations?days=30"
```

**Query Parameters:**
- `days` (integer) - Number of days (default: 30)

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "recommendation_date": "2024-03-15",
      "recommendation_type": "recovery",
      "recommendation_text": "Take 1 rest day this week",
      "priority": "High"
    }
  ]
}
```

---

## Export

### GET /api/export/csv

Export current data as CSV file.

**Request:**
```bash
curl http://localhost:5000/api/export/csv > exported_data.csv
```

**Response:**
CSV file (text/csv)

**Status Codes:**
- `200 OK` - File exported
- `400 Bad Request` - No data loaded
- `500 Internal Server Error` - Export error

---

### GET /api/export/json

Export current data as JSON.

**Request:**
```bash
curl http://localhost:5000/api/export/json
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "date": "2024-03-01",
      "heart_rate": 120,
      "duration": 45,
      "steps": 5200,
      "distance": 4.2,
      "calories": 350
    }
  ]
}
```

**Status Codes:**
- `200 OK` - JSON exported
- `400 Bad Request` - No data loaded
- `500 Internal Server Error` - Export error

---

## Error Handling

### Standard Error Response

All endpoints return errors in this format:

```json
{
  "error": "Description of the error"
}
```

### Common HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 400 | Bad Request - Invalid parameters |
| 404 | Not Found - Endpoint doesn't exist |
| 500 | Internal Server Error - Server error |

### Common Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| No data loaded | No file uploaded | Upload file via /api/upload or /api/load-sample |
| Missing required fields | File structure invalid | Check file has: date, heart_rate, duration, steps |
| Unsupported file format | Wrong file type | Use CSV, XLSX, or JSON |
| Need at least 3 data points | Insufficient data | Upload more records |

---

## 🔄 Workflow Example

```javascript
// 1. Load sample data
GET /api/load-sample

// 2. Get analysis
GET /api/analysis

// 3. Generate forecast
POST /api/forecast
{
  "model": "linear",
  "days": 7
}

// 4. Get recommendations
GET /api/recommendations

// 5. Save recommendation
POST /api/save-recommendation
{
  "type": "recovery",
  "text": "Rest today"
}

// 6. Export results
GET /api/export/json
```

---

## 🧪 Testing with cURL

### Load Sample Data
```bash
curl http://localhost:5000/api/load-sample
```

### Get Analysis
```bash
curl http://localhost:5000/api/analysis
```

### Generate Forecast
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"model":"linear","days":7}' \
  http://localhost:5000/api/forecast
```

### Get Recommendations
```bash
curl http://localhost:5000/api/recommendations
```

### Export as JSON
```bash
curl http://localhost:5000/api/export/json | jq .
```

---

## 📝 Notes

- All timestamps are in ISO 8601 format
- All numeric values are floating-point (JSON)
- Dates should be formatted as YYYY-MM-DD
- All endpoints require data to be loaded first (except /health)

---

**API Version:** 1.0
**Last Updated:** April 2026
