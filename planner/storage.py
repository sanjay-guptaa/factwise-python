
import json
from pathlib import Path
from threading import RLock

BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "db"
DB_DIR.mkdir(parents=True, exist_ok=True)

_lock = RLock()


def read_data(filename):
    path = DB_DIR / filename

    with _lock:
        if not path.exists():
            return []

        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Invalid JSON in {filename}"
            ) from exc

    if not isinstance(data, list):
        raise ValueError(f"{filename} must contain a JSON list")

    return data


def write_data(filename, data):
    path = DB_DIR / filename
    temporary_path = path.with_suffix(path.suffix + ".tmp")

    with _lock:
        with temporary_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)

        temporary_path.replace(path)
