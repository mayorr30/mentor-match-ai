from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.auth import serialize_user
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import User, UserSkill
from app.schemas.match import MatchCandidateOut, MatchedSkillOut
from app.services.matcher import calculate_match

router = APIRouter(prefix="/api/matches", tags=["Matches"])


@router.get("", response_model=list[MatchCandidateOut])
def get_recommended_matches(
    skill_id: int | None = Query(default=None, description="Фильтр по ID конкретного навыка"),
    min_score: float = Query(default=0.0, ge=0.0, le=1.0, description="Минимальный порог Score"),
    limit: int = Query(default=20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    target_role = "mentor" if current_user.role == "mentee" else "mentee"

    stmt = (
        select(User)
        .where(User.role == target_role, User.id != current_user.id)
        .options(selectinload(User.skills).selectinload(UserSkill.skill))
    )
    candidates = db.scalars(stmt).all()

    results: list[MatchCandidateOut] = []
    for cand in candidates:
        if skill_id is not None:
            cand_skill_ids = {us.skill_id for us in cand.skills}
            if skill_id not in cand_skill_ids:
                continue

        mentee_u = current_user if current_user.role == "mentee" else cand
        mentor_v = cand if current_user.role == "mentee" else current_user

        score_res = calculate_match(mentee=mentee_u, mentor=mentor_v)
        if score_res.total_score < min_score:
            continue

        results.append(
            MatchCandidateOut(
                candidate=serialize_user(cand),
                total_score=score_res.total_score,
                match_percent=round(score_res.total_score * 100),
                skills_score=score_res.skills_score,
                goal_score=score_res.goal_score,
                tz_score=score_res.tz_score,
                tz_diff=score_res.tz_diff,
                matched_skills=[
                    MatchedSkillOut(
                        skill_id=ms.skill_id,
                        skill_name=ms.skill_name,
                        category=ms.category,
                        mentee_level=ms.mentee_level,
                        mentor_level=ms.mentor_level,
                        fit_coefficient=ms.fit_coefficient,
                    )
                    for ms in score_res.matched_skills
                ],
            )
        )

    results.sort(key=lambda r: r.total_score, reverse=True)
    return results[:limit]