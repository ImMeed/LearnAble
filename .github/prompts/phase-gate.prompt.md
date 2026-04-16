---
description: "Use when: validating a LearnAble phase gate before closure or next-phase unlock"
---

# Phase Gate Check

Inputs:

1. `phase_number`
2. `phase_file`
3. `implemented_changes`

## Checklist

1. Dependencies for this phase are complete and not blocked.
2. Changes are in-scope for this phase only.
3. Verification evidence exists for:
   - migrations status and upgrade path
   - backend tests
   - frontend build (and tests if available)
4. Quality verdicts are explicit for:
   - security
   - maintainability
   - modularity
   - scalability
5. Inconsistencies are documented with remediation.
6. Blockers are documented with owners and next actions.

## Output Format

1. `Gate Verdict`: `READY` or `BLOCKED`
2. `Reasons`: concise list of pass/fail evidence
3. `Required Remediation`: only when blocked
4. `Next Action`: start next phase or continue current phase remediation
