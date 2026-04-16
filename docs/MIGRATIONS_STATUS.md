# Alembic Migration Chain and Verification

## Corrected Linear Chain

1. `20260326_0001`
2. `20260326_0002`
3. `20260327_0003`
4. `20260327_0004`
5. `20260327_0005`
6. `20260327_0006`
7. `20260327_0007`
8. `20260413_0008`
9. `20260414_0009`
10. `20260414_0010`
11. `20260416_0011`
12. `20260416_0012`
13. `20260416_0013`
14. `20260416_0014`
15. `20260416_0015`
16. `20260416_0016`
17. `20260416_0017` (head)

## Key Fixes Applied

- File rename to align migration filename with revision id:
  - `backend/alembic/versions/20260416_0012_student_course_completion.py`
- Alembic env metadata import bootstrap corrected:
  - `backend/alembic/env.py`
- Reconciliation downgrade policy made one-way/no-op:
  - `backend/alembic/versions/20260416_0013_schema_reconciliation.py`

## End-to-End Verification Commands

```powershell
Set-Location d:/Projects/LearnAble/backend
$env:JWT_SECRET_KEY='learnable-tests-jwt-secret-key-2026-min32chars'
$env:DATABASE_URL='postgresql+psycopg://learnable:learnable@localhost:5433/learnable'

..\.venv\Scripts\python.exe -m alembic heads
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m alembic current
..\.venv\Scripts\python.exe -m alembic downgrade -1
..\.venv\Scripts\python.exe -m alembic upgrade head
```

## Result Snapshot

- Single head: `20260416_0017`
- Fresh upgrade to head: success
- Downgrade by one revision and re-upgrade: success
