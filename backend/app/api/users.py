from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.auth import serialize_user
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.entities import Skill, User, UserSkill
from app.schemas.auth import UserOut
from app.schemas.profile import UserUpdate

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/demo-list", response_model=list[UserOut])
def get_demo_users(limit: int = 12, db: Session = Depends(get_db)):
    users = db.scalars(select(User).order_by(User.id).limit(limit)).all()
    return [serialize_user(u) for u in users]


@router.put("/me", response_model=UserOut)
def update_my_profile(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.full_name is not None:
        current_user.full_name = payload.full_name
    if payload.bio is not None:
        current_user.bio = payload.bio
    if payload.goal is not None:
        current_user.goal = payload.goal
    if payload.timezone_offset is not None:
        current_user.timezone_offset = payload.timezone_offset

    if payload.skills is not None:
        skill_ids = {item.skill_id for item in payload.skills}
        existing_skills = db.scalars(select(Skill).where(Skill.id.in_(skill_ids))).all()
        if len(existing_skills) != len(skill_ids):
            raise HTTPException(status_code=400, detail="Один или несколько skill_id не найдены")

        current_user.skills.clear()
        db.flush()
        for item in payload.skills:
            current_user.skills.append(
                UserSkill(user_id=current_user.id, skill_id=item.skill_id, level=item.level)
            )

    db.commit()
    db.refresh(current_user)
    return serialize_user(current_user)