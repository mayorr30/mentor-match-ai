# MentorMatch AI — Интеллектуальная система подбора наставников и подопечных

Веб-платформа для автоматизированного поиска менторов и менти на основе асимметричной модели компетенций, целей развития и часовых поясов с поддержкой ML-извлечения тегов из текста анкеты.

## Ключевые возможности
- **Математическое ранжирование ($\text{Score} \in [0; 1]$):** взвешенная оценка совместимости ($0.65 \cdot S_{\text{skills}} + 0.20 \cdot S_{\text{goal}} + 0.15 \cdot S_{\text{tz}}$) с учётом педагогической пригодности уровней владения ($L \in \{1..4\}$).
- **Лёгкий ML-модуль автотегов:** морфологическая лемматизация (`pymorphy3`), векторизация `TF-IDF` (`scikit-learn`) и косинусное сходство по справочнику из 28 навыков.
- **Синтетическая база и демо-режим:** генератор 80 согласованных профилей по 5 IT-архетипам (`Faker`) и вход в 1 клик для демонстрации.
- **Авторизация и SPA:** JWT-аутентификация (`OAuth2 Password Bearer`), интерфейс на React + Tailwind CSS, покрытие автотестами `pytest`.

## Быстрый запуск через Docker Compose
```bash
cp .env.example .env
docker compose up --build -d
```
После запуска:
- **Веб-интерфейс (SPA):** `http://localhost`
- **Документация API (Swagger):** `http://localhost:8000/docs`

## Локальный запуск (без Docker)
1. **Backend:**
   ```bash
   python -m venv .venv
   .\.venv\Scripts\pip install -r backend/requirements.txt
   \$env:PYTHONPATH = "backend"
   .\.venv\Scripts\uvicorn app.main:app --reload --port 8000
   ```
2. **Frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Приложение откроется на `http://localhost:5173`.

## Настройка и запуск в PyCharm

1. **Открытие проекта:** запустите PyCharm и откройте корневую директорию `mentor-match-ai` (`File -> Open`).
2. **Виртуальное окружение Python (`.venv`):**
   - Откройте `Settings -> Project: mentor-match-ai -> Python Interpreter -> Add Interpreter -> Add Local Interpreter`.
   - Создайте или выберите окружение `.venv` (Python 3.12+) в корне репозитория.
3. **Установка зависимостей (встроенный Terminal в PyCharm):**
   ```powershell
   .\.venv\Scripts\pip install -r backend/requirements.txt
   cd frontend
   npm.cmd install
   cd ..
   ```
4. **Настройка путей импорта и БД:**
   - В дереве проекта нажмите правой кнопкой на папку `backend` и выберите `Mark Directory as -> Sources Root` (чтобы PyCharm корректно видел импорты `app.*`).
   - При первом запуске заполните локальную БД: `.\.venv\Scripts\python backend/scripts/seed.py`.
5. **Запуск:**
   - **Единый сервер (Backend + собранный Frontend):** создайте конфигурацию `Python` с путём к скрипту `run.py` и нажмите `Run`.
   - **Режим разработки:** запустите FastAPI (`uvicorn app.main:app --reload --port 8000` с переменной `PYTHONPATH=backend`) и во втором терминале `npm.cmd run dev` в папке `frontend`.

## Запуск автотестов
```bash
.\.venv\Scripts\pytest -v
```

## Документация проекта (`/docs`)
- `docs/matching_math.md` — математическое обоснование формулы подбора и TF-IDF алгоритма.
- `docs/architecture.md` — схема реляционной БД и спецификация REST API.
- `docs/presentations/` — презентации к показам и защите на учебно-научном семинаре.