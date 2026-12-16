# Contributing

Issues and pull requests are welcome.

## Before opening a pull request

1. Keep changes small and focused.
2. Run the validator:

   ```bash
   python3 scripts/validate.py
   ```

3. If you change a skill, run the relevant checks in `tests/scenarios.md`.
4. Update `README.md` and `CHANGELOG.md` when behavior or install steps change.
5. Do not include personal paths, credentials, or real user data.

## Skill rules

- Preview before any destructive step.
- Never delete personal files, source, tracked outputs, or deliverables.
- Keep running kernel, active snapshot, and one fallback kernel.
- Use literal paths only; no globs or unexpanded variables.
- Never add silent elevation or password prompts.
- Keep the skill concise and cross-platform.
