---
description: "Use when: selecting repeatable workflows for phase execution, gate checks, and phase report generation"
---

# LearnAble Agent Workflows

## phase-execute

Use when implementing a single unlocked phase end-to-end.

Inputs:

1. `phase_number`
2. `requirements_subset`
3. `constraints` (optional)

Outputs:

1. Implemented code changes limited to the phase scope.
2. Full verification run results.
3. Updated `phase{phase_number}.md`.
4. Gate verdict: `READY` or `BLOCKED`.

## phase-gate-check

Use before phase closure and before starting the next phase.

Checks:

1. Dependency readiness.
2. Transaction and role invariants.
3. Security, maintainability, modularity, scalability.
4. Inconsistency and blocker audit.

Outputs:

1. Pass/fail checklist.
2. Required remediations for any failed item.

## phase-report

Use at the end of each phase cycle.

Actions:

1. Summarize completed vs pending scope items.
2. Add verification commands and outcomes.
3. Add quality verdicts and residual risks.
4. Record blockers and inconsistent states.

Output:

1. A complete `phaseN.md` report aligned to the repository template.
