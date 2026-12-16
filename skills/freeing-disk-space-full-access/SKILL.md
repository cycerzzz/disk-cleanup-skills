---
name: freeing-disk-space-full-access
description: Use when the user asks for unattended disk cleanup, wants every cleanup phase scanned without per-phase questions, or wants a detailed Markdown cleanup report to approve all items or exclude some before deletion, on Linux, macOS, Windows (including WSL, containers, remote shells).
---

# Freeing Disk Space — Full Access

## Overview
Variant of `freeing-disk-space` for unattended phase scanning. Walk every cleanup phase without per-phase questions. Collect exact proposed deletions into a detailed Markdown report. Delete nothing until one final user gate. User can approve all listed items or exclude some ("except these; delete the rest").

Core: detect → measure → scan all phases (read-only) → write report → one gate → delete approved scope → verify → update report.

## When to Use
- User invokes this skill by name, or asks for no per-phase prompts, all phases, or report-first cleanup.
- Not for one named file; not for "what is using space?" read-only (use the parent skill).
- Overrides parent per-phase confirmations. Safety rules still apply.

## User Input & Question Rules
- **Always use the native interactive question/option-picker tool** available in your environment (`AskUserQuestion`, `question`, `ask_user_question`, `request_user_input`, `AskQuestion`, or your harness's equivalent multiple-choice UI tool).
- **Never use generic Yes/No prompts** or add a manual "Custom / Other" option—rely on the tool's built-in free-text input.
- **Offer 2–4 concrete, actionable choices** that represent distinct approaches, configurations, or next steps, each with a short label and trade-off description.
- **Fallback:** Only if no interactive question tool exists in the current harness or mode, output the options as a numbered Markdown list and wait for the user's reply.

## Hard Rules
1. **Inherit parent safety.** Verify OS/environment/volume/tools. Never delete personal files, source, tracked outputs, or deliverables. Keep the running kernel, active snapshot, and one fallback kernel. Use literal resolved absolute paths only; no globs or unexpanded variables. Refuse roots, drive roots, home, and home ancestors. No silent elevation. Never request or store passwords. Stop at the first execution error. A changed target set invalidates that item.
2. **No deletion during scan.** All phases are read-only candidate collection.
3. **No per-phase questions.** No approvals mid-scan. Only one end gate.
4. **One gate only.** Delete nothing without the end gate. Timeout, cancel, silence, or ambiguity means report only, no deletion.
5. **Delete only report-listed scope.** No new paths, globs, or wider flags. Recheck before execution; a changed item is skipped and noted.
6. **Personal files and snapshots stay report-only.** Never include them in the Delete List. List them separately; deleting any requires explicit per-item confirmation later.
7. **Elevated steps stay report-only.** List exact admin commands; never execute them with sudo or a password.
8. **No service changes.** Do not stop/restart services or change config as part of this flow.
9. **Blocked phase:** if it cannot be inspected safely, mark it blocked with reason and continue other phases.

## Platform (all OS)
Use the same detection/measurement and per-OS equivalents as `freeing-disk-space`:
| Task | Linux | macOS | Windows (PowerShell) |
|---|---|---|---|
| Measure | `df -P -k "<path>"`; `df -i`; Btrfs tool | `df -k "<path>"` | `Get-Volume -FilePath "<path>"` |
| Cache/data | `~/.cache`, `~/.local/share`, `~/.config` | `~/Library/Caches`, `~/Library/Application Support`, `~/Library/Preferences` | `$env:LOCALAPPDATA`, `$env:APPDATA`, `$env:TEMP` |
| Logs/cores | `journalctl --disk-usage`; `coredumpctl list` | `log show`; `~/Library/Logs` | Event Logs; `$env:TEMP`; Disk Cleanup / Storage Sense |
| Packages | apt/dnf/pacman/zypper; Flatpak/Snap | Homebrew | winget/choco/scoop; Disk Cleanup / Storage Sense |
| Snapshots | Btrfs, Snapper, Timeshift, LVM | `tmutil listlocalsnapshots /` | System Restore / VSS |
| Trash | `~/.local/share/Trash` | `~/.Trash` | Recycle Bin |
| Services | `systemctl` | `launchctl` | `Get-Service` |

- WSL, containers, and remote shells are separate targets. Measure the target environment, not the host. Ask if unclear.
- Never run Linux-only commands on macOS or Windows; verify the equivalent first. No verified equivalent → report-only/blocked.
- Windows: use `-LiteralPath` for paths with spaces; never prompt for a password.

## Scan Phases (read-only)
Walk in order. For each candidate record: phase, ID, action/command, exact scope, count, size (label estimates), risk, undo, regenerable, what stays.
1. **Baseline:** environment, target volume, free space, inodes where applicable, largest items, deleted-but-open files.
2. **Caches:** package-manager, browser, tool caches, thumbnails. Use documented tool clean scope.
3. **Temp, logs, cores:** platform-appropriate temp, logs, coredumps: Linux journal/cores; macOS log files; Windows Event Logs/temp/Disk Cleanup/Storage Sense.
4. **Uninstalled-app leftovers:** stale data only after confirming app absent.
5. **Old versions/kernels:** keep current, running kernel, active snapshot, one fallback.
6. **Containers:** stopped containers, dangling/unused images, unused networks; `-a --volumes` is high risk.
7. **Build artifacts:** generated outputs/bytecode; keep virtualenvs, tracked outputs, deliverables.
8. **Linux Flatpak/Snap; N/A elsewhere:** unused runtimes; apps only if user named them; app data separate. On macOS/Windows use OS package caches/app data.
9. **Trash/Recycle Bin:** high risk, irreversible.
10. **Personal files/snapshots:** includes macOS Time Machine and Windows System Restore/VSS. List only in Report-only. Never Delete List.
11. **Optional tuning:** search index, DNS, icons, autostart — report-only or omit unless asked.

## Report File
- Save to the user's path, else `<absolute cwd>/disk-cleanup-report-<YYYYMMDD-HHMMSS>.md`. Show the path.
- Header: timestamp, environment, target volume, baseline free space, target if given, and **"No files deleted yet."**
- Delete List table with permanent IDs D1, D2, ...: Phase, ID, Action/command, Exact scope, Count, Size, Risk, Undo/Regenerable, Keep.
- Report-only list with IDs R1, R2, ...: reason (personal files, snapshots, admin-required, blocked) and exact command if any.
- Proposed deletion order and summary totals by risk.
- Instructions: reply "go ahead" to delete all Delete List items; "except D3, D5, delete the rest"; "only D1, D2"; or "stop".
- After execution, update the report with deleted IDs, actual freed space, skipped, errors, remaining.

## End Gate
Use the native question tool. Offer 2–4 choices, e.g. "Delete all Delete List items (N, size)", "Delete all except items I name", "Delete only low-risk items", "Report only / stop". Put count/size/risk in the question text. One call only.
- "go ahead" / "delete all": approve every Delete List item.
- "except X, delete the rest": exclude those IDs/paths/items; delete all other Delete List items; excluded stay untouched.
- "only X": delete only named items.
- "report only" / "stop" / cancel / timeout / silence: delete nothing; show report path.
- Ambiguous or unclear scope: clarify and ask again.

No per-item questions after the gate. If the user replies later with "go ahead" or exceptions, apply that to the saved report.

## Execute
1. Remove excluded items from the approved set.
2. Recheck each selected item; changed or stale item → skip it and note it.
3. Run only the report's exact command/scope. No new paths or wider flags. Stop at the first error.
4. Never execute elevated report-only items.
5. Measure free space before and after with the same command.
6. Update the report and tell the user: report path, freed amount, deleted IDs, skipped/excluded items, errors.

## Red Flags — Stop
- "Full access means skip the report gate."
- "I can delete now and report later."
- "Except means delete it anyway."
- "Timeout means delete all."
- "It's only a cache, so no need to list it."
- "The Linux command probably works on macOS or Windows."

## Real-World Impact
Turns a multi-phase cleanup into one scan, one report, and one approval or exclusion reply.
