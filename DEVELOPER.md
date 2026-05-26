# LoadMind Analytics - Developer Guide

## 🛠️ Посібник для розробників

Цей документ для тих, хто хоче розширити або модифікувати систему.

---

## 📚 Архітектура системи

```
LoadMind Analytics/
├── flask_app.py              # Основне Flask додаток
├── modules/                  # Python модулі
│   ├── data_import.py        # Імпорт файлів
│   ├── data_processing.py    # Обробка даних
│   ├── analysis.py           # Розрахування метрик
│   ├── visualization.py      # Графіки (Plotly)
│   ├── forecasting.py        # ML-моделі
│   ├── recommendations.py    # Рекомендації
│   ├── storage.py            # БД (SQLite)
│   └── config.py             # Конфігурація
├── templates/
│   └── index.html            # HTML5 фронтенд
├── static/
│   ├── css/style.css         # Стилі
│   └── js/app.js             # JavaScript
├── data/
│   └── loadmind_analytics.db # SQLite БД
├── requirements.txt          # Залежності
└── documentation/            # Документація
```

---

## 🔌 Архітектура REST API

### Базова структура endpoint'а

```python
@app.route('/api/route', methods=['POST'])
def route_handler():
    try:
        data = request.get_json()
        # Обробка...
        return jsonify({'status': 'ok', 'data': result})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400
```

### Список всих endpoint'ів

Див. **API.md** для повної документації

### Додавання нового endpoint'а

**Приклад 1: GET endpoint**

```python
@app.route('/api/custom-metric', methods=['GET'])
def get_custom_metric():
    try:
        metric = current_analysis.calculate_custom()
        return jsonify({'status': 'ok', 'metric': metric})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400
```

**Приклад 2: POST endpoint**

```python
@app.route('/api/custom-analysis', methods=['POST'])
def custom_analysis():
    try:
        data = request.get_json()
        param = data.get('param')
        result = some_function(param)
        return jsonify({'status': 'ok', 'result': result})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400
```

---

## 📊 Додавання нового модуля аналізу

### Крок 1: Створити файл модулю

**`modules/new_analysis.py`:**

```python
import pandas as pd
import numpy as np

def calculate_new_metric(df):
    """
    Розрахувати нову метрику
    
    Args:
        df: DataFrame з колонками (date, heart_rate, duration, steps)
    
    Returns:
        dict: {metric_name: value, ...}
    """
    result = {
        'new_metric_1': df['heart_rate'].mean(),
        'new_metric_2': df['duration'].sum(),
    }
    return result

def get_new_insights(df):
    """
    Отримати нові інсайти
    """
    metrics = calculate_new_metric(df)
    return {
        'metrics': metrics,
        'insights': ['Insight 1', 'Insight 2']
    }
```

### Крок 2: Додати endpoint в flask_app.py

```python
from modules.new_analysis import get_new_insights

@app.route('/api/new-analysis', methods=['POST'])
def new_analysis():
    try:
        insights = get_new_insights(current_analysis.data)
        return jsonify({'status': 'ok', 'insights': insights})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400
```

### Крок 3: Додати UI в index.html

```html
<div class="page" id="new-analysis-page">
    <h2>New Analysis</h2>
    <button onclick="loadNewAnalysis()">Run Analysis</button>
    <div id="result" style="margin-top: 20px;"></div>
</div>
```

### Крок 4: Додати JavaScript в app.js

```javascript
async function loadNewAnalysis() {
    try {
        showStatus('Loading...', 'info');
        const response = await fetch('/api/new-analysis', {method: 'POST'});
        const data = await response.json();
        document.getElementById('result').innerHTML = 
            `<pre>${JSON.stringify(data.insights, null, 2)}</pre>`;
        showStatus('Done!', 'success');
    } catch (error) {
        showStatus('Error: ' + error.message, 'error');
    }
}
```

---

## 📈 Додавання новой ML-моделі

### Крок 1: Додати модель в forecasting.py

```python
from sklearn.svm import SVR
from sklearn.preprocessing import StandardScaler

def train_svm_model(X_train, y_train):
    """
    Навчити SVM модель
    """
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_train)
    
    model = SVR(kernel='rbf', C=100, gamma='scale')
    model.fit(X_scaled, y_train)
    
    return model, scaler

def predict_svm(model, scaler, X_test):
    """
    Передбачення з SVM
    """
    X_scaled = scaler.transform(X_test)
    return model.predict(X_scaled)
```

### Крок 2: Додати модель у список моделей

