from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Skill
from app.schemas.profile import SkillOut, TagSuggestionOut, TagSuggestRequest
from app.services.ml_tagger import auto_tagger

router = APIRouter(prefix="/api/skills", tags=["Skills"])


@router.get("", response_model=list[SkillOut])
def list_skills(category: str | None = None, db: Session = Depends(get_db)):
    stmt = select(Skill).order_by(Skill.category, Skill.name)
    if category:
        stmt = stmt.where(Skill.category == category)
    return db.scalars(stmt).all()


@router.post("/suggest", response_model=list[TagSuggestionOut])
def suggest_skills(payload: TagSuggestRequest, db: Session = Depends(get_db)):
    return auto_tagger.suggest(text=payload.text, db=db, top_k=payload.top_k)