<p align="center">
  <img src="assets/banner.svg?v=2" alt="Disk Cleanup Skills" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-2ea44f?style=flat-square"></a>
  <a href="https://github.com/cycerzzz/disk-cleanup-skills/actions/workflows/validate.yml"><img alt="Validate" src="https://img.shields.io/github/actions/workflow/status/cycerzzz/disk-cleanup-skills/validate.yml?style=flat-square"></a>
  <a href="https://github.com/cycerzzz/disk-cleanup-skills/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/cycerzzz/disk-cleanup-skills?style=flat-square&logo=github"></a>
  <img alt="Skills" src="https://img.shields.io/badge/skills-2-3d8bfd?style=flat-square">
  <img alt="Platforms" src="https://img.shields.io/badge/platforms-Linux%20%C2%B7%20macOS%20%C2%B7%20Windows-58e0b0?style=flat-square">
</p>

<p align="center">
  <strong>Reclaim disk space without nuking your data.</strong><br>
  Two approval-gated skills for coding agents. Preview first. Delete only what you approve.
</p>

## Contents

- [Why this exists](#why-this-exists)
- [Skills](#skills)
- [How it works](#how-it-works)
- [Safety model](#safety-model)
- [Install](#install)
- [Other agent plugins](#other-agent-plugins)
- [Usage](#usage)
- [Demo](#demo)
- [Repository layout](#repository-layout)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)

## Why this exists

Most cleanup agents delete first and ask later. These skills flip the order: **measure → preview → approve → delete only the previewed scope → verify → re-measure**.

Two modes:

- **Interactive** — one phase at a time, with Approve / Skip / Stop choices.
- **Full-access** — scan every phase unattended, write a detailed Markdown report, then one final gate. Reply `go ahead`, or `except D3, delete the rest`.

No personal files. No silent sudo. No surprise deletes.

## Skills

| Skill | Mode | Best for |
|---|---|---|
| [`freeing-disk-space`](skills/freeing-disk-space/SKILL.md) | Per-phase approval | Interactive cleanup with full control over every step. |
| [`freeing-disk-space-full-access`](skills/freeing-disk-space-full-access/SKILL.md) | Report-first, one gate | Unattended scan of all phases, then one Markdown report you can approve or narrow by ID. |

### What both skills do

- **Cross-platform** — Linux, macOS, Windows, WSL, containers, and remote shells.
- **Native questions** — uses the harness question tool with 2–4 concrete choices.
- **Safe previews** — `Do / Delete / Keep / Risk / Undo / Regenerable` before every destructive phase.
- **Exact scope** — literal paths, no globs, recheck before delete, stop at the first error.
- **Protected by default** — never deletes personal files, source, tracked outputs, or deliverables; keeps the running kernel, active snapshot, and one fallback kernel.
- **Measured** — free space before and after each phase, with honest reporting of skipped, blocked, and root-required items.

## How it works

```text
detect → measure → preview → approve → delete only previewed scope → verify → re-measure
```

Phases scanned in order:

```text
baseline → caches → temp/logs/cores → uninstalled-app leftovers → old versions
→ containers → build artifacts → Flatpak/Snap → Trash/Recycle Bin
→ personal files/snapshots (report-only) → verify
```

**Full-access flow** adds two phases around the same cleanup list:

```text
scan all phases → write disk-cleanup-report-<timestamp>.md → one gate → delete approved IDs → update report
```

Report entries get permanent IDs: `D1`, `D2`, … for the Delete List, `R1`, `R2`, … for Report-only items.

## Safety model

- **Every destructive phase asks first** in interactive mode. Earlier approvals never carry over.
- **Preview is a contract.** New paths, wider flags, or a changed target set require a fresh preview.
- **Personal files and snapshots stay report-only** in full-access mode. Deleting any requires explicit per-item confirmation.
- **No silent elevation.** Root-required steps are listed with exact commands for you to run.
- **Separate approvals** for service restarts, config changes, and app data.
- **Stop on first error** and report exactly what was deleted and what remains.
- **No generic Yes/No prompts** and no manual Custom/Other option — choices are concrete and actionable.

## Install

### Personal install (any Agent Skills runtime)

```bash
git clone https://github.com/cycerzzz/disk-cleanup-skills.git
mkdir -p ~/.agents/skills
cp -r disk-cleanup-skills/skills/freeing-disk-space ~/.agents/skills/
cp -r disk-cleanup-skills/skills/freeing-disk-space-full-access ~/.agents/skills/
```

Claude Code also reads `~/.claude/skills/` — copy the folders there instead if you prefer.

### Project install

```bash
mkdir -p .agents/skills
cp -r disk-cleanup-skills/skills/freeing-disk-space .agents/skills/
cp -r disk-cleanup-skills/skills/freeing-disk-space-full-access .agents/skills/
```

Commit `.agents/skills/` and everyone on the repo gets the same skills.

### Scripted install

```bash
bash install.sh
bash install.sh --runtime claude
bash install.sh --project
```

```powershell
.\install.ps1
.\install.ps1 -Runtime claude
.\install.ps1 -Project
```

### Claude Code plugin

```text
/plugin marketplace add cycerzzz/disk-cleanup-skills
/plugin install disk-cleanup-skills@disk-cleanup-skills
```

### Other agent plugins

The repo ships plugin metadata for multiple coding agents. If your agent supports repo plugin install, use the command below; otherwise copy `skills/` into that agent's skills directory. Manual copy works for every agent.

| Agent | Metadata | Install |
|---|---|---|
| Codex | `.codex-plugin/plugin.json` | Use the Codex plugin interface; or copy `skills/` |
| Cursor | `.cursor-plugin/plugin.json` | Use the Cursor plugin flow; or copy `skills/` |
| Antigravity | `.antigravity-plugin/plugin.json` | `agy plugin install https://github.com/cycerzzz/disk-cleanup-skills` |
| Gemini CLI | `gemini-extension.json` + `GEMINI.md` | `gemini extensions install https://github.com/cycerzzz/disk-cleanup-skills` |
| Devin CLI | `.devin-plugin/plugin.json` | `devin plugins install cycerzzz/disk-cleanup-skills` |
| Kimi Code | `.kimi-plugin/plugin.json` | `/plugins install https://github.com/cycerzzz/disk-cleanup-skills` |
| Cross-agent | `.agents/plugins/marketplace.json` | For plugin marketplace consumers |

## Usage

Skills are prompt-triggered. There are no CLI flags.

**Read-only usage check**

```text
What is using my disk space?
```

Reports free space, largest items, and report-only findings. Deletes nothing.

**Interactive cleanup**

```text
Use freeing-disk-space. Free 20 GB on the root volume.
```

Shows one phase at a time. Choose Approve, Skip, or Stop.

**Full-access scan + report**

```text
Use freeing-disk-space-full-access. Free 2 GB.
```

Scans every phase without per-phase questions, writes the Markdown report, then asks once:

- `go ahead` — delete all Delete List items
- `except D3, D5, delete the rest`
- `only D1, D2`
- `stop`

## Demo

Interactive mode previews one phase at a time:

```text
Do: clean package-manager + tool caches
Delete: 3 caches, 412 MiB, root volume
Keep: browser profiles, project files, installed apps
Risk: low
Undo: no
Regenerable: yes
```

Then it asks with concrete choices such as Approve this phase, Skip, or Stop.

Full-access mode scans every phase, writes a detailed report, then asks once. See the [sample report](examples/sample-report.md).

## Repository layout

```text
.
├── .agents/
│   └── plugins/
│       └── marketplace.json
├── .antigravity-plugin/
│   └── plugin.json
├── .claude-plugin/
│   ├── marketplace.json
│   └── plugin.json
├── .codex-plugin/
│   └── plugin.json
├── .cursor-plugin/
│   └── plugin.json
├── .devin-plugin/
│   └── plugin.json
├── .github/
│   └── workflows/
│       └── validate.yml
├── .kimi-plugin/
│   └── plugin.json
├── assets/
│   ├── banner.svg
│   ├── icon.svg
│   ├── social-preview.png
│   └── social-preview.svg
├── examples/
│   └── sample-report.md
├── scripts/
│   └── validate.py
├── skills/
│   ├── freeing-disk-space/
│   │   └── SKILL.md
│   └── freeing-disk-space-full-access/
│       └── SKILL.md
├── tests/
│   └── scenarios.md
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── GEMINI.md
├── gemini-extension.json
├── install.ps1
├── install.sh
├── LICENSE
├── README.md
└── SECURITY.md
```

## Contributing

Issues and PRs welcome. Run `python3 scripts/validate.py` before opening a PR. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

Skills run shell commands with your agent's permissions. Review each skill and pin to a commit you trust. See [SECURITY.md](SECURITY.md).

## License

MIT — see [LICENSE](LICENSE).
