import random
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from faker import Faker
from sqlalchemy import select

from app.core.database import Base, SessionLocal, engine
from app.core.security import get_password_hash
from app.models.entities import Skill, User, UserSkill

fake = Faker("ru_RU")
random.seed(42)
Faker.seed(42)

SKILLS_DATA = [
    # Backend
    ("Python", "backend", "python питон скрипты ооп асинхронность asyncio backend бэкенд разработка"),
    ("FastAPI", "backend", "fastapi фастапи rest api swagger pydantic uvicorn микросервисы асинхронный веб"),
    ("Django", "backend", "django джанго orm админка шаблоны веб-разработка mvt"),
    ("PostgreSQL", "backend", "postgresql postgres постгрес sql базы данных реляционные индексы запросы оптимизация"),
    ("SQLAlchemy", "backend", "sqlalchemy алхимия orm миграции alembic модели сессии"),
    ("Redis", "backend", "redis редис кэш кэширование очереди брокер in-memory"),
    # ML & Data
    ("Machine Learning", "ml", "machine learning машинное обучение модели классификация регрессия обучение с учителем"),
    ("PyTorch", "ml", "pytorch пайторч нейросети глубокое обучение deep learning тензоры gpu"),
    ("Scikit-learn", "ml", "scikit-learn sklearn классический мл деревья бустинг кросс-валидация метрики"),
    ("NLP", "ml", "nlp обработка естественного языка текст токенизация лемматизация эмбеддинги tf-idf"),
    ("Pandas & NumPy", "ml", "pandas numpy пандас нампай анализ данных датасеты таблицы обработка данных eda"),
    ("Математическая статистика", "ml", "статистика матстат теория вероятностей гипотезы ab-тесты распределения"),
    # Frontend
    ("JavaScript / TypeScript", "frontend", "javascript typescript js ts фронтенд frontend типы асинхронность dom"),
    ("React", "frontend", "react реакт spa компоненты хуки hooks состояние jsx фронтенд"),
    ("HTML & CSS", "frontend", "html css верстка адаптив flexbox grid стили браузер"),
    ("Tailwind CSS", "frontend", "tailwind css утилитарные стили дизайн интерфейс ui"),
    ("State Management", "frontend", "redux zustand mobx управление состоянием стор архитектура фронтенда"),
    # DevOps
    ("Docker", "devops", "docker докер контейнеры образы dockerfile docker-compose деплой"),
    ("Git & GitHub", "devops", "git github гит ветки pull request code review контроль версий"),
    ("Linux & Bash", "devops", "linux bash линукс терминал консоль сервер администрирование права"),
    ("CI/CD", "devops", "ci cd github actions gitlab пайплайны автоматизация тестирование сборка"),
    ("Kubernetes", "devops", "kubernetes k8s кубернетес оркестрация кластер поды микросервисы"),
    # Soft & Career
    ("Системный дизайн", "soft", "system design системный дизайн архитектура масштабирование высокие нагрузки"),
    ("Алгоритмы и структуры данных", "soft", "алгоритмы структуры данных графы динамическое программирование литкод собеседования"),
    ("Подготовка к собеседованиям", "soft", "собеседования интервью резюме оффер техническое интервью лайвкодинг"),
    ("Управление пет-проектом", "soft", "пет-проект pet project планирование задачи mvp командная разработка"),
    ("Code Review и чистый код", "soft", "code review чистый код рефакторинг архитектура solid паттерны"),
    ("Публичные выступления", "soft", "выступления презентация питч защита проекта коммуникация доклад"),
]

