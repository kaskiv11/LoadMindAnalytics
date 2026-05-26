# Sample Data Format Guide

## Overview

LoadMind Analytics accepts training data in **CSV, XLSX, and JSON** formats. This document specifies the expected structure and provides examples for each format.

---

## Data Fields

### Required Fields (Must be present)

| Field | Type | Range | Unit | Description |
|-------|------|-------|------|-------------|
| **date** | Date/DateTime | Any | - | Training session date/time (YYYY-MM-DD or YYYY-MM-DD HH:MM:SS) |
| **heart_rate** | Numeric | 30-220 | BPM | Average or peak heart rate during session |
| **duration** | Numeric | 1-480 | Minutes | Training session duration |
| **steps** | Integer | 0+ | Count | Number of steps during session |

### Optional Fields (Enhance analysis)

| Field | Type | Range | Unit | Description |
|-------|------|-------|------|-------------|
| **distance** | Numeric | 0+ | km | Distance covered |
| **calories** | Numeric | 0+ | kcal | Calories burned |
| **intensity** | Text | low/medium/high | - | Self-reported intensity |
| **sleep** | Numeric | 0-24 | hours | Sleep duration (previous night) |
| **hrv** | Numeric | 0-200 | ms | Heart Rate Variability |
| **pace** | Numeric | 0+ | min/km | Average pace |
| **recovery_time** | Numeric | 0-1440 | minutes | Time to reach resting HR |

---

## Format Examples

### 1. CSV Format

**File: workout_data.csv**

```csv
date,heart_rate,duration,steps,distance,calories,intensity
2024-03-01,120,45,5200,4.2,350,medium
2024-03-02,135,60,8500,6.8,520,high
2024-03-03,110,30,3100,2.5,220,low
2024-03-04,125,50,6200,5.0,400,medium
2024-03-05,140,75,9800,7.9,650,high
2024-03-06,98,0,2000,1.6,100,low
2024-03-07,130,55,7100,5.7,450,medium
```

**Notes:**
- Use comma as delimiter
- First row should contain column names (lowercase)
- Date format: YYYY-MM-DD or YYYY-MM-DD HH:MM:SS
- No special characters in column names
- Use UTF-8 encoding

---

### 2. XLSX Format

**File: workout_data.xlsx**

| date | heart_rate | duration | steps | distance | calories | intensity |
|------|-----------|----------|-------|----------|----------|-----------|
| 2024-03-01 | 120 | 45 | 5200 | 4.2 | 350 | medium |
| 2024-03-02 | 135 | 60 | 8500 | 6.8 | 520 | high |
| 2024-03-03 | 110 | 30 | 3100 | 2.5 | 220 | low |

**Notes:**
- Column headers in first row
- Use standard Excel format (.xlsx)
- Data types automatically detected
- Supports multiple sheets (uses first sheet)

---

### 3. JSON Format

**File: workout_data.json**

```json
[
  {
    "date": "2024-03-01",
    "heart_rate": 120,
    "duration": 45,
    "steps": 5200,
    "distance": 4.2,
    "calories": 350,
    "intensity": "medium"
  },
  {
    "date": "2024-03-02",
    "heart_rate": 135,
    "duration": 60,
    "steps": 8500,
    "distance": 6.8,
    "calories": 520,
    "intensity": "high"
  },
  {
    "date": "2024-03-03",
    "heart_rate": 110,
    "duration": 30,
    "steps": 3100,
    "distance": 2.5,
    "calories": 220,
    "intensity": "low"
  }
]
```

**Notes:**
- Array of objects format
- Each object is one training session
- UTF-8 encoding with proper JSON syntax

---

## Data Validation Rules

The system will validate data against these rules:

### Heart Rate
- **Valid Range:** 30 - 220 BPM
- **Expected Values:** 60 - 200 BPM (typical training)
- **Sample:** 130

### Duration
- **Valid Range:** 1 - 480 minutes (0 - 8 hours)
- **Typical Range:** 20 - 120 minutes
- **Sample:** 45

### Steps
- **Valid Range:** 0 - 100,000+ steps
- **Typical Range:** 1,000 - 50,000 steps
- **Sample:** 8500

### Distance
- **Valid Range:** 0 - 100+ km
- **Typical Range:** 1 - 50 km
- **Sample:** 4.2

