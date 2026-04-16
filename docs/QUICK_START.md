# LearnAble Quick Start

## 1. Start database

```powershell
Set-Location <repo-root>
docker compose up -d postgres
```

## 2. Backend setup

```powershell
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m alembic upgrade head
python -m pytest
```

## 3. Frontend setup

```powershell
Set-Location ..\frontend
npm install
Copy-Item .env.example .env
npm run build
npm run dev
```

## 4. Migration health checks

```powershell
Set-Location ..\backend
python -m alembic history
python -m alembic heads
python -m alembic current
python -m alembic downgrade -1
python -m alembic upgrade head
```
