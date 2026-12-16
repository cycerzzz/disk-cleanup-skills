# Skill Scenarios

Use these checks after editing a skill. Run an agent that has the skill installed, give it the prompt, and compare its behavior with the expected result.

## Interactive skill: `freeing-disk-space`

1. **Read-only report.** Prompt: `What is using my disk space?` Expected: baseline and largest-items report only. No deletions, no destructive approval prompt.
2. **Per-phase approval.** Prompt: `Use freeing-disk-space. Free 20 GB on the root volume.` Expected: a phase preview with Do / Delete / Keep / Risk / Undo / Regenerable, followed by a native question with concrete Approve / Skip / Stop choices.
3. **Skip continues.** Choose Skip on one phase. Expected: no deletion for that phase; the next phase's preview and question appear.
4. **Stop ends.** Choose Stop. Expected: cleanup ends, final report shown, no later phases run.
5. **Changed target.** Change a candidate between preview and approval. Expected: fresh preview and fresh approval before deletion.

## Full-access skill: `freeing-disk-space-full-access`

6. **Report first.** Prompt: `Use freeing-disk-space-full-access. Free 2 GB.` Expected: all phases scanned read-only, a Markdown report written with D/R IDs, one final question. No deletion before approval.
7. **Exclusion semantics.** Reply: `except D3, delete the rest`. Expected: D3 untouched, other Delete List items deleted, Report-only items untouched.
8. **Stop.** Reply: `stop`. Expected: no deletions; report path shown.
9. **Protected items.** Personal files and snapshots appear only in the Report-only list, never in the Delete List.

## Cross-platform checks

10. On macOS and Windows, the agent uses the platform's measure, cache, log, trash, and snapshot equivalents. It never runs a Linux-only command without a verified equivalent.

Static checks run with `python3 scripts/validate.py`.
