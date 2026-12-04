import re
from pathlib import Path


UPLOAD_DIR = Path("uploads").resolve()
MAX_RESUME_BYTES = 10 * 1024 * 1024


def _safe_filename(filename: str) -> str:
    name = Path(filename or "resume").name
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name).strip("._")
    return (name or "resume")[:100]


def ensure_resume_inside_storage(stored: str) -> Path:
    if stored is None or not str(stored).strip():
        raise ValueError("Resume path is missing")

    path = Path(stored)
    if not path.is_absolute():
        path = Path.cwd() / path
    path = path.resolve()

    if path != UPLOAD_DIR and UPLOAD_DIR not in path.parents:
        raise ValueError("Resume path is not allowed")
    return path


def save_resume_file(application_id, filename, file_data):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_path = UPLOAD_DIR / f"{int(application_id)}_{_safe_filename(filename)}"
    file_path.write_bytes(file_data)
    return str(file_path)


def delete_resume_file(file_path):
    try:
        path = ensure_resume_inside_storage(file_path)
    except ValueError:
        return
    if path.is_file():
        path.unlink()
