# Prune Workflow Prompt

Source: commands/prune.md

## Purpose

Delete pending instincts older than 30 days that were never promoted

## Suggested Copilot Prompt

Use the workflow from commands/prune.md to complete this task:

<describe task here>

## Adapted Guidance

# Prune Pending Instincts

Remove expired pending instincts that were auto-generated but never reviewed or promoted.

## Implementation

Run the instinct CLI using the plugin root path:

```bash
python3 "<legacy-claude-plugin-root>/skills/continuous-learning-v2/scripts/instinct-cli.py" prune
```

Or if `CLAUDE_PLUGIN_ROOT` is not set (manual installation):

```bash
python3 ~/.claude/skills/continuous-learning-v2/scripts/instinct-cli.py prune
```

## Usage

```
/prune                    # Delete instincts older than 30 days
/prune --max-age 60      # Custom age threshold (days)
/prune --dry-run         # Preview without deleting
```