```python
# В __init__ або на початку файлу:
AVAILABLE_MODELS = ['linear', 'random_forest', 'gradient_boosting', 'svm']

def train_model(model_name, X_train, y_train):
    if model_name == 'svm':
        return train_svm_model(X_train, y_train)
    # ... інші моделі
```

### Крок 3: Протестувати

```python
# test_new_model.py
from modules.forecasting import train_svm_model, predict_svm
from modules.data_import import import_csv
from modules.data_processing import clean_data

# Завантажити дані
df = import_csv('sample_data.csv')
df = clean_data(df)

# Вибрати ознаки
X = df[['duration', 'steps']].values
y = df['heart_rate'].values

# Навчити
model, scaler = train_svm_model(X[:80], y[:80])

# Передбачити
predictions = predict_svm(model, scaler, X[80:])
print(predictions)
```

---

## 🎨 Додавання новой візуалізації

### В modules/visualization.py

```python
def plot_custom_visualization(data, title="Custom Plot"):
    """
    Створити користувацьку візуалізацію
    """
    import plotly.graph_objects as go
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=data['x'],
        y=data['y'],
        mode='lines+markers',
        name='Custom Data'
    ))
    fig.update_layout(
        title=title,
        xaxis_title='X Axis',
        yaxis_title='Y Axis',
        hovermode='x unified'
    )
    return fig.to_json()
```

### В flask_app.py

```python
from modules.visualization import plot_custom_visualization

@app.route('/api/custom-chart', methods=['POST'])
def custom_chart():
    try:
        chart = plot_custom_visualization({
            'x': list(range(10)),
            'y': [i*2 for i in range(10)]
        })
        return jsonify({'status': 'ok', 'chart': chart})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400
```

### В app.js

```javascript
async function loadCustomChart() {
    try {
        const response = await fetch('/api/custom-chart', {method: 'POST'});
        const data = await response.json();
        Plotly.newPlot('chart-container', 
            JSON.parse(data.chart).data, 
            JSON.parse(data.chart).layout);
    } catch (error) {
        console.error(error);
    }
}
```

---

## 🔧 Налаштування та конфігурація

### modules/config.py

```python
# Граничні значення для ЧСС
HR_ZONES = {
    'low': (0, 120),      # Легкая зона
    'medium': (120, 155), # Середня зона  
    'high': (155, 250)    # Висока зона
}

# Категорії навантаження
LOAD_CATEGORIES = {
    'low': (0, 800),      # Легке
    'medium': (800, 1600) # Середнє
    'high': (1600, 10000) # Високе
}

# Цілі активності
DAILY_GOALS = {
    'steps': 10000,
    'duration': 60,       # хвилин
    'calories': 500
}

# ML-модели
ML_MODELS = {
    'linear': {'name': 'Linear Regression'},
    'random_forest': {'name': 'Random Forest', 'n_estimators': 100},
    'gradient_boosting': {'name': 'Gradient Boosting'}
}
```

---

## 🌐 Розробити локально

### Дебаговання Flask

**Включити debug режим:**

```python
# flask_app.py

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
```

**Запустити з debug:**

```bash
export FLASK_ENV=development
export FLASK_DEBUG=1
python flask_app.py
```

### Перегляни логів

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug('Debug message')
logger.info('Info message')
logger.error('Error message')
```

### DevTools браузера

```javascript
// console.log для дебагування
console.log('Variable:', variable);
console.table(arrayOfObjects);
console.error('Error:', error);

// Встановити breakpoint
debugger; // Код зупиниться тут при F12 Debug
```

---

## 🧪 Тестування

### Написати юніт-тести

**`tests/test_analysis.py`:**

```python
import unittest
from modules.analysis import calculate_load

class TestAnalysis(unittest.TestCase):
    def test_calculate_load(self):
        """Тестувати розрахунок навантаження"""
        hr = 130
        duration = 45
        expected = (130 - 60) * 45  # 3150
        
        result = calculate_load(hr, duration)
        self.assertEqual(result, expected)

    def test_calculate_load_low_hr(self):
        result = calculate_load(70, 30)  # (70-60)*30 = 300
        self.assertEqual(result, 300)

if __name__ == '__main__':
    unittest.main()
```

**Запустити тести:**

```bash
python -m unittest tests/test_analysis.py
```

---

## 🚀 Розстриняння

### Docker

**`Dockerfile`:**

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "flask_app.py"]
```

**Збудувати образ:**

```bash
docker build -t loadmind-analytics .
docker run -p 5000:5000 loadmind-analytics
```

### На Heroku

**`Procfile`:**

```
web: python flask_app.py
```

**Deploy:**

```bash
heroku create loadmind-analytics
git push heroku main
```

