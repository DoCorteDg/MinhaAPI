# API de Tarefas com FastAPI e Pydantic
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from typing import Optional
import secrets
import logging
import os


from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError

# Configuração do registro de erros
logger = logging.getLogger(__name__)


# Configuração do banco de dados SQLite
DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


# Modelo da tabela de tarefas no banco de dados
class TarefaDB(Base):
    __tablename__ = "tarefas"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    descricao = Column(String, nullable=False)
    concluida = Column(Boolean, default=False, nullable=False)


# Criação da tabela no banco de dados
Base.metadata.create_all(bind=engine)


# Função para gerenciar a sessão do banco de dados
def sessao_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Definição do modelo de dados para uma tarefa
class Tarefa(BaseModel):
    nome: str
    descricao: str
    concluida: bool = False


# Criação da instância do FastAPI
app = FastAPI()

# Credenciais de acesso à API
MEU_USUARIO = os.getenv("API_USERNAME")
MINHA_SENHA = os.getenv("API_PASSWORD")

# Configuração da autenticação básica
security = HTTPBasic()


# Função para verificar as credenciais de acesso
def autenticar_meu_usuario(credentials: HTTPBasicCredentials = Depends(security)):
    is_username_correct = secrets.compare_digest(credentials.username, MEU_USUARIO)
    is_password_correct = secrets.compare_digest(credentials.password, MINHA_SENHA)
    if not (is_username_correct and is_password_correct):
        raise HTTPException(
            status_code=401,
            detail="Usuário ou senha incorretos!",
            headers={"WWW-Authenticate": "Basic"},
        )


# GET - Listar tarefas com paginação e ordenação
@app.get("/tarefas", dependencies=[Depends(autenticar_meu_usuario)])
def listar_tarefas(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1),
    order_by: Optional[str] = Query(None),
    db: Session = Depends(sessao_db),
):

    try:
        consulta = db.query(TarefaDB)

        if order_by == "nome":
            consulta = consulta.order_by(TarefaDB.nome, TarefaDB.id)

        elif order_by == "descricao":
            consulta = consulta.order_by(TarefaDB.descricao, TarefaDB.id)

        elif order_by is not None:
            raise HTTPException(status_code=400, detail="Campo de ordenação inválido!")

        else:
            consulta = consulta.order_by(TarefaDB.id)

        inicio = (page - 1) * size
        tarefas_db = consulta.offset(inicio).limit(size).all()

        return [
            Tarefa(
                nome=tarefa.nome, descricao=tarefa.descricao, concluida=tarefa.concluida
            )
            for tarefa in tarefas_db
        ]

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Erro ao consultar tarefas.")

        raise HTTPException(
            status_code=500, detail="Erro ao consultar tarefas no banco de dados."
        )


# POST - Adicionar uma nova tarefa
@app.post("/adicionar", dependencies=[Depends(autenticar_meu_usuario)])
def adicionar_tarefa(tarefa: Tarefa, db: Session = Depends(sessao_db)):
    try:
        nova_tarefa = TarefaDB(
            nome=tarefa.nome, descricao=tarefa.descricao, concluida=tarefa.concluida
        )

        db.add(nova_tarefa)
        db.commit()

        return {"mensagem": "Tarefa adicionada com sucesso!"}

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Erro ao adicionar tarefa.")

        raise HTTPException(
            status_code=500, detail="Erro ao adicionar tarefa no banco de dados."
        )


# PUT - Concluir uma tarefa
@app.put("/concluir/{nome}", dependencies=[Depends(autenticar_meu_usuario)])
def concluir_tarefa(nome: str, db: Session = Depends(sessao_db)):
    try:
        db_tarefa = (
            db.query(TarefaDB)
            .filter(TarefaDB.nome == nome)
            .order_by(TarefaDB.id)
            .first()
        )

        if not db_tarefa:
            raise HTTPException(status_code=404, detail="Tarefa não encontrada")

        db_tarefa.concluida = True

        db.commit()

        return {"mensagem": "Tarefa concluída com sucesso!"}

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Erro ao atualizar tarefa.")

        raise HTTPException(
            status_code=500, detail="Erro ao atualizar tarefa no banco de dados."
        )


# DELETE - Remover uma tarefa
@app.delete("/remover/{nome}", dependencies=[Depends(autenticar_meu_usuario)])
def remover_tarefa(nome: str, db: Session = Depends(sessao_db)):
    try:
        db_tarefa = (
            db.query(TarefaDB)
            .filter(TarefaDB.nome == nome)
            .order_by(TarefaDB.id)
            .first()
        )

        if not db_tarefa:
            raise HTTPException(status_code=404, detail="Tarefa não encontrada")

        db.delete(db_tarefa)
        db.commit()

        return {"mensagem": "Tarefa removida com sucesso!"}

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Erro ao remover tarefa.")

        raise HTTPException(
            status_code=500, detail="Erro ao remover tarefa no banco de dados."
        )
