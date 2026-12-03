from pathlib import Path
import os
import secrets
from getpass import getpass
from sqlalchemy.orm import Session
from sqlalchemy import select
from app import create_app
from app.demo import seed_demo
from app.models import Usuario

def main():
    private = Path.home() / ".doafacil"
    private.mkdir(mode=0o700, exist_ok=True)
    os.chmod(private, 0o700)
    secret = private / "secret"
    if not secret.exists():
        fd = os.open(secret, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(secrets.token_hex(32))
    app = create_app({"SECRET_KEY": secret.read_text().strip(),
                      "DATABASE_PATH": str(private / "doafacil.sqlite3")})
    with Session(app.extensions["doafacil_engine"]) as session:
        if session.scalar(select(Usuario.id_usuario).limit(1)):
            print("Banco existente preservado.")
            return
        password = getpass("Defina uma senha exclusiva de demonstração (15 caracteres ou mais): ")
        if len(password) < 15:
            raise SystemExit("Senha muito curta; execute novamente.")
        seed_demo(session, password)
        session.commit()
    print("Demonstração preparada. E-mail: demo@doafacil.local")

if __name__ == "__main__":
    main()
