---
description: "Use when: writing or updating LearnAble phase reports with required evidence and gate verdicts"
applyTo: "phase*.md"
---

# Phase Report Rules

Each `phaseN.md` file must contain the sections below in this order:

1. Scope Checklist
2. Code and Migration Changes
3. Verification Evidence
4. Quality Review
5. Inconsistencies and Blockers
6. Gate Decision and Next Action

## Mandatory Evidence

1. Show migration state verification for backend.
2. Show backend test command and result summary.
3. Show frontend build command and result summary.
4. Provide explicit quality verdict lines for:
   - security
   - maintainability
   - modularity
   - scalability

## Blocking Rules

Mark phase as `BLOCKED` when any stop condition is present:

1. dependency phase incomplete
2. required tests failing
3. transaction invariants not guaranteed
4. missing role or policy guards on sensitive paths
