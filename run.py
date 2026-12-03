import os
import secrets
from getpass import getpass
from sqlalchemy.orm import Session
from app import create_app
from app.demo import seed_demo

if __name__ == "__main__":
    password = getpass("Senha de demonstração (mínimo 15 caracteres; use a mesma nos próximos acessos): ")
    if len(password) < 15:
        raise SystemExit("Senha muito curta.")
    app = create_app({"SECRET_KEY":secrets.token_hex(32),"SESSION_COOKIE_SECURE":False})
    with Session(app.extensions["doafacil_engine"]) as session:
        seed_demo(session,password)
        session.commit()
    print("Abra http://127.0.0.1:5000 e entre com demo@doafacil.local.")
    app.run(host="127.0.0.1",port=5000,debug=False)
