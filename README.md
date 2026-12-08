# MECAUTO

Sistema de apoio ao diagnóstico automotivo com frontend em HTML/CSS/JavaScript, API em FastAPI, validação com Pydantic, inferência em SWI-Prolog e histórico em MongoDB.

> Os resultados são possibilidades baseadas nos sintomas informados e não substituem a avaliação de um profissional.

## Requisitos

- Python 3.11 ou superior
- Docker e Docker Compose
- SWI-Prolog instalado e disponível no PATH (`swipl`)

## 1. Configurar o ambiente

Na raiz do repositório, crie o arquivo de ambiente local:

```bash
cp backend/.env.example backend/.env
```

O arquivo `backend/.env` não deve ser versionado. Ajuste `SWIPL_PATH` se o executável do SWI-Prolog não estiver disponível como `swipl`.

## 2. Iniciar o MongoDB

Na raiz do projeto:

```bash
docker compose up -d mongodb
```

Verifique o estado do container:

```bash
docker compose ps
```

O banco utiliza o volume Docker `mecauto_mongodb_data`, preservando os dados entre reinicializações do container.

Para parar o banco sem apagar os dados:

```bash
docker compose down
```

Para apagar também os dados persistidos (ação destrutiva):

```bash
docker compose down -v
```

## 3. Instalar dependências Python

Na raiz do projeto:

```bash
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# No Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r backend/requirements-dev.txt
```

## 4. Iniciar a API e o frontend integrado

```bash
cd backend
uvicorn main:app --reload
```

Acesse:

- Frontend: http://127.0.0.1:8000/frontend/
- Documentação da API: http://127.0.0.1:8000/docs
- Endpoint: `POST http://127.0.0.1:8000/diagnostico`

## 5. Executar o frontend pelo Live Server

Com a API ainda em execução, abra `frontend/inicio.html` pelo VS Code Live Server, preferencialmente em `http://127.0.0.1:5500/inicio.html`.

O JavaScript detecta a porta `5500` e envia a requisição para `http://127.0.0.1:8000`. O CORS da API já permite as origens `localhost:5500` e `127.0.0.1:5500`.

Não abra o HTML diretamente pelo protocolo `file://`; utilize o FastAPI ou um servidor HTTP local.

## 6. Testes

Na raiz do projeto, com o ambiente virtual ativado:

```bash
cd backend
pytest
```

Os testes de persistência utilizam `mongomock`, então não exigem um MongoDB real. Os testes que dependem do SWI-Prolog são ignorados automaticamente quando `swipl` não está instalado.

## Estrutura principal

```text
MECAUTO/
├── backend/
│   ├── config/       # Configurações e variáveis de ambiente
│   ├── database/     # Cliente e conexão MongoDB
│   ├── routes/       # Endpoints FastAPI
│   ├── schemas/      # Modelos e validações Pydantic
│   ├── services/     # Integrações Prolog e histórico MongoDB
│   ├── tests/        # Testes automatizados
│   ├── main.py
│   └── CONTRATO_API.md
├── frontend/
│   ├── css/
│   ├── img/
│   ├── js/
│   └── inicio.html
├── prolog/
│   └── diagnostico.pl
└── compose.yaml
```
