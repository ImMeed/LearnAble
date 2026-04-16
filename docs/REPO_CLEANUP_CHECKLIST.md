# Repository Cleanup Checklist

## Completed

- [x] Created rollback checkpoint before cleanup.
- [x] Normalized Alembic migration filename for revision `20260416_0012`.
- [x] Fixed Alembic metadata bootstrap imports and removed duplicated path bootstrap.
- [x] Converted schema reconciliation downgrade to explicit no-op to avoid reintroducing drift-only objects.
- [x] Removed local environment files from repo content (`backend/.env`, `frontend/.env`).
- [x] Sanitized root environment template placeholders.
- [x] Hardened `.gitignore` for build/test/artifact/env patterns.
- [x] Removed generated artifacts (`frontend/build.log`, `frontend/test_output.txt`, `frontend/test-result.txt`, `frontend/tsconfig.tsbuildinfo`).
- [x] Removed legacy planning artifacts from the clean-repo target (`attention-score-phases/`, `implementation-roadmap.md`, `session1.md`, `PRD_learnable_attention_score.md`, root `package-lock.json`).
- [x] Added runbooks: root README fixes, backend README expansion, frontend README, quick start doc.
- [x] Fixed backend integration assertion drift in classroom test.

## Remaining Manual Item

- [ ] Close any process using `_CS-ISIMM_LearnAble.pdf` and remove the file if not needed in the clean repo.

## Recovery Point

- Branch: `checkpoint/pre-cleanup-20260416-232052`
- Tag: `checkpoint-pre-cleanup-20260416-232052`
- Bundle: `../LearnAble-20260416-232052.bundle`
- Working diff snapshot: `../LearnAble-20260416-232052-working.diff`
- Staged diff snapshot: `../LearnAble-20260416-232052-staged.diff`
- Untracked snapshot: `../LearnAble-20260416-232052-untracked.txt`

## Recovery Commands

```powershell
# Restore branch state
Set-Location d:/Projects/LearnAble
git checkout checkpoint/pre-cleanup-20260416-232052

# Or restore from tag
git checkout checkpoint-pre-cleanup-20260416-232052

# Or restore from bundle
Set-Location d:/Projects
git clone .\LearnAble-20260416-232052.bundle LearnAble-restore
```
