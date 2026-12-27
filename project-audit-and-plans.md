# LearnAble — Project Audit & Plans (updated 2026-07-13, post-recovery)

Scope: full-repo inconsistency audit, the recovery of stash/branch-lost work, and three plans — backend review/fixes, design polish, games/improvement ideas.

---

## Part 0 — Recovery Log (2026-07-13)

**What happened (2026-04-16):** the full messages + bi-weekly questionnaires feature was committed to `submission/judges-20260416` (`1029470`, cleaned by `ab73813`), after which `main` was reset back to `checkpoint/pre-cleanup-20260416-232052`. The reset kept the *untracked* new files (modules, migrations, new pages — all verified byte-identical to the branch) but dropped every *edit to tracked files*, which lived only on the submission branch.

**Restored from `ab73813` into the working tree:**
- `backend/app/db/models/psychologist.py` — `BiWeeklyQuestionnaire` + status enum (was the startup blocker)
- `backend/app/db/models/__init__.py`, `teacher.py`, `alembic/env.py` — model exports/imports (closes the autogenerate-drop hazard)
- Migration rename `0011_student_course_completion` → `0012_...` + simplified `0013_schema_reconciliation`
- `auth/schemas.py`, `auth/service.py` — login/register now return `questionnaire_due_count` (tutors) and `screening_completed` (students)
- `study/schemas.py`, `study/service.py` — screening-pending reminder on lesson lists
- `teacher/schemas.py`, `teacher/service.py`, 3 test files, `backend/README.md`, root `.env.example`
- Frontend: `components/ui/` kit (AppButton, AppInput, SectionHeader, StatusChip, SurfaceCard), `i18n.ts` (+128 messages/questionnaire translations), LoginPage (screening-aware routing), StudentDashboard (+299, messages/help-request UI), ParentDashboard (+153, messages UI), PsychologistDashboard (mounts questionnaire inbox), TeacherDashboard (demo-course cleanup), StudentOnboarding, FocusTimer, `state/auth.ts`

**Verified after restore:** `import app.main` OK; frontend `tsc -b && vite build` clean; vitest 46 passed / 12 failed — the same pre-existing AttentionWidget failures as before the restore, nothing new broke. Backend pytest: see terminal (integration tests need the dockerized Postgres on :5433).

**Still not on any branch (never existed):** the teacher dashboard never mounted `TeacherQuestionnaireTab`, and the teacher "messages" tab still shows notifications — even on the submission branch. The `ui/` kit has zero consumers anywhere. These are genuine to-dos, not lost code.

**Stashes:** `stash@{0}` (spelling-era WIP) is superseded by the 04-16 restore commits; `stash@{1}`/`stash@{2}` are Apr 8–9 rollback safety nets. Safe to keep or drop.

---

## Part 1 — Findings After Recovery

### ✅ Resolved by the recovery
- ~~B1: backend fails to start (missing `BiWeeklyQuestionnaire` model)~~
- ~~M6: messages models absent from `models/__init__.py` / `env.py` (autogenerate would drop tables)~~
- ~~M7: migration filename/revision mismatch (`0011` file with `0012` revision)~~
- ~~H1 (mostly): psychologist inbox wired; student/parent messages UI wired; auth-driven onboarding gating restored~~

### 🟠 High — remaining functional gaps
**H1'. Teacher-side wiring was never written.** `TeacherQuestionnaireTab.tsx` is defined but mounted nowhere; the teacher "messages" tab (`TeacherDashboard.tsx` messages section) renders notifications with a hardcoded fallback instead of `messagesApi` threads. This is the last mile of the recovered feature.

**H2. `_has_concern` polarity bug** (`questionnaires/service.py:65`). Concern flags fire on scores `<= 2` for all section-1/2 items, but "easily distracted", "confuses letters", "struggles with phonics" are negatively phrased — for those, *high* scores are concerning. Needs a per-question polarity map + tests.

**H3. Two parallel questionnaire systems.** Legacy `teacher_questionnaires` (numeric scores, psychologist module) vs new `bi_weekly_questionnaires` (Likert JSONB). Both live. Decide: retire legacy writes or document both instruments.

**H4. Two parallel course readers.** `CoursePage.tsx` (`/student/course/:id`, study lessons) vs `StudentCoursePage.tsx` (`/student/courses/:courseId`, courses domain) with self-admitted duplicated UI. Merge into one reading experience.

