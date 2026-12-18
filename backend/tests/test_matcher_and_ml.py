from app.models.entities import Skill, User, UserSkill
from app.services.matcher import calculate_match
from app.services.ml_tagger import SkillAutoTagger


def make_user(user_id: int, role: str, goal: str, tz: int, skills_levels: list[tuple[Skill, int]]) -> User:
    u = User(
        id=user_id,
        email=f"u{user_id}@test.ru",
        hashed_password="x",
        full_name=f"User {user_id}",
        role=role,
        bio="test",
        goal=goal,
        timezone_offset=tz,
    )
    u.skills = [UserSkill(user_id=user_id, skill_id=s.id, level=lvl, skill=s) for s, lvl in skills_levels]
    return u


def test_perfect_match_score():
    py = Skill(id=1, name="Python", category="backend", keywords="python питон")
    ml = Skill(id=2, name="ML", category="ml", keywords="machine learning мл")

    mentee = make_user(1, "mentee", "Трудоустройство", 3, [(py, 1), (ml, 1)])
    mentor = make_user(2, "mentor", "Трудоустройство", 3, [(py, 4), (ml, 3)])

    res = calculate_match(mentee, mentor)
    assert res.total_score == 1.0
    assert res.skills_score == 1.0
    assert res.goal_score == 1.0
    assert res.tz_score == 1.0


def test_peer_and_weaker_mentor_penalties():
    py = Skill(id=1, name="Python", category="backend", keywords="python")
    sql = Skill(id=2, name="PostgreSQL", category="backend", keywords="sql")

    mentee = make_user(1, "mentee", "Пет-проект", 3, [(py, 2), (sql, 3)])
    # Равный уровень по Python (g=0.5) и слабее по PostgreSQL (g=0.0)
    mentor = make_user(2, "mentor", "Учёба", 9, [(py, 2), (sql, 2)])

    res = calculate_match(mentee, mentor)
    assert res.skills_score == 0.25  # (0.5 + 0.0) / 2
    assert res.goal_score == 0.3
    assert res.tz_score == 0.5  # 1 - 6/12
    expected = round(0.65 * 0.25 + 0.20 * 0.3 + 0.15 * 0.5, 4)
    assert res.total_score == expected


def test_tfidf_tagger_lemmatization():
    skills = [
        Skill(id=1, name="Python", category="backend", keywords="python питон асинхронный веб"),
        Skill(id=2, name="Docker", category="devops", keywords="docker докер контейнеры сборка"),
        Skill(id=3, name="React", category="frontend", keywords="react реакт компоненты фронтенд"),
    ]
    tagger = SkillAutoTagger()
    tagger.fit(skills)

    # Проверяем с морфологическими словоформами ("питоне", "контейнерах")
    from unittest.mock import MagicMock
    db_mock = MagicMock()
    db_mock.scalars.return_value.all.return_value = skills

    res = tagger.suggest("Пишу бэкенд на питоне и запускаю в контейнерах", db=db_mock, top_k=2)
    suggested_names = [r["skill_name"] for r in res]
    assert "Python" in suggested_names
    assert "Docker" in suggested_names