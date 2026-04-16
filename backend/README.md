# LearnAble Backend

## Prerequisites

- Python 3.11+
- PostgreSQL 16 (repo Docker compose maps it to localhost:5433)

## Setup

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

PowerShell equivalent:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

## Database Migrations

```bash
python -m alembic heads
python -m alembic upgrade head
python -m alembic current
```

## Test

```bash
python -m pytest
```

## Run API

```bash
uvicorn app.main:app --reload
```
