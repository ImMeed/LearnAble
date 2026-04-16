# Recommended Structure for the New Clean Repository

## Keep at Root

- `backend/`
- `frontend/`
- `docs/`
- `docker-compose.yml`
- `README.md`
- `.env.example`
- `.gitignore`

## Backend

- `backend/app/`
- `backend/alembic/`
- `backend/tests/`
- `backend/scripts/`
- `backend/alembic.ini`
- `backend/requirements.txt`
- `backend/.env.example`
- `backend/README.md`

## Frontend

- `frontend/src/`
- `frontend/public/`
- `frontend/docs/`
- `frontend/package.json`
- `frontend/package-lock.json`
- `frontend/.env.example`
- `frontend/README.md`

## Docs

- `docs/QUICK_START.md`
- `docs/MIGRATIONS_STATUS.md`
- `docs/REPO_CLEANUP_CHECKLIST.md`
- `docs/NEW_REPO_STRUCTURE.md`

## Exclude from Clean Repo

- Local env files (`backend/.env`, `frontend/.env`)
- Generated artifacts (`*.tsbuildinfo`, build logs, test output logs)
- Legacy planning folders/files (phase and session notes)
- Personal or non-project binary artifacts (for example unrelated PDFs)

## Initialization and Verification Commands

```powershell
# 1) Clone and open repo
Set-Location <parent-folder>
git clone <new-repo-url>
Set-Location <new-repo-folder>

# 2) Start DB
docker compose up -d postgres

# 3) Backend setup
Set-Location backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env

# 4) Migrations
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m alembic current

# 5) Backend tests
..\.venv\Scripts\python.exe -m pytest -q

# 6) Frontend setup and build
Set-Location ..\frontend
npm install
Copy-Item .env.example .env
npm run build

# 7) Run apps (optional smoke)
# backend terminal:
Set-Location ..\backend
uvicorn app.main:app --reload

# frontend terminal:
Set-Location ..\frontend
npm run dev
```
