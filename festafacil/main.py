# Arquivo inicial do projeto FestaFácil

"""
Arquivo principal: só liga tudo. Não tem regra de negócio aqui dentro
de propósito — cada coisa fica no arquivo dela (models/, routes/).
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database import Base, engine

# Importamos todos os models aqui pra garantir que o SQLAlchemy
# "conhece" todas as tabelas antes de criar o banco.
from models import categoria, fornecedor, servico, agenda  # noqa: F401

app = FastAPI(title="FestaFácil")

# CORS: por enquanto liberado pra qualquer origem, só pra facilitar o
# desenvolvimento. Antes de publicar de verdade, isso deve ser trocado
# pra liberar só o endereço real do site (ex: https://festafacil.com.br).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://viannay2.github.io"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    # Cria as tabelas no banco (se ainda não existirem). Não apaga
    # nem altera tabelas que já existem.
    Base.metadata.create_all(bind=engine)


@app.get("/")
def raiz():
    return {"status": "ok", "app": "FestaFácil"}



from routes import admin, auth, fornecedores, publico

app.include_router(auth.router)
app.include_router(fornecedores.router)
app.include_router(publico.router)
app.include_router(admin.router)
# Serve as telas (HTML/CSS/JS) em /app — ex: http://127.0.0.1:8000/app/index.html
app.mount("/app", StaticFiles(directory="frontend", html=True), name="frontend")



# A próxima rota (página pública) entra aqui quando for criada:
# from routes import publico
# app.include_router(publico.router)



