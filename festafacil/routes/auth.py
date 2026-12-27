# Arquivo inicial do projeto FestaFácil


"""
Cadastro e login do fornecedor.

Regra de segurança importante aqui: a senha NUNCA é guardada como veio.
Ela passa por um "hash" (pwd_context.hash) — uma transformação que não
dá pra desfazer. Pra conferir login, a gente não descobre a senha
original, só confere se o hash bate (pwd_context.verify).
"""
import os
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status



from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from database import get_db
from models.fornecedor import Fornecedor
from schemas.fornecedor import FornecedorCadastro, FornecedorLogin, FornecedorResposta

router = APIRouter(prefix="/auth", tags=["auth"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# A chave vem de uma variável de ambiente (configurada no Render). O
# valor fixo aqui só existe pra você conseguir rodar o projeto no seu
# computador, sem precisar configurar nada — ele NUNCA é usado em
# produção, porque lá a variável SECRET_KEY sempre vai estar definida.
SECRET_KEY = os.environ.get("SECRET_KEY", "chave-so-para-testes-no-seu-computador")

ALGORITHM = "HS256"
EXPIRA_EM_MINUTOS = 60 * 24 * 7  # token vale por 7 dias


def criar_token(fornecedor_id: int) -> str:
    expira = datetime.utcnow() + timedelta(minutes=EXPIRA_EM_MINUTOS)
    dados = {"sub": str(fornecedor_id), "exp": expira}
    return jwt.encode(dados, SECRET_KEY, algorithm=ALGORITHM)


@router.post("/cadastro", response_model=FornecedorResposta)
def cadastrar(dados: FornecedorCadastro, db: Session = Depends(get_db)):
    existe = db.query(Fornecedor).filter(Fornecedor.email == dados.email).first()
    if existe:
        raise HTTPException(status_code=400, detail="Esse e-mail já está cadastrado.")

    fornecedor = Fornecedor(
        nome=dados.nome,
        email=dados.email,
        senha_hash=pwd_context.hash(dados.senha),
        telefone=dados.telefone,
        cidade=dados.cidade,
        descricao=dados.descricao,
    )
    db.add(fornecedor)
    db.commit()
    db.refresh(fornecedor)
    return fornecedor


@router.post("/login")
def login(dados: FornecedorLogin, db: Session = Depends(get_db)):
    fornecedor = db.query(Fornecedor).filter(Fornecedor.email == dados.email).first()

    credenciais_invalidas = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="E-mail ou senha incorretos.",
    )

    if not fornecedor:
        raise credenciais_invalidas
    if not pwd_context.verify(dados.senha, fornecedor.senha_hash):
        raise credenciais_invalidas

    token = criar_token(fornecedor.id)
    return {"access_token": token, "token_type": "bearer"}


# A partir daqui: usado pelas outras rotas (painel do fornecedor) pra
# descobrir QUEM está fazendo a requisição, a partir do token enviado.

security = HTTPBearer()


def get_fornecedor_atual(
    credenciais: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> Fornecedor:
    token_invalido = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido ou expirado. Faça login novamente.",
    )

    try:
        payload = jwt.decode(credenciais.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        fornecedor_id = int(payload.get("sub"))
    except (JWTError, TypeError, ValueError):
        raise token_invalido

    fornecedor = db.query(Fornecedor).filter(Fornecedor.id == fornecedor_id).first()
    if not fornecedor:
        raise token_invalido

    return fornecedor