ARCHETYPES = [
    {
        "name": "Python Backend",
        "core_skills": ["Python", "FastAPI", "PostgreSQL", "SQLAlchemy", "Docker", "Git & GitHub"],
        "extra_skills": ["Django", "Redis", "Алгоритмы и структуры данных", "Системный дизайн", "Подготовка к собеседованиям"],
        "mentor_bios": [
            "Senior Python-разработчик, проектирую высоконагруженные микросервисы на FastAPI и PostgreSQL. Помогу разобраться с архитектурой, ORM и пройти собеседование.",
            "Backend-инженер с опытом 5 лет в финтехе. Специализируюсь на асинхронном Python, оптимизации SQL-запросов и контейнеризации в Docker.",
        ],
        "mentee_bios": [
            "Изучаю Python и хочу собрать свой первый пет-проект на FastAPI с базой данных PostgreSQL. Ищу наставника для ревью кода.",
            "Студент прикладной математики, осваиваю бэкенд-разработку, SQL и Git. Хочу подготовиться к стажировке на позицию Junior Python Developer.",
        ],
    },
    {
        "name": "ML & Data Science",
        "core_skills": ["Python", "Machine Learning", "Pandas & NumPy", "Scikit-learn", "NLP", "Математическая статистика"],
        "extra_skills": ["PyTorch", "PostgreSQL", "Алгоритмы и структуры данных", "Публичные выступления"],
        "mentor_bios": [
            "Data Scientist / ML-инженер, внедряю модели NLP и рекомендательные системы в продакшн. Помогу подтянуть математику, Pandas и классический ML.",
            "Руководитель направления анализа данных. Объясню теорию вероятностей, A/B-тестирование и построение пайплайнов на Scikit-learn и PyTorch.",
        ],
        "mentee_bios": [
            "Интересуюсь машинным обучением и анализом текста. Умею писать простые скрипты на Python и Pandas, хочу разобраться в NLP и метриках качества.",
            "Готовлю учебно-научный проект по рекомендательным системам. Нужна помощь с выбором признаков, валидацией моделей и оформлением результатов.",
        ],
    },
    {
        "name": "Frontend SPA",
        "core_skills": ["JavaScript / TypeScript", "React", "HTML & CSS", "Tailwind CSS", "Git & GitHub"],
        "extra_skills": ["State Management", "Управление пет-проектом", "Подготовка к собеседованиям", "Code Review и чистый код"],
        "mentor_bios": [
            "Frontend Team Lead, разрабатываю крупные SPA-приложения на React и TypeScript. Научу правильно проектировать компоненты и работать с состоянием.",
            "Веб-разработчик, специализируюсь на современном интерфейсе, Tailwind CSS и интеграции с REST API. Помогу собрать сильное портфолио.",
        ],
        "mentee_bios": [
            "Осваиваю верстку на HTML/CSS и базовый JavaScript, хочу перейти на React и TypeScript для создания веб-приложений.",
            "Делаю фронтенд для командного MVP, нужна помощь с архитектурой React-компонентов, роутингом и запросами к бэкенду.",
        ],
    },
    {
        "name": "DevOps & Infrastructure",
        "core_skills": ["Docker", "Linux & Bash", "CI/CD", "Git & GitHub", "PostgreSQL"],
        "extra_skills": ["Kubernetes", "Python", "Системный дизайн"],
        "mentor_bios": [
            "DevOps-инженер, настраиваю CI/CD пайплайны, Docker-инфраструктуру и кластеры Kubernetes. Помогу упаковать приложение и настроить автодеплой.",
            "Системный инженер с опытом администрирования Linux-серверов и баз данных. Объясню сети, контейнеризацию и мониторинг.",
        ],
        "mentee_bios": [
            "Хочу научиться работать в терминале Linux, писать Docker-файлы и настраивать автоматическую проверку кода через GitHub Actions.",
            "Разрабатываю пет-проект и хочу разобраться, как правильно развернуть бэкенд и базу данных на удалённом сервере в Docker.",
        ],
    },
    {
        "name": "Career & Soft Skills",
        "core_skills": ["Подготовка к собеседованиям", "Алгоритмы и структуры данных", "Управление пет-проектом", "Code Review и чистый код"],
        "extra_skills": ["Системный дизайн", "Публичные выступления", "Git & GitHub", "Python"],
        "mentor_bios": [
            "Технический лид и ментор карьерного трека. Провожу мок-собеседования, помогаю упаковать резюме и выстроить план развития до Middle.",
            "Продуктовый и технический наставник: помогаю студенческим командам доводить пет-проекты до MVP и уверенно защищать их на питчах.",
        ],
        "mentee_bios": [
            "Готовлюсь к первым техническим собеседованиям, решаю задачи на алгоритмы и структуры данных. Нужен взгляд со стороны и ревью резюме.",
            "Участвую в командном проекте в университете, хочу научиться планировать спринты, проводить код-ревью и готовить презентацию защиты.",
        ],
    },
]

