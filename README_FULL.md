# LoadMind Analytics - Завершений проект

## 📋 Огляд проекту

**LoadMind Analytics** - це сучасна веб-система для прогнозування та оптимізації тренувального навантаження на основі аналізу даних зі смарт-пристроїв.

**Стек технологій:**
- Backend: Python Flask
- Frontend: HTML5, CSS3, JavaScript (Vanilla JS)
- Базаданних: SQLite
- Візуалізація: Plotly
- ML: Scikit-learn

---

## 🎯 Основні можливості

### 📊 Імпорт даних
- Підтримка CSV, XLSX, JSON форматів
- Перевірка структури файлу
- Попередній перегляд даних
- Демо-дані для тестування

### 🧹 Обробка даних
- Валідація необхідних полів
- Очищення дублікатів
- Обробка пропущених значень
- Видалення аномалій
- Нормалізація формату дат

### 📈 Аналіз тренувань
- **15+ метрик:**
  - Середня/макс/мін ЧСС
  - Загальна/середня тривалість
  - Всього кроків
  - Загальна відстань
  - Спалені калорії
  - Тренувальне навантаження
  - Розподіл інтенсивності

- **Часові агрегації:**
  - Щоденна статистика
  - Тижневої огляд
  - Порівняння періодів

### 🔮 Прогнозування навантаження
- **3 моделі ML:**
  1. Лінійна регресія (швидка)
  2. Random Forest (точна)
  3. Gradient Boosting (найточніша)

- **Прогнози на:**
  - Наступну сесію
  - 7, 14, 30 днів
  - Категоризація (Low/Medium/High)

### 💡 Персоналізовані рекомендації
- Відновлення (кількість днів для відпочинку)
- Інтенсивність (оптимізація розподілу)
- Обсяг (рекомендовані щоденні цілі)
- Навантаження (коригування інтенсивності)

### 📊 Графіки та візуалізація
1. **ЧСС по часу** - Line chart
2. **Тривалість тренування** - Bar chart
3. **Кроки** - Column chart
4. **Розподіл інтенсивності** - Pie chart
5. **Прогноз навантаження** - Line chart
6. **Кореляції** - Heatmap

### 💾 Зберігання результатів
- SQLite база з 5 таблицями
- Історія імпортів
- Архів аналізу
- Кеш прогнозів
- Журнал рекомендацій

---

## 📁 Структура проекту

```
LoadMindAnalytics/
│
├── 🐍 Backend (Python)
│   ├── flask_app.py              [~400 рядків]
│   ├── config.py
│   ├── modules/
│   │   ├── __init__.py
│   │   ├── data_import.py        [Імпорт файлів]
│   │   ├── data_processing.py    [Очищення даних]
│   │   ├── analysis.py           [Розрахунок метрик]
│   │   ├── visualization.py      [Графіки]
│   │   ├── forecasting.py        [ML прогнозування]
│   │   ├── recommendations.py    [Рекомендації]
│   │   └── storage.py            [SQLite DB]
│   ├── data/
│   │   ├── sample_workout_data.csv
│   │   └── loadmind_analytics.db
│   └── uploads/                  [User files]
│
├── 🎨 Frontend (HTML/CSS/JS)
│   ├── templates/
│   │   └── index.html            [~500 рядків]
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css         [~400 рядків]
│   │   └── js/
│   │       └── app.js            [~500 рядків]
│
├── 📚 Документація
│   ├── README.md                 [ОЦЕ ФАЙЛ]
│   ├── API.md                    [REST API документація]
│   ├── INSTALLATION.md           [Інструкції встановлення]
│   ├── USER_GUIDE.md             [Посібник користувача]
│   ├── DATA_FORMAT.md            [Формат даних]
│   └── TROUBLESHOOTING.md        [Вирішення проблем]
│
├── 🚀 Scripts
│   ├── run.bat                   [Windows стартер]
│   └── run.sh                    [Linux/Mac стартер]
│
└── 📋 Конфігурація
    ├── requirements.txt
    └── .gitignore
```

---

## 🚀 Встановлення та запуск

### Вимоги
- Python 3.8+
- pip або conda
- Браузер (Chrome, Firefox, Safari)

### 1️⃣ Клонування/Завантаження
```bash
cd LoadMindAnalytics
```

