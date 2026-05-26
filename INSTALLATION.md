# LoadMind Analytics - Installation Guide

## 📋 Вимоги

### Мінімальні вимоги
- **OS:** Windows 7+, macOS 10.12+, Linux (будь-яка)
- **Python:** 3.8 або вище
- **RAM:** 512 МБ (мінімум), 2+ ГБ (рекомендовано)
- **Дисковий простір:** 500 МБ
- **Браузер:** Chrome, Firefox, Safari, Edge (будь-який сучасний)

### Перевірка Python версії
```bash
python --version    # Windows
python3 --version   # Linux/Mac
```

Повинна вивести версію 3.8 або вище.

---

## 🚀 Встановлення (Крок за кроком)

### Windows

#### 1️⃣ Завантажте Python

1. Відвідайте https://www.python.org/downloads/
2. Завантажте Python 3.10+ для Windows
3. **ВАЖЛИВО:** Під час встановлення відмітьте галочку "Add Python to PATH"
4. Натисніть "Install Now"
5. Дочекайтесь завершення встановлення

#### 2️⃣ Перейти в папку проекту
```powershell
cd "d:\learn\Master_Degrees\semester3\Наукові дослідження та семінари\master's degree\LoadMindAnalytics"
```

#### 3️⃣ Створити віртуальне середовище
```powershell
python -m venv venv
```

#### 4️⃣ Активувати віртуальне середовище
```powershell
venv\Scripts\activate
```

Ви повинні побачити `(venv)` на початку рядка.

#### 5️⃣ Встановити залежності
```powershell
pip install -r requirements.txt
```

Це займе 2-3 хвилини.

#### 6️⃣ Запустити додаток
```powershell
python flask_app.py
```

Або просто:
```powershell
run.bat
```

#### 7️⃣ Відкрити у браузері
```
http://localhost:5000
```

---

### Linux / macOS

#### 1️⃣ Встановити Python (якщо потрібно)

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install python3.10 python3.10-venv python3-pip
```

**macOS:**
```bash
brew install python3
```

#### 2️⃣ Перейти в папку проекту
```bash
cd ~/LoadMindAnalytics  # Або ваш шлях до проекту
```

#### 3️⃣ Створити віртуальне середовище
```bash
python3 -m venv venv
```

#### 4️⃣ Активувати віртуальне середовище
```bash
source venv/bin/activate
```

#### 5️⃣ Встановити залежності
```bash
pip install -r requirements.txt
```

#### 6️⃣ Запустити додаток
```bash
python3 flask_app.py
```

Або просто:
```bash
bash run.sh
```

#### 7️⃣ Відкрити у браузері
```
http://localhost:5000
```

---

## 🆘 Вирішення проблем при встановленні

### Проблема: "python" або "python3" не знайден

**Рішення:**
1. Переконайтесь, що Python встановлен
2. Перезавантажте комп'ютер після встановлення
3. Перевірте PATH:
   - Windows: System Properties → Environment Variables → додайте шлях Python
   - Linux: `which python3`

### Проблема: "No module named 'flask'"

**Рішення:**
```bash
# Переконайтесь, що активовано віртуальне середовище
# Потім переінстальюйте
pip install -r requirements.txt --upgrade
```

### Проблема: "Permission denied" на Linux/Mac

**Рішення:**
```bash
# Дозваліть виконання скриптів
chmod +x run.sh
bash run.sh
```

### Проблема: Port 5000 вже використовується

**Рішення:**

**Windows:**
```powershell
# Знайти процес
netstat -ano | findstr :5000

# Завершити процес (замініть PID на реальний)
taskkill /PID <PID> /F
```

**Linux/Mac:**
```bash
# Знайти процес
lsof -i :5000

# Завершити процес
kill -9 <PID>
```

### Проблема: "ModuleNotFoundError" при запуску

**Рішення:**
1. Переконайтесь, що віртуальне середовище активовано
2. Переінстальюйте залежності:
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```

---

## 📁 Структура після встановлення

```
LoadMindAnalytics/
├── venv/                    ← Створяється автоматично
├── uploads/                 ← Для завантажених файлів
├── data/
│   ├── sample_workout_data.csv
│   └── loadmind_analytics.db  ← Створюється при першому запуску
├── static/
├── templates/
├── modules/
├── flask_app.py
├── config.py
├── requirements.txt
├── run.bat / run.sh
└── README_FULL.md
```

