# Loop Status Workflow Prompt

Source: commands/loop-status.md

## Purpose

Copilot prompt mapping for loop-status

## Suggested Copilot Prompt

Use the workflow from commands/loop-status.md to complete this task:

<describe task here>

## Adapted Guidance

# Loop Status Command

Inspect active loop state, progress, and failure signals.

## Usage

`/loop-status [--watch]`

## What to Report

- active loop pattern
- current phase and last successful checkpoint
- failing checks (if any)
- estimated time/cost drift
- recommended intervention (continue/pause/stop)

## Watch Mode

When `--watch` is present, refresh status periodically and surface state changes.

## Arguments

$ARGUMENTS:
- `--watch` optional
