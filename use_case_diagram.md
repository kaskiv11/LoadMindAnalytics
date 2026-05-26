# LoadMind Analytics Use Case Diagram

```mermaid
flowchart LR
    user[Користувач]:::actor
    dataSource[Файл даних / Смарт-годинник]:::actor

    subgraph system[LoadMind Analytics]
      auth((Реєстрація / Вхід / Вихід))
      profile((Перегляд та оновлення профілю))
      importData((Імпорт тренувань))
      manualAdd((Додавання тренування вручну))
      demoData((Завантаження демо-даних))
      analysis((Перегляд аналізу))
      stats((Перегляд денної та тижневої статистики))
      forecast((Генерація прогнозу навантаження))
      recommendations((Отримання рекомендацій))
      saveRec((Збереження рекомендації))
      support((Чат-підтримка))
      history((Перегляд історії))
      exportData((Експорт даних CSV / JSON))
    end

    user --> auth
    user --> profile
    user --> importData
    user --> manualAdd
    user --> demoData
    user --> analysis
    user --> stats
    user --> forecast
    user --> recommendations
    user --> saveRec
    user --> support
    user --> history
    user --> exportData

    dataSource --> importData

    analysis -. потребує дані .-> importData
    stats -. потребує дані .-> importData
    forecast -. потребує дані .-> importData
    recommendations -. базується на аналізі .-> analysis
    support -. використовує аналіз і рекомендації .-> recommendations

    classDef actor fill:#ffffff,stroke:#222,stroke-width:2px;
```

## Прив'язка до API

- Аутентифікація: /api/auth/register, /api/auth/login, /api/auth/logout, /api/auth/me
- Профіль: /api/profile
- Дані: /api/upload, /api/load-sample, /api/workouts
- Аналіз: /api/analysis, /api/daily-stats, /api/weekly-stats
- Прогноз: /api/forecast
- Рекомендації: /api/recommendations, /api/save-recommendation
- Підтримка: /api/support-chat
- Історія: /api/history/imports, /api/history/analysis, /api/history/forecasts, /api/history/recommendations
- Експорт: /api/export/csv, /api/export/json