GOALS = ["Трудоустройство", "Пет-проект", "Учёба", "Смена стека"]


def seed_database() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing_skills = db.scalar(select(Skill))
        if existing_skills:
            print("База данных уже содержит справочник навыков. Пропускаем повторную генерацию.")
            return

        skill_map: dict[str, Skill] = {}
        for name, category, keywords in SKILLS_DATA:
            skill = Skill(name=name, category=category, keywords=keywords)
            db.add(skill)
            skill_map[name] = skill
        db.flush()

        default_password = get_password_hash("demo1234")

        demo_mentee = User(
            email="vasya.demo@mentormatch.ru",
            hashed_password=default_password,
            full_name="Василий Новичков (Демо Менти)",
            role="mentee",
            bio="Изучаю Python, FastAPI и анализ данных. Хочу сделать учебный пет-проект с машинным обучением и подготовиться к стажировке.",
            goal="Трудоустройство",
            timezone_offset=3,
        )
        db.add(demo_mentee)
        db.flush()
        for s_name, lvl in [("Python", 1), ("FastAPI", 1), ("Machine Learning", 1), ("PostgreSQL", 1)]:
            db.add(UserSkill(user_id=demo_mentee.id, skill_id=skill_map[s_name].id, level=lvl))

        demo_mentor = User(
            email="petr.demo@mentormatch.ru",
            hashed_password=default_password,
            full_name="Пётр Сеньоров (Демо Ментор)",
            role="mentor",
            bio="Senior Python & ML разработчик. Проектирую сервисы на FastAPI и PostgreSQL, внедряю модели машинного обучения и помогаю джунам с трудоустройством.",
            goal="Трудоустройство",
            timezone_offset=3,
        )
        db.add(demo_mentor)
        db.flush()
        for s_name, lvl in [
            ("Python", 4),
            ("FastAPI", 4),
            ("Machine Learning", 3),
            ("PostgreSQL", 4),
            ("Docker", 3),
        ]:
            db.add(UserSkill(user_id=demo_mentor.id, skill_id=skill_map[s_name].id, level=lvl))

        roles_pool = ["mentor"] * 29 + ["mentee"] * 49
        random.shuffle(roles_pool)

        for idx, role in enumerate(roles_pool, start=1):
            arch = random.choice(ARCHETYPES)
            is_mentor = role == "mentor"
            full_name = fake.name_male() if random.random() > 0.45 else fake.name_female()
            email = f"{role}{idx}@mentormatch.ru"
            bio = random.choice(arch["mentor_bios"] if is_mentor else arch["mentee_bios"])
            goal = random.choice(GOALS)
            tz = random.choice([0, 2, 3, 3, 3, 4, 5, 7])

            user = User(
                email=email,
                hashed_password=default_password,
                full_name=full_name,
                role=role,
                bio=bio,
                goal=goal,
                timezone_offset=tz,
            )
            db.add(user)
            db.flush()

            chosen_skills = random.sample(arch["core_skills"], k=random.randint(3, 4))
            chosen_skills += random.sample(arch["extra_skills"], k=random.randint(1, 2))

            for s_name in set(chosen_skills):
                level = random.choice([3, 3, 4, 4]) if is_mentor else random.choice([1, 1, 2, 2])
                db.add(UserSkill(user_id=user.id, skill_id=skill_map[s_name].id, level=level))

        db.commit()
        print(f"Успешно создано навыков: {len(SKILLS_DATA)}")
        print("Успешно сгенерировано пользователей: 80 (30 менторов и 50 менти). Пароль для всех: demo1234")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
