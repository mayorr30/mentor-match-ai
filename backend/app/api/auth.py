from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    create_access_token,
    get_current_user,
    get_password_hash,
    verify_password,
)
from app.models.entities import User
from app.schemas.auth import Token, UserOut, UserRegister, UserSkillOut

router = APIRouter(prefix="/api/auth", tags=["Auth"])


def serialize_user(user: User) -> UserOut:
    skills_out = [
        UserSkillOut(
            skill_id=us.skill.id,
            skill_name=us.skill.name,
            category=us.skill.category,
            level=us.level,
        )
        for us in user.skills
        if us.skill is not None
    ]
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        bio=user.bio,
        goal=user.goal,
        timezone_offset=user.timezone_offset,
        skills=skills_out,
    )


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing:
        raise HTTPException(status_code=400, detail="Пользователь с таким email уже зарегистрирован")

    user = User(
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name,
        role=payload.role,
        bio=payload.bio,
        goal=payload.goal,
        timezone_offset=payload.timezone_offset,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=user.id)
    return Token(access_token=token, user=serialize_user(user))


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == form_data.username))
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
        )

    token = create_access_token(subject=user.id)
    return Token(access_token=token, user=serialize_user(user))


@router.get("/me", response_model=UserOut)
def read_me(current_user: User = Depends(get_current_user)):
    return serialize_user(current_user)


@router.post("/demo-login/{user_id}", response_model=Token)
def demo_login(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Демо-пользователь не найден")

    token = create_access_token(subject=user.id)
    return Token(access_token=token, user=serialize_user(user))