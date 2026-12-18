from pydantic import BaseModel

from app.schemas.auth import UserOut


class MatchedSkillOut(BaseModel):
    skill_id: int
    skill_name: str
    category: str
    mentee_level: int
    mentor_level: int
    fit_coefficient: float


class MatchCandidateOut(BaseModel):
    candidate: UserOut
    total_score: float
    match_percent: int
    skills_score: float
    goal_score: float
    tz_score: float
    tz_diff: int
    matched_skills: list[MatchedSkillOut]