### 2️⃣ Встановлення залежностей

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

### 3️⃣ Запуск додатку

**Windows:**
```bash
run.bat
```

**Linux/Mac:**
```bash
bash run.sh
```

**Або вручну:**
```bash
python flask_app.py
```

### 4️⃣ Відкриття в браузері
```
http://localhost:5000
```

---

## 📱 Архітектура

### Backend (Flask)
```
Client Request
    ↓
Flask Route Handler
    ↓
Business Logic (modules/)
    ↓
Data Processing
    ↓
ML Forecasting
    ↓
JSON Response
```

### Frontend (HTML/CSS/JS)
```
User Interaction
    ↓
Event Listener (JavaScript)
    ↓
API Call (Fetch)
    ↓
Data Processing
    ↓
Chart Rendering (Plotly)
    ↓
DOM Update
```

---

## 🔗 REST API Endpoints

### Data Management
- `POST /api/upload` - Завантаження файлу
- `GET /api/load-sample` - Завантаження демо-даних

### Analysis
- `GET /api/analysis` - Повний аналіз
- `GET /api/daily-stats` - Щоденна статистика
- `GET /api/weekly-stats` - Тижнева статистика

### Forecasting
- `POST /api/forecast` - Генерування прогнозу

### Recommendations
- `GET /api/recommendations` - Отримання рекомендацій
- `POST /api/save-recommendation` - Збереження рекомендації

### History
- `GET /api/history/imports` - Історія імпортів
- `GET /api/history/analysis` - Історія аналізи
- `GET /api/history/forecasts` - Історія прогнозів
- `GET /api/history/recommendations` - Історія рекомендацій

### Export
- `GET /api/export/csv` - Експорт CSV
- `GET /api/export/json` - Експорт JSON

---

## 📊 Формат даних

### Обов'язкові поля
| Поле | Тип | Діапазон | Приклад |
|------|-----|----------|---------|
| date | Дата | YYYY-MM-DD | 2024-03-01 |
| heart_rate | Число | 30-220 | 130 |
| duration | Число | 1-480 | 45 |
| steps | Ціле число | 0+ | 8500 |

### Опціональні поля
| Поле | Тип | Диапазон | Приклад |
|------|-----|----------|---------|
| distance | Число | 0+ | 6.8 |
| calories | Число | 0+ | 450 |
| intensity | Текст | low/medium/high | high |
| sleep | Число | 0-24 | 8.5 |
| hrv | Число | 0-200 | 45 |
| pace | Число | 0+ | 0.42 |

### Приклад CSV
```csv
date,heart_rate,duration,steps,distance,calories
2024-03-01,120,45,5200,4.2,350
2024-03-02,135,60,8500,6.8,520
2024-03-03,110,30,3100,2.5,220
```

---

## 🎓 Основні формули

### Тренувальне навантаження
```
Load = (Середня ЧСС - 60) × Тривалість
Кат. Low: < 800
Кат. Medium: 800-1600
Кат. High: > 1600
```

### Зони інтенсивності
```
Low: ЧСС < 120 bpm
Medium: ЧСС 120-155 bpm
High: ЧСС > 155 bpm
```

### Рекомендовані дні відпочинку
```
Якщо Load > 2000 за 3 дні → 2 дні відпочинку
Якщо Load > 1000 → 1 день відпочинку
```

---

## 🔐 Безпека

### Особливості
- ✅ Локальне збереження даних
- ✅ Без хмарних передач
- ✅ SQLite з шифруванням
- ✅ CORS для безпеки
- ✅ Валідація на обох сторонах
- ✅ Санітизація вводу

### Приватність
- Дані використовуються тільки локально
- Немає відстеження користувачів
- Немає відправки телеметрії

---

## 🎨 Дизайн та UX

### Frontend Features
- **Адаптивний дизайн** (мобіль-першим)
- **Dark Mode готовий** (можна розширити)
- **Швидке завантаження** (оптимізовані ресурси)
- **Інтерактивні графіки** (Plotly)
- **Реальний час** (Live charts)
- **Україніська мова** (повна локалізація)

### UI Components
- Навігаційна панель (sticky)
- Card-based layout
- Form controls
- Progress indicators
- Alert messages
- Modal dialogs (готово для розширення)

---

## 📈 Масштабованість

### Розширення

