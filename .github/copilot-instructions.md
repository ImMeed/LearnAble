---
description: "Use when: implementing LearnAble phases, checking phase gates, writing phase reports, and enforcing quality/security/consistency checks"
---

# LearnAble Phase Governance

## Execution Order

1. Work in strict phase order from `plan.md`.
2. Do not start phase `N+1` while phase `N` is blocked.
3. Implement only `MVP required` items unless user explicitly asks for `Post-MVP parity`.

## Required Per-Phase Cycle

For each phase, run this exact loop:

1. Confirm dependencies are complete and phase is unlocked.
2. Implement only in-scope requirements for that phase.
3. Run verification checks:
   - backend migrations status and upgrade path
   - backend tests
   - frontend build (and tests when available)
4. Perform quality review with explicit verdicts:
   - security
   - maintainability
   - modularity
   - scalability
5. Audit inconsistencies between docs, schema, APIs, and behavior.
6. Record blockers with remediation steps and ownership notes.
7. Update `phaseN.md` and decide gate verdict (`READY` or `BLOCKED`).

## Stop Conditions

Stop forward implementation and mark the phase blocked when any of the following is true:

1. A dependency phase is incomplete.
2. Required tests fail and are not fixed in this cycle.
3. Data integrity or transaction invariants are not guaranteed.
4. Role or policy guards are missing for sensitive endpoints.

## Domain Invariants

1. Economy writes are backend-authoritative.
2. Spend flows are atomic in one DB transaction.
3. Points are spendable, XP is non-spendable.
4. Parent-facing support notifications require psychologist confirmation.
5. AI output must remain educational and non-diagnostic.

## Report Contract

`phaseN.md` must include:

1. Scope checklist and status.
2. Code and migration changes.
3. Verification evidence.
4. Quality review verdicts.
5. Inconsistencies and blockers.
6. Gate decision and next action.

## Full-Stack Execution Contract (Always On)

### MCP Usage Policy
1. Before implementation, choose MCP tools by task:
   - Database/schema/data checks: `dbhub`
   - GitHub PR/issues/review context: `github-mcp-server`
   - External package/framework docs: `context7`
   - Docs conversion/extraction: `markitdown`
   - Runtime metrics/health checks: `netdata`
2. If an MCP server is unavailable, continue with local repo evidence and state the gap explicitly.
3. Never block delivery waiting on MCP unless the task is impossible without external data.

### Default Task Loop
For each feature/phase:
1. Validate scope and dependencies.
2. Implement minimal in-scope change.
3. Run verification gates:
   - backend migration status + upgrade path
   - backend tests
   - frontend build (and tests when available)
4. Perform quality verdicts:
   - security
   - maintainability
   - modularity
   - scalability
5. Report findings, blockers, and gate verdict.

### Full-Stack Safety Rules
1. No destructive git commands unless explicitly requested.
2. Keep economy and spend operations transaction-safe and backend-authoritative.
3. Enforce role guards on sensitive endpoints.
4. Keep AI outputs educational and non-diagnostic.
5. Localize user-facing messages for AR/EN where applicable.

### Evidence Standard
Every completion must include:
1. What changed.
2. Exact verification commands run.
3. Pass/fail outcomes.
4. Residual risks or blockers.
