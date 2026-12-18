from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=4, max_length=100)
    full_name: str = Field(min_length=2, max_length=150)
    role: Literal["mentor", "mentee"]
    bio: str = ""
    goal: str = "Трудоустройство"
    timezone_offset: int = Field(default=3, ge=-12, le=14)


class UserSkillOut(BaseModel):
    skill_id: int
    skill_name: str
    category: str
    level: int


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    bio: str
    goal: str
    timezone_offset: int
    skills: list[UserSkillOut] = []

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut