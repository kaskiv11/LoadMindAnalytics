# Getting Started with LoadMind Analytics

## 🚀 Quick Start (5 minutes)

### Step 1: Install Dependencies

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Run the Application

**Windows:**
```bash
run.bat
```

**Linux/Mac:**
```bash
bash run.sh
```

Or manually:
```bash
python app.py
```

### Step 3: Open in Browser

The app will be available at `http://localhost:5000`

(Also accessible from mobile on the same network at your computer's IP)

---

## 📊 First Time Use

1. **Click "Get Started with Demo Data"** on the home page
2. **Explore the demo data** in Data Management
3. **View analysis** on the Analysis page
4. **Generate forecast** on the Forecast page
5. **Get recommendations** on the Recommendations page

---

## 📁 Prepare Your Data

### Data Format Requirements

Your file should be **CSV, XLSX, or JSON** format with columns:

| Column | Required | Type | Example |
|--------|----------|------|---------|
| date | ✅ Yes | Date/Time | 2024-03-01 |
| heart_rate | ✅ Yes | Number | 130 |
| duration | ✅ Yes | Number | 45 |
| steps | ✅ Yes | Number | 8500 |
| distance | ❌ Optional | Number | 6.8 |
| calories | ❌ Optional | Number | 450 |
| intensity | ❌ Optional | Text | high |

### CSV Example
```csv
date,heart_rate,duration,steps,distance,calories
2024-03-01,120,45,5200,4.2,350
2024-03-02,135,60,8500,6.8,520
2024-03-03,110,30,3100,2.5,220
```

### JSON Example
```json
[
  {
    "date": "2024-03-01",
    "heart_rate": 120,
    "duration": 45,
    "steps": 5200,
    "distance": 4.2,
    "calories": 350
  }
]
```

---

## 🔧 Installation Issues?

### Python not found
```bash
# Download and install Python 3.8+
# https://www.python.org/downloads/
# Make sure to check "Add Python to PATH" during installation
```

### pip doesn't work
```bash
# Try using python -m pip instead
python -m pip install -r requirements.txt
```

### Virtual environment fails
```bash
# Delete venv folder and try again
rmdir /s venv  # Windows
rm -rf venv    # Linux/Mac

# Create new environment
python -m venv venv
```

---

## 📱 Access from Mobile

1. Find your computer's IP address:
   - **Windows:** Open Command Prompt and type `ipconfig` (look for "IPv4 Address")
   - **Linux/Mac:** Open Terminal and type `ifconfig` or `ip addr`

2. Open on your phone's browser:
   ```
  http://<YOUR_IP>:5000
   ```

  Example: `http://192.168.1.100:5000`

---

## 💡 Tips & Tricks

### 1. Use Sample Data for Testing
Simply click "Load Demo Data" to see all features in action

### 2. Data Cleaning Options
Customize how the app handles:
- Duplicates
- Missing values
- Anomalies

### 3. Choose Your Forecast Model
- **Linear:** Fast, good for simple trends
- **Random Forest:** Better accuracy
- **Gradient Boosting:** Best accuracy but slower

### 4. Check the Database
Your data is saved in `data/loadmind_analytics.db`

---

## 🎯 Recommended First Tasks

1. ✅ Load demo data
2. ✅ Explore the Analysis page (3+ visualizations)
3. ✅ Generate a forecast
4. ✅ Review recommendations
5. ✅ Prepare your own CSV file
6. ✅ Import your real data

---

## 📞 Common Questions

### Q: Is my data safe?
**A:** Yes! All data is stored locally on your device. Nothing goes to the cloud unless you configure it.

### Q: How much data do I need?
**A:** For forecasting: at least 3 data points. Better results with 30+ daily records.

### Q: Can I use data from my smartwatch/fitness tracker?
**A:** Yes! Just export to CSV format and upload it.

### Q: How do I share the app with others?
**A:** On the same network, they can access it at your computer's IP address.

### Q: Can I export my analysis?
**A:** Yes, you can download data from the application's export feature.

---

## 🔍 File Structure After Running

```
LoadMindAnalytics/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── modules/
│   ├── data_import.py
│   ├── data_processing.py
│   ├── analysis.py
│   ├── visualization.py
│   ├── forecasting.py
│   ├── recommendations.py
│   └── storage.py
├── data/
│   ├── sample_workout_data.csv
│   └── loadmind_analytics.db  ← Created after first import
├── venv/  ← Created after setup
└── uploads/                 ← Created automatically for file imports
```

---

## 🆘 Troubleshooting

### App won't start
- Check Python is installed: `python --version`
- Check dependencies: `pip list`
- Reinstall: `pip install -r requirements.txt --upgrade`

### Data import fails
- Check file format (CSV, XLSX, or JSON)
- Verify required columns exist: date, heart_rate, duration, steps
- Check no special characters in column names

### Forecast not working
- Need at least 3 data points
- Check date format is valid
- Verify no missing values in required columns

### Slow performance
- Reduce the amount of data (try last 90 days)
- Use Linear model instead of Random Forest
- Close other applications

---

## 📚 Learn More

- See `README.md` for full documentation
- Check `SAMPLE_DATA_FORMAT.md` for detailed data format info
- View source code in `modules/` folder for implementation details

---

## ✨ Ready to Go!

You now have everything needed to:
- ✅ Import training data
- ✅ Analyze workouts
- ✅ Predict training load
- ✅ Get smart recommendations
- ✅ Optimize your training

**Start by clicking "Load Demo Data" →**

Happy training! 💪
