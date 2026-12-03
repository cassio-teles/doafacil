from pathlib import Path
from app import create_app

# Configuration lives outside the public source repository.
private = Path.home() / ".doafacil"
application = create_app({
    "SECRET_KEY": (private / "secret").read_text().strip(),
    "DATABASE_PATH": str(private / "doafacil.sqlite3"),
    "SESSION_COOKIE_SECURE": True,
})
