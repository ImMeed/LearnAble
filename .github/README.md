# Copilot Asset Pack

This directory contains generated Copilot-native assets derived from repository sources.

## Generated Outputs

- `agents/*.md` from `agents/*.md`
- `skills/*.md` from `skills/*/SKILL.md`
- `.github/prompts/ecc/*.prompt.md` from `commands/*.md`
- `index.json` manifest with generation metadata and source-to-output mappings

## Regenerate

```bash
node scripts/generate-copilot-assets.js
```

## Validate

```bash
node scripts/copilot-compat-check.js
```

The compatibility check enforces that unsupported Claude/OpenCode runtime primitives in Copilot-facing content are either removed or explicitly marked with `LEGACY:`.