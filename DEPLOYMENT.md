# LoadMind Analytics - Deployment Guide

## 1. Вимоги

- Python 3.8 або вище
- `pip`
- Доступ до командного рядка PowerShell, Bash або Terminal
- Для роботи з даними має бути доступна папка `data/`

## 2. Підготовка проєкту

1. Скопіюйте або клонуйте репозиторій на сервер чи локальний комп'ютер.
2. Перейдіть у теку проєкту.
3. Створіть та активуйте віртуальне середовище.

### Windows

```powershell
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Встановлення залежностей

Після активації середовища встановіть пакети з `requirements.txt`:

```bash
pip install -r requirements.txt
```

## 4. Налаштування середовища

Для запуску на сервері задай змінну секретного ключа:

### Windows PowerShell

```powershell
$env:LOADMIND_SECRET_KEY="your-strong-secret-key"
```

### Linux / macOS

```bash
export LOADMIND_SECRET_KEY="your-strong-secret-key"
```

Для режиму розробки можна увімкнути debug:

### Windows PowerShell

```powershell
$env:LOADMIND_DEBUG="1"
```

### Linux / macOS

```bash
export LOADMIND_DEBUG=1
```

## 5. Запуск застосунку

### Локальний запуск

```bash
python app.py
```

Або:

```bash
python flask_app.py
```

### Автоматичний запуск

#### Windows

```powershell
run.bat
```

#### Linux / macOS

```bash
bash run.sh
```

Після запуску застосунок буде доступний за адресою:

```text
http://localhost:5000
```

## 6. Перевірка після запуску

1. Відкрий `http://localhost:5000`.
2. Завантаж демо-дані або CSV-файл.
3. Перевір, що працюють аналіз, прогноз і рекомендації.