### На AWS

1. EC2 інстанс з Python
2. Встановити залежності
3. Запустити gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 flask_app:app
```

---

## 📚 Важливі класи та функції

### data_import.py

```python
def import_csv(filepath) -> pd.DataFrame
def import_xlsx(filepath) -> pd.DataFrame
def import_json(filepath) -> pd.DataFrame
def detect_format(filepath) -> str
```

### data_processing.py

```python
def clean_data(df) -> pd.DataFrame
def normalize_dates(df) -> pd.DataFrame
def detect_outliers(df) -> pd.DataFrame
def validate_data(df) -> bool
```

### analysis.py

```python
class TrainingAnalysis:
    def __init__(self, df: pd.DataFrame)
    def get_summary() -> dict
    def get_daily_stats() -> list
    def get_weekly_stats() -> list
```

### forecasting.py

```python
def train_model(model_name, X_train, y_train) -> any
def predict(model, X_test) -> np.ndarray
def calculate_r2_score(y_true, y_pred) -> float
```

### storage.py

```python
class Database:
    def save_analysis(analysis_data) -> bool
    def get_history() -> list
    def export_csv(filepath) -> bool
    def export_json(filepath) -> bool
```

---

## 🐛 Best Practices

### 1. Обробка помилок

```python
try:
    result = process_data(df)
except ValueError as e:
    return jsonify({'status': 'error', 'message': f'Invalid data: {str(e)}'}), 400
except Exception as e:
    return jsonify({'status': 'error', 'message': f'Server error: {str(e)}'}), 500
```

### 2. Валідація входов

```python
def validate_data(data):
    required = ['date', 'heart_rate', 'duration', 'steps']
    for field in required:
        if field not in data:
            raise ValueError(f'Missing required field: {field}')
    
    if not isinstance(data['heart_rate'], (int, float)):
        raise ValueError('heart_rate must be numeric')
```

### 3. Логування

```python
import logging
logger = logging.getLogger(__name__)

logger.info(f'Processing file: {filename}')
logger.warning(f'Suspicious value: {value}')
logger.error(f'Failed to process: {error}')
```

### 4. Komentarze kod

```python
def calculate_load(hr: float, duration: float) -> float:
    """
    Calculate training load using Banister model.
    
    Args:
        hr: Heart rate (bpm)
        duration: Training duration (minutes)
    
    Returns:
        Training load (unitless)
    
    Formula:
        Load = (HR - 60) × Duration
        Based on aerobic efficiency at rest (~60 bpm)
    """
    return (hr - 60) * duration
```

---

## 🔐 Безпека

### Не робіть це!

```python
# ❌ НЕ: SQL injection
query = f"SELECT * FROM users WHERE id={user_id}"

# ❌ НЕ: Незашифровані паролі
password = request.args.get('password')

# ❌ НЕ: Доступ вище дозволу
if user.id != admin_id:  # Неправильно!
    return 'Unauthorized'
```

### Робіть це!

```python
# ✅ ДА: Параметризовані запити
cursor.execute("SELECT * FROM users WHERE id=?", (user_id,))

# ✅ ДА: Валідація входов
if not isinstance(user_id, int):
    raise ValueError('Invalid user ID')

# ✅ ДА: Перевірка дозволу
if not current_user.is_admin:
    return jsonify({'error': 'Unauthorized'}), 403
```

---

## 📖 Передача проєкту

Якщо передаєте проєкт:

1. **Документація** - Цілком
2. **Код** - Чистий, з коментарями
3. **Дані** - Примеры для тестування
4. В **README.md** - Як розпочати
5. **API документація** - Для інтеграції
6. **Тести** - Примеры юніт-тестів

---

## 🤝 Контрибьютинг

### Процес додавання нової функції

1. **Fork** проєкту
2. **Створить** гілку: `git checkout -b feature/new-feature`
3. **Розробити** функцію
4. **Написати** тести
5. **Commit**: `git commit -am 'Add new feature'`
6. **Push**: `git push origin feature/new-feature`
7. **Pull Request** в main

### Вимоги до PR

- [ ] Код працює без помилок
- [ ] Додані сподіванити або експортуються дані
- [ ] Написані хоча б базові тести
- [ ] Оновлена документація
- [ ] Немає конфліктів merging

---

## 📞 Контакти для запитань

Для запитань щодо розробки:
1. Перегляньте цей файл (DEVELOPER.md)
2. Див. API.md для endpoint'ів
3. Див. код в модулях з коментарями

---

**Версія:** 1.0  
**Остання оновлення:** April 2026

Happy coding! 💻🚀