---

## ✅ Перевірка встановлення

### Тест 1: Перевірити віртуальне середовище
```bash
python -m venv --help
```

### Тест 2: Список встановлених пакетів
```bash
pip list
```

Повинні бути:
- Flask
- pandas
- scikit-learn
- plotly

### Тест 3: Запустити додаток
```bash
python flask_app.py
```

Повинна вивести:
```
 * Running on http://127.0.0.1:5000
```

### Тест 4: Відкрити у браузері
```
http://localhost:5000
```

Повинна завантажитися головна сторінка.

---

## 🔧 Розширені параметри

### Змінити порт

Відкрийте `flask_app.py` і знайдіть рядок:
```python
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
```

Замініть `5000` на бажаний порт.

### Дозволити доступ з мережі

Поточна конфігурація вже використовує `host='0.0.0.0'`.

Доступ з іншого комп'ютера:
```
http://<ВАШ_IP>:5000
```

### Вимкнути Debug Mode

Для продакшену замініть:
```python
app.run(debug=False, host='0.0.0.0', port=5000)
```

---

## 📦 Залежності

### Основні
```
Flask==2.3.3           # Web framework
Flask-CORS==4.0.0      # CORS support
python-dateutil==2.8.2 # Date utilities
```

### Обробка даних
```
pandas==2.1.3          # Data manipulation
numpy==1.24.3          # Numerical computing
openpyxl==3.1.2        # XLSX support
```

### Машинне навчання
```
scikit-learn==1.3.2    # ML algorithms
scipy==1.11.4          # Scientific computing
joblib==1.3.2          # Model serialization
```

### Візуалізація
```
plotly==5.18.0         # Interactive charts
matplotlib==3.8.2      # Static charts
```

---

## 🔐 Безпека при встановленні

### ✅ Рекомендувати
- Використовуйте віртуальне середовище
- Встановлюйте з `requirements.txt` (перевірені версії)
- Регулярно оновлюйте пакети
- Перевіряйте файли перед завантаженням

### ❌ Уникайте
- Не запускайте як root/administrator (крім встановлення)
- Не змінюйте `requirements.txt` без причини
- Не видаляйте `venv` папку під час роботи

---

## 🆙 Оновлення

### Оновити все залежності
```bash
pip install -r requirements.txt --upgrade
```

### Оновити конкретний пакет
```bash
pip install Flask --upgrade
```

---

## 🗑️ Видалення

### Видалити все (зберегти проект)
```bash
# Видалити віртуальне середовище
rmdir /s venv  # Windows
rm -rf venv    # Linux/Mac

# Видалити кеш
find . -type d -name __pycache__ -delete  # Linux/Mac
```

### Видалити проект повністю
```bash
# Видалити всю папку
rmdir /s /q LoadMindAnalytics  # Windows
rm -rf LoadMindAnalytics       # Linux/Mac
```

---

## 📱 Встановлення на Raspberry Pi

```bash
# Встановити залежності
sudo apt-get install python3.10 python3.10-venv python3-pip

# Решта процесу як на Linux
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 flask_app.py
```

---

## 🐳 Docker (Додатково)

Якщо у вас встановлений Docker:

```dockerfile
FROM python:3.10

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "flask_app.py"]
```

```bash
# Побудувати
docker build -t loadmind-analytics .

# Запустити
docker run -p 5000:5000 loadmind-analytics
```

---

## 📞 Якщо щось не працює

1. **Перевірте версію Python:** `python --version`
2. **Активуйте venv:** `source venv/bin/activate` або `venv\Scripts\activate`
3. **Переінстальюйте залежності:** `pip install -r requirements.txt --force-reinstall`
4. **Перезавантажте:** Закрийте та напустіть знову
5. **Очистіть кеш:** `pip cache purge`

---

## ✨ Готово!

Якщо все встановилося успішно, вам повинна бути доступна гарна сторінка:
```
http://localhost:5000
```

Тепер див. **USER_GUIDE.md** для використання додатку!

---

**Версія:** 1.0  
**Прослідження:** April 2026