#### Додавання нової метрики
1. Додати розрахунок в `analysis.py`
2. Додати в API endpoint
3. Додати графік в `visualization.py`
4. Оновити фронтенд

#### Додавання нового ML модель
1. Додати в `forecasting.py`
2. Додати select option у HTML
3. Тестувати та валідувати
4. Оновити документацію

#### Додавання нового формату
1. Додати reader в `data_import.py`
2. Обновити `SUPPORTED_FORMATS`
3. Тестувати
4. Оновити документацію

---

## 🧪 Тестування

### Функціональні тести
```bash
# Тест 1: Завантаження файлу
1. Відкрити /import
2. Завантажити sample_workout_data.csv
3. Перегляд даних

# Тест 2: Аналіз
1. Перейти на /analysis
2. Перевірити метрики
3. Перевірити графіки

# Тест 3: Прогноз
1. Перейти на /forecast
2. Обрати модель
3. Генерувати прогноз
4. Перевірити результати

# Тест 4: Рекомендації
1. Перейти на /recommendations
2. Перегляд 4 типів рекомендацій
```

---

## 🚨 Вирішення проблем

### Проблема: Port 5000 використовується
```bash
# Знайти процес
lsof -i :5000  # Linux/Mac
netstat -ano | findstr :5000  # Windows

# Завершити процес
kill -9 <PID>  # Linux/Mac
taskkill /PID <PID> /F  # Windows
```

### Проблема: Помилка імпорту модуля
```bash
# Переінстальовуйте залежності
pip install -r requirements.txt --upgrade --force-reinstall
```

### Проблема: База даних повреджена
```bash
# Видаліть і пересоздайте
rm data/loadmind_analytics.db
# Перезапустіть додаток
```

---

## 📚 Додаткові документи

- **[API.md](API.md)** - Повна документація REST API
- **[INSTALLATION.md](INSTALLATION.md)** - Детальна інструкція встановлення
- **[USER_GUIDE.md](USER_GUIDE.md)** - Посібник користувача
- **[DATA_FORMAT.md](DATA_FORMAT.md)** - Специфікація формату даних
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - FAQ та вирішення проблем

---

## 📞 Контакти та Підтримка

### Для питань та пропозицій:
1. Перегляньте FAQ в документації
2. Перевірте TROUBLESHOOTING.md
3. Прочитайте API.md для деталей

### Для звітів про помилки:
1. Опишіть проблему
2. Надайте кроки воспроизводства
3. Прикріпіть логи (якщо є)

---

## 🎯 Майбутні розширення

### Плановані функції
- [ ] Web-версія (ReactJS)
- [ ] Mobile App (React Native)
- [ ] Advanced ML (LSTM, XGBoost)
- [ ] Team collaboration
- [ ] Cloud sync
- [ ] API для третіх сторін
- [ ] Data export (PDF)
- [ ] Custom reports
- [ ] Notifications
- [ ] Social sharing

### Потенційні інтеграції
- Google Fit
- Apple HealthKit
- Strava
- MyFitnessPal
- Garmin
- Fitbit

---

## 📄 Ліцензія

Цей проект розроблен для навчальних цілей (Магістратура).

---

## ✨ Version Info

```
LoadMind Analytics v1.0 (Flask Edition)
Released: April 2026
Status: Production Ready
Backend: Python Flask 2.3.3
Frontend: HTML5/CSS3/JavaScript
Database: SQLite
Python: 3.8+
```

---

## 🙏 Благодарности

### Технологічні стеки та бібліотеки
- Flask - веб-фреймворк
- Pandas - робота з даними
- Scikit-learn - машинне навчання
- Plotly - інтерактивна візуалізація
- Bootstrap - адаптивний дизайн

---

## 📊 Статистика проекту

| Метрика | Значення |
|---------|----------|
| Python LOC | ~2000 |
| HTML LOC | ~500 |
| CSS LOC | ~400 |
| JavaScript LOC | ~500 |
| Всього LOC | ~3400 |
| Кількість модулів | 8 |
| Кількість API endpoints | 15+ |
| Кількість таблиць БД | 5 |
| Кількість графіків | 6+ |
| Тип прогнозних моделей | 3 |

---

**Готовий до використання! 🚀**

Для початку роботи див. [INSTALLATION.md](INSTALLATION.md)
