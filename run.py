import os
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIR = ROOT_DIR / "frontend"
DIST_DIR = FRONTEND_DIR / "dist"

def build_frontend_if_needed() -> None:
    if DIST_DIR.exists() and (DIST_DIR / "index.html").exists():
        return
    print("[1/3] Сборка React SPA (frontend/dist)...")
    npm_cmd = "npm.cmd" if os.name == "nt" else "npm"
    if not (FRONTEND_DIR / "node_modules").exists():
        subprocess.run([npm_cmd, "install"], cwd=FRONTEND_DIR, check=True)
    subprocess.run([npm_cmd, "run", "build"], cwd=FRONTEND_DIR, check=True)

def seed_database() -> None:
    print("[2/3] Проверка и инициализация базы данных...")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(BACKEND_DIR)
    subprocess.run([sys.executable, str(BACKEND_DIR / "scripts" / "seed.py")], cwd=ROOT_DIR, env=env, check=True)

def start_server() -> None:
    print("[3/3] Запуск единого сервера MentorMatch AI: http://127.0.0.1:8000")
    sys.path.insert(0, str(BACKEND_DIR))
    os.environ["PYTHONPATH"] = str(BACKEND_DIR)
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        app_dir=str(BACKEND_DIR),
        reload=False,
    )

if __name__ == "__main__":
    build_frontend_if_needed()
    seed_database()
    start_server()