# LearnAble Implementation Roadmap

This roadmap reflects current implementation in the repository and near-term delivery priorities.

## 1. Delivered Foundations

### Platform core

- FastAPI app composition with domain routers.
- JWT auth and role-based authorization.
- Locale middleware (`ar`/`en`) and localized error envelopes.
- PostgreSQL schema managed by Alembic migrations.

### Learning workflows

- Study flow (screening, lessons, assist, flashcards/games, completion).
- Quiz lifecycle with rewards and wallet/ledger side effects.
- Course system for teacher authoring and student progression.
- Classroom system with invite joins and course assignment.

### Supervision and support

- Teacher presence and assistance request/scheduling.
- Psychologist review and support confirmation flow.
- Parent notification gating after psychologist confirmation.

### Community and engagement

- Forum spaces/posts/comments/votes/reports/moderation.
- Gamification progression and progress summary.
- Library entitlements and atomic redeem flow.
- Spelling and reading-lab modules.

### Realtime

- Call room creation and signaling over WebSocket.
- Validation/rate limits for signaling payloads.
- Attention metrics channel integrated as a feature-flagged call enhancement.

## 2. Current Workstream Priorities

### Priority A: End-to-end product hardening

- Expand integration tests for multi-role workflows across dashboards.
- Add richer negative-path coverage for call/auth/role gates.
- Continue contract checks for localization and invariant safety.

### Priority B: Attention call hardening

- Improve device fallback behavior and stale-data UX.
- Add deterministic end-to-end call tests with attention message transport.
- Tune thresholds and sampling based on real classroom signals.

### Priority C: Frontend completion

- Replace placeholder quiz/library pages with full backend integrations.
- Continue dashboard parity and polish across locale variants.
- Consolidate route-level UX consistency for AR and EN.

## 3. Next Milestones

### Milestone 1: Stability and test confidence

- Outcome: stronger release confidence for multi-domain flows.
- Success criteria:
  - broader backend integration coverage across teacher/student/parent/psychologist/admin journeys
  - fewer regression escapes in role or locale-sensitive endpoints

### Milestone 2: Attention feature readiness

- Outcome: call attention feature is robust enough for controlled rollout.
- Success criteria:
  - resilient client behavior under camera/network/device constraints
  - verified signaling transport and UI behavior in realistic call sessions

### Milestone 3: Frontend functional parity

- Outcome: user-facing routes align with implemented backend domains.
- Success criteria:
  - production pages for currently-placeholder areas
  - documented API contracts and predictable role-gated navigation

## 4. Risks and Controls

- Risk: cross-role authorization regressions in large feature surface.
  - Control: role-specific integration test suites and defensive contract assertions.

- Risk: websocket/call edge cases under reconnection and high message load.
  - Control: schema validation, payload size limits, reconnect tests.

- Risk: locale drift between frontend routes and backend response shaping.
  - Control: explicit `x-lang` handling and locale-prefixed route checks.

## 5. Tracking Guidance

- Treat implementation status as code-and-tests driven.
- Keep docs synchronized with routers, migrations, and test contracts.
- For major changes, update `README.md`, backend API docs, and integration guardrails in the same change set.