**H5. 12 failing frontend tests** — AttentionWidget suite (`i18n.dir` at `AttentionWidget.tsx:103` breaks under the test i18n setup). Pre-existing; unchanged by recovery.

**H6. Games metadata contradicts the backend.** Backend `word_match` = word-matching (AR); frontend relabels it "Math Quest"/math. `focus_sprint` = pomodoro per backend, "Sequence Master"/memory per frontend. "Completed games" = `floor(XP/50)` (fabricated). `gamification/service.py:55` discards `repository.list_games()` and hardcodes the list.

### 🟡 Medium — contract & convention drift
- **M1.** Only questionnaires router uses `/api/…` prefix; the other 19 routers are unprefixed.
- **M2.** Missing backend i18n keys: `QUESTIONNAIRE_NOT_FOUND`, `QUESTIONNAIRE_ACCESS_DENIED`, `THREAD_NOT_FOUND`, `MESSAGE_NOT_FOUND`, **and `SCREENING_RECOMMENDED`** (used by the restored study service) — clients receive raw codes.
- **M3.** Backend emits English display strings as data (`status_label`: "Due"/"Draft"/"Submitted").
- **M4.** `SECTION_QUESTIONS` (12 questionnaire prompts) hardcoded in English and duplicated across both questionnaire components; assorted `onStatus("…")` English literals. (The restored `i18n.ts` has messages/questionnaire keys — the components just don't use them for the prompts.)
- **M5.** Three Postgres enum-label conventions coexist; migration `0017` exists purely to patch the fallout. Standardize new enums on lowercase `values_callable`; write the rule into `backend/README.md`.
- **M8.** Docs drift: ER diagram lacks `message_threads`/`messages`/`bi_weekly_questionnaires`; guardrails doc lacks the new endpoints; root `README.md` step 4 is a broken command (`alembic upgrade head ( $env:PYTHONPATH="."; alembic upgrade head))`); tutor/teacher naming split.
- **M9.** Router registers every page up to 3× by hand (`/x`, `/ar/x`, `/en/x`), with inconsistent coverage. One `localeRoutes()` helper ends the drift.
- **M10.** `/quizzes` and `/library` are placeholder pages over finished backends.

### ⚪ Low
- `twoWeekWindow()` double-invoked in `TeacherQuestionnaireTab.tsx:106`.
- Build artifacts committed (`build.log`, `test-result.txt`, `test_output.txt`, `tsconfig.tsbuildinfo`).
- Stray `backend/test_phase01.py`, `test_ws.py` outside `tests/`.
- Root `README.md` "Backend Status" duplicates what `backend/README.md` now covers post-restore; keep one canonical.

---

## Part 2 — Plan A: Backend Review & Stabilization

1. **Commit the recovered state first** (it is currently uncommitted working-tree changes + untracked files). Suggested: one `feat(messaging): restore messages + bi-weekly questionnaire feature set` commit, so nothing can be lost the same way twice.
2. **Wire the teacher side** (H1'): mount `TeacherQuestionnaireTab` in the teacher dashboard (likely as the questionnaire section of an existing tab, or its own tab) and back the "messages" tab with `messagesApi` threads. Finish with `test_messages_integration.py` green.
3. **Close the i18n gaps** (M2): add the five missing keys to `core/i18n.py`; replace `status_label` English literals with codes (`due`/`draft`/`submitted`) and localize in the two components (M3).
4. **Decide the prefix** (M1): recommend dropping `/api` from the questionnaires router (one line + two frontend call sites) for uniformity.
5. **Fix `_has_concern`** (H2) with an explicit polarity map and two unit tests (clearly-concerning vs clearly-fine).
6. **Questionnaire consolidation decision** (H3): recommend legacy `teacher_questionnaires` goes read-only; psychologist review flow reads `bi_weekly_questionnaires`. Update README + ER diagram with the decision.
7. **Enum convention** (M5): document lowercase-`values_callable` for all new enums in `backend/README.md`; no retroactive data migrations for MVP.
8. **Docs & hygiene sweep** (M8 + Low): sync ER diagram + guardrails with messages/questionnaires; fix the root README migration command; move stray root tests into `tests/`; gitignore build artifacts.

## Part 3 — Plan B: Design Polish

Current layers: 4,573-line legacy `styles.css`; Tailwind-on-tokens utilities (via `uiStyles.ts` string helpers, riddled with `!important` to out-shout the legacy CSS); ~33 inline styles; and — recovered — a real `components/ui/` kit (AppButton, AppInput, SectionHeader, StatusChip, SurfaceCard) with **zero consumers**. The token layer (`theme.css`: light/dark/sepia/high-contrast/dyslexia) is solid and stays the foundation.

**Phase 1 — Adopt the recovered ui/ kit (rules, no redesign)**
- Freeze additions to `styles.css` and to the `actionClass`/`inputClass` string helpers.
- Adopt `ui/` components page-by-page; extend the kit with the missing primitives as they come up (`StatusBanner`/toast with `aria-live`, `EmptyState`, `Skeleton`).

**Phase 2 — Consistency passes (one page per PR)**
- Migration order by traffic: StudentDashboard → StudentGamesPage → TeacherDashboard → Login/Landing → rest. Delete the corresponding `styles.css` blocks as each page moves; retire `!important` overrides with them.
- Merge the duplicate course readers (H4) into one reading experience.
- Replace the `status-line` raw-text pattern with the localized status component everywhere.
- Normalize loading/empty/error states: skeleton → content → localized error with retry.

**Phase 3 — Identity & accessibility**
- RTL audit of every icon/chevron/drag interaction under `ar` (the attention widget already does corner mirroring — extend that rigor shell-wide).
- Arabic typography check at the `clamp()` header sizes (Noto Kufi/Tajawal); dense chips/tables at 1.6 line-height.
- `prefers-reduced-motion` for stagger/hover-translate animations; ≥44px touch targets on kid-facing cards/chips/selects.
- Two-register rule: playful for student surfaces, calm for staff dashboards — codify it so pages stop drifting.
- Localize the remaining hardcoded strings (M4) — polish only counts in both languages.

## Part 4 — Plan C: Games & Product Improvements

Rails available: XP ledger + `GAME_EARN`, badges/levels/streaks, session lifecycle pattern (`SpellingSession`), screening profile, focus timer, attention-score channel, and now `questionnaire_due_count` on login for teacher nudges.

**Fix-first (advertised but fake):**
1. **Word Match (مطابقة الكلمات)** — backend key exists; build it: Arabic word↔picture/meaning matching, dyslexia-friendly type, 3 rounds, `GAME_EARN` on completion, `SpellingSession`-style lifecycle.
2. **Math Quest** — frontend already promises it; make it real (number bonds, short runs, visual manipulatives) instead of a mislabeled `word_match`.
3. **Real stats** — back "completed games" with actual game-session counts; make `list_games` read from the DB it already queries-and-discards.

**New games (Arabic-first, neurodivergent-focused):**
4. **Letter Detective (المحقق الحروفي)** — confusable-letter discrimination (ب/ت/ث، ج/ح/خ، د/ذ، ر/ز); telemetry can pre-fill section 2 of the teacher questionnaire.
5. **Harakat Hero (بطل الحركات)** — hear a word, place the correct diacritic; tiers up to full-sentence tashkeel.
6. **Word Builder (باني الكلمات)** — build word families from roots (ك-ت-ب); morphology → comprehension.
7. **Story Sequencer** — order 3–5 sentence/picture cards; comprehension + executive function.
8. **Focus Garden** — completed FocusTimer pomodoros water a persistent garden; streaks grow trees. One new table, huge ADHD-loop payoff.
9. **Reading Race** — timed oral reading with word highlighting; optional attention-score "focus bonus" gives that pipeline a second consumer.

**Cross-cutting infrastructure (once, benefits all):**
- Generalize spelling tables into `game_sessions` (game_key, status, rounds, score, timestamps) → persistence/streaks/XP for every game, and a DB-backed `list_games`.
- Adaptive difficulty seeded from the screening profile; teacher-assignable games per classroom; "daily quest" using existing streak computation.

**Non-game improvements, highest leverage first:**
- Real `/quizzes` and `/library` pages (backends finished — M10).
- Teacher questionnaire-due badge using `questionnaire_due_count` from login (backend already ships it).
- Leaderboard page over the existing `/rankings` endpoint.
- Notification bell in `DashboardShell` (APIs exist).
- Bi-weekly cadence automation: scheduled job creating "due" notifications, replacing the on-request due-count loop.
- `localeRoutes()` helper to end route triplication (M9).
