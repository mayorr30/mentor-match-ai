from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import app.models  # noqa: F401
from app.api.auth import router as auth_router
from app.api.matches import router as matches_router
from app.api.skills import router as skills_router
from app.api.users import router as users_router
from app.core.database import Base, engine
from scripts.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_database()
    yield


app = FastAPI(
    title="MentorMatch AI API",
    description="API системы подбора наставников и подопечных с ML-автотегами",
    version="0.4.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(skills_router)
app.include_router(matches_router)


@app.get("/api/health", tags=["System"])
def health_check():
    return {"status": "ok", "service": "mentor-match-ai-backend"}