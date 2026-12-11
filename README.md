
# Minha API de Tarefas

API REST desenvolvida com Python e FastAPI para gerenciamento de tarefas.

## Tecnologias utilizadas

- Python 3.14
- FastAPI
- SQLAlchemy
- SQLite
- Poetry
- Docker / Podman

## Funcionalidades

- Listar tarefas com paginação e ordenação.
- Adicionar tarefas.
- Concluir tarefas.
- Remover tarefas.
- Autenticação HTTP Basic.

## Configuração

1. Clone o repositório.
2. Crie seu arquivo `.env` com base no `.env.example`.
3. Preencha as variáveis de ambiente necessárias.

## Execução com Docker Compose

```bash
docker compose up --build
```

Caso utilize Podman:

```bash
podman compose up --build
```

A API estará disponível em:

http://localhost:8000

A documentação interativa estará disponível em:

http://localhost:8000/docs

## Autenticação

As rotas de gerenciamento exigem autenticação HTTP Basic.

Configure o usuário e a senha no arquivo `.env`.