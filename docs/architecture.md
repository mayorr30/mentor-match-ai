\# Архитектура системы, схема БД и API-контракт



\## 1. Реляционная схема базы данных (PostgreSQL)



\### Таблица `users`

\- `id`: `SERIAL PRIMARY KEY`

\- `email`: `VARCHAR(255) UNIQUE NOT NULL`

\- `hashed\_password`: `VARCHAR(255) NOT NULL`

\- `full\_name`: `VARCHAR(150) NOT NULL`

\- `role`: `VARCHAR(20) NOT NULL` (`'mentor'` | `'mentee'`)

\- `bio`: `TEXT` (описание профиля для ML-автотегов)

\- `goal`: `VARCHAR(100)` (цель обучения/наставничества)

\- `timezone\_offset`: `INTEGER DEFAULT 3` (смещение относительно UTC, от `-12` до `+14`)



\### Таблица `skills`

\- `id`: `SERIAL PRIMARY KEY`

\- `name`: `VARCHAR(100) UNIQUE NOT NULL`

\- `category`: `VARCHAR(50) NOT NULL` (`'backend'`, `'ml'`, `'frontend'`, `'devops'`, `'soft'`)

\- `keywords`: `TEXT NOT NULL` (синонимы и ключевые термины для TF-IDF)



\### Таблица `user\_skills`

\- `user\_id`: `INTEGER REFERENCES users(id) ON DELETE CASCADE`

\- `skill\_id`: `INTEGER REFERENCES skills(id) ON DELETE CASCADE`

\- `level`: `INTEGER NOT NULL CHECK (level BETWEEN 1 AND 4)`

\- `PRIMARY KEY (user\_id, skill\_id)`



\---



\## 2. Спецификация REST API



\### Авторизация (`/api/auth`)

\- `POST /api/auth/register` — регистрация нового пользователя (возвращает JWT).

\- `POST /api/auth/login` — вход по email и паролю (OAuth2 Password Bearer).

\- `GET /api/auth/me` — получение данных текущего авторизованного пользователя.

\- `POST /api/auth/demo-login/{user\_id}` — быстрый вход под сгенерированным профилем для демонстрации.



\### Профили и Навыки (`/api/users`, `/api/skills`)

\- `GET /api/users/demo-list` — список сгенерированных менторов и менти для быстрого переключения в UI.

\- `PUT /api/users/me` — обновление анкеты (`full\_name`, `bio`, `goal`, `timezone\_offset`, список `skills` с `level`).

\- `GET /api/skills` — получение полного справочника тегов.

\- `POST /api/skills/suggest` — ML-подбор топ-5 релевантных тегов по тексту `{"text": "..."}`.



\### Умный подбор (`/api/matches`)

\- `GET /api/matches?skill\_id=\&min\_score=` — выдача отсортированных кандидатов (для менти ищет менторов, для ментора — менти) с итоговым процентом совпадения и разбивкой по критериям (`skills\_score`, `goal\_score`, `tz\_score`).