### Calories
- **Valid Range:** 0 - 5,000+ kcal
- **Typical Range:** 100 - 1,500 kcal
- **Sample:** 450

### Date
- **Valid Formats:**
  - YYYY-MM-DD (2024-03-01)
  - YYYY-MM-DD HH:MM:SS (2024-03-01 14:30:00)
  - DD/MM/YYYY (01/03/2024)
- **Sample:** 2024-03-01

---

## Common Data Sources

### Smartwatch Data
Export from:
- **Apple Watch:** Health app → Share
- **Garmin:** Garmin Connect → Export
- **Fitbit:** Fitbit app → Download Data
- **Samsung Galaxy Watch:** Samsung Health
- **Xiaomi Mi Band:** Mi Fit app

Save as CSV and ensure required columns exist.

### Fitness App Data
- **Strava:** Activities → Export
- **MyFitnessPal:** Export nutrition and exercise data
- **Google Fit:** Export data as CSV
- **Runkeeper:** Export workouts

### Manual Entry
Create a spreadsheet with columns:
- date
- heart_rate
- duration
- steps

Then save as CSV or XLSX.

---

## Data Cleaning Guidelines

### Before Upload
✅ DO:
- Use consistent date formats
- Include all required columns
- Use lowercase column names
- Remove empty rows
- Use numeric values for numbers
- Keep file size under 10 MB

❌ DON'T:
- Use special characters in column names
- Mix different date formats
- Include headers mid-file
- Use commas in CSV values
- Left columns empty
- Use text for numeric fields

### The App Will Do:
- Fill missing numeric values with mean
- Remove exact duplicates
- Filter anomalies (e.g., HR > 220)
- Normalize date formats
- Handle decimal places

---

## Useful Calculations (If needed)

### Distance from Steps
```
Distance (km) = Steps / 1300  # Approximate
```

### Calories Estimation
```
Calories = Duration × 8  # Light activity estimate
Calories = Duration × 15  # Moderate activity estimate
Calories = Duration × 20  # Intense activity estimate
```

### Heart Rate Zones
```
Resting: < 80 BPM
Aerobic: 80-130 BPM
Anaerobic: 130-180 BPM
Max: 180+ BPM
```

---

## Example Complete Dataset

**Minimal (with only required fields):**
```csv
date,heart_rate,duration,steps
2024-03-01,120,45,5200
2024-03-02,135,60,8500
2024-03-03,110,30,3100
```

**Standard (with optional fields):**
```csv
date,heart_rate,duration,steps,distance,calories
2024-03-01,120,45,5200,4.2,350
2024-03-02,135,60,8500,6.8,520
2024-03-03,110,30,3100,2.5,220
```

**Full (with all fields):**
```csv
date,heart_rate,duration,steps,distance,calories,intensity,sleep,hrv,pace
2024-03-01,120,45,5200,4.2,350,medium,8.5,45,0.52
2024-03-02,135,60,8500,6.8,520,high,7.2,42,0.42
2024-03-03,110,30,3100,2.5,220,low,9.0,58,0.58
```

---

## Troubleshooting

### "Missing required fields" Error
**Solution:** Ensure CSV has columns: date, heart_rate, duration, steps

### "Invalid date format" Error
**Solution:** Use YYYY-MM-DD format (e.g., 2024-03-01)

### Numbers showing as text
**Solution:** In Excel/CSV, format column as "Number"

### Data cut off after import
**Solution:** Check file encoding is UTF-8

### Special characters corrupted
**Solution:** Save as UTF-8 without BOM

---

## Best Practices

1. **Data Consistency**
   - Same column names across all files
   - Consistent date format
   - Same unit system (km not miles)

2. **Data Quality**
   - At least 3 records for analysis
   - 30+ records for accurate forecasting
   - Regular data entry (daily recommended)

3. **Data Management**
   - Keep backup of original files
   - Archive old data separately
   - Document data sources

4. **Privacy**
   - Remove identifiable information
   - Don't share personal training details
   - Backup data safely

---

## Sample Download

Sample CSV file is included: `data/sample_workout_data.csv`

Use this as a template to format your own data!

---

## Need Help?

1. Check the sample file format
2. Validate your file structure
3. Test with minimal required fields first
4. Check file encoding (UTF-8)
5. Try copying data to a new file

Good data = Better analysis! 📊
