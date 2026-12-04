from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[2]
APP_ROOT = BACKEND_ROOT.parent
FRONTEND_DIST = APP_ROOT / "frontend" / "dist"


def frontend_home() -> str:
    if (FRONTEND_DIST / "index.html").is_file():
        return "http://localhost:8000"
    return "http://localhost:5173"
