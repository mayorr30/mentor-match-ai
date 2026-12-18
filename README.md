\# AI-система подбора наставников и подопечных (MentorMatch AI)



MVP веб-сервиса для автоматизированного сопоставления менторов и менти на основе навыков, уровней владения, целей развития и часового пояса, дополненный ML-модулем автотегов по описанию профиля.



\## Стек технологий

\- \*\*Backend:\*\* Python 3.12+, FastAPI, SQLAlchemy 2.0, Pydantic v2, PostgreSQL 16

\- \*\*ML \& Data:\*\* scikit-learn (TF-IDF + Cosine Similarity), pymorphy3, Faker

\- \*\*Frontend:\*\* React, Vite, Tailwind CSS

\- \*\*DevOps:\*\* Docker, Docker Compose, GitHub Projects / Ruff



\## Структура репозитория

\- `/backend` — REST API, ORM-модели, логика матчинга, ML-автотеги, генератор профилей и тесты

\- `/frontend` — клиентское SPA-приложение

\- `/docs` — техническая документация и математическое обоснование алгоритмов



