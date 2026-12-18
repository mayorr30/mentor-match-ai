from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.models.entities import Skill

SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


def setup_module():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    db.add_all([
        Skill(id=1, name="Python", category="backend", keywords="python питон"),
        Skill(id=2, name="FastAPI", category="backend", keywords="fastapi rest api"),
    ])
    db.commit()
    db.close()


def test_end_to_end_matching_flow():
    with TestClient(app) as client:
        # 1. Регистрация ментора
        mentor_res = client.post(
            "/api/auth/register",
            json={
                "email": "mentor@test.ru",
                "password": "secret",
                "full_name": "Опытный Ментор",
                "role": "mentor",
                "bio": "Пишу на Python и FastAPI",
                "goal": "Трудоустройство",
                "timezone_offset": 3,
            },
        )
        assert mentor_res.status_code == 201
        mentor_token = mentor_res.json()["access_token"]

        client.put(
            "/api/users/me",
            headers={"Authorization": f"Bearer {mentor_token}"},
            json={"skills": [{"skill_id": 1, "level": 4}, {"skill_id": 2, "level": 4}]},
        )

        # 2. Регистрация менти
        mentee_res = client.post(
            "/api/auth/register",
            json={
                "email": "mentee@test.ru",
                "password": "secret",
                "full_name": "Новичок Менти",
                "role": "mentee",
                "bio": "Хочу учить питон",
                "goal": "Трудоустройство",
                "timezone_offset": 3,
            },
        )
        assert mentee_res.status_code == 201
        mentee_token = mentee_res.json()["access_token"]

        client.put(
            "/api/users/me",
            headers={"Authorization": f"Bearer {mentee_token}"},
            json={"skills": [{"skill_id": 1, "level": 1}, {"skill_id": 2, "level": 1}]},
        )

        # 3. Запрос рекомендаций для менти
        matches_res = client.get(
            "/api/matches",
            headers={"Authorization": f"Bearer {mentee_token}"},
        )
        assert matches_res.status_code == 200
        data = matches_res.json()
        assert len(data) == 1
        assert data[0]["candidate"]["full_name"] == "Опытный Ментор"
        assert data[0]["match_percent"] == 100