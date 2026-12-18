from pydantic import BaseModel, ConfigDict, Field


class SkillOut(BaseModel):
    id: int
    name: str
    category: str

    model_config = ConfigDict(from_attributes=True)


class UserSkillIn(BaseModel):
    skill_id: int
    level: int = Field(ge=1, le=4)


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    bio: str | None = None
    goal: str | None = Field(default=None, max_length=100)
    timezone_offset: int | None = Field(default=None, ge=-12, le=14)
    skills: list[UserSkillIn] | None = None