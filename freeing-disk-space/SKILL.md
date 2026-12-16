---
name: freeing-disk-space
description: Use when a user asks to free disk space, deep clean caches or logs, reclaim storage, or when a disk is full or low on space (Linux, macOS, Windows, WSL, containers, remote shells), and cleanup must not delete personal data.
---

# Freeing Disk Space

## Overview
Reclaim disk by deleting safe, regenerable data. Confirm before every destructive phase. Measure before and after. Never delete personal files.

Core principle: **detect → measure → preview → approve → delete only previewed scope → verify → re-measure**.

This skill performs approved cleanup. It is not read-only. If a phase is approved, run the deletion.

## When to Use
- User asks to free space, deep clean, reclaim GB, or clear caches or logs.
- Disk is full, low on free space, or out of inodes.
- "What is using my space?" → read-only mode: run baseline only, delete nothing.
- Not when one specific file named by the user is to be removed (confirm and remove directly).

## User Input & Question Rules
- **Always use the native interactive question/option-picker tool** available in your environment (`AskUserQuestion`, `question`, `ask_user_question`, `request_user_input`, `AskQuestion`, or your harness's equivalent multiple-choice UI tool).
- **Never use generic Yes/No prompts** or add a manual "Custom / Other" option—rely on the tool's built-in free-text input.
- **Offer 2–4 concrete, actionable choices** that represent distinct approaches, configurations, or next steps, each with a short label and trade-off description.
- **Fallback:** Only if no interactive question tool exists in the current harness or mode, output the options as a numbered Markdown list and wait for the user's reply.

## Hard Rules
1. **Verify before deleting.** Check OS, target volume, tool present, and what the target actually is. Stale or unsupported commands → do not delete that phase.
2. **Inspect only the requested environment.** Host, WSL, container, and remote machine are different. If unclear, ask first.
3. **Never delete personal files, source, tracked outputs, or deliverables.** Personal files, downloads, photos, mail, backups, VM disks, and snapshots are high risk; confirm per item.
4. **Keep safety nets.** Never delete the running kernel or the active/default snapshot. Keep current app versions and one fallback kernel unless separately approved.
5. **No silent elevation.** Never run a delete with `sudo`/elevation without explicit approval. If no root, print exact commands for the user. Never request or store passwords in chat.
6. **Literal paths only.** Use fully resolved absolute literal paths; never unexpanded variables or globs. Refuse filesystem roots, drive roots, the home directory itself, or any ancestor of home.
7. **Delete only previewed scope.** No new paths or wider flags mid-phase.
8. **Stop at the first error.** Report what was deleted and what remains. Do not retry, skip ahead, or widen scope. Retry needs a fresh preview and approval.
9. **Changed target set invalidates approval.** If the list/size/version changes between preview and deletion, show a fresh preview and ask again.
10. **Silence, timeout, cancelled dialog, ambiguity, or earlier approvals never authorize deletion.** Skipped means skip and continue.
11. **Separate decisions, separate approvals.** Stopping/restarting a service, changing configuration, and deleting app data each need their own approval. Ask the user to close an app; never kill it.
12. **Estimate is not a preview.** `du`, `df`, and directory totals rank candidates only. The approval scope must come from exact enumeration or the tool's documented clean scope.
13. **Measure every phase.** Record free space before and after with the same command.

## Platform Detect and Measure
| Task | Linux | macOS | Windows (PowerShell) |
|---|---|---|---|
| Detect OS | `uname -sr`; `cat /etc/os-release` | `sw_vers`; `uname -m` | `(Get-CimInstance Win32_OperatingSystem).Caption` |
| Shell | `ps -p $$ -o comm=` | `ps -p $$ -o comm=` | `$PSVersionTable.PSVersion`; ask if not PowerShell |
| Privileges | `id -u`; `sudo -n true` (never prompts) | `id -u`; `sudo -n true` | admin check; never prompt for password |
| Free space | `df -P -k "<path>"`; Btrfs: `btrfs filesystem usage "<mount>"` | `df -k "<path>"` | `Get-Volume -FilePath "<path>"` (`Size`, `SizeRemaining`) |
| Inodes | `df -i "<path>"` | N/A on APFS | N/A on NTFS |
| Tool present | `command -v <tool>`; `<tool> --version` | `command -v <tool>`; `<tool> --version` | `Get-Command <tool>`; `<tool> --version` |
| User caches | `${XDG_CACHE_HOME:-$HOME/.cache}` | `~/Library/Caches` | `$env:LOCALAPPDATA`; `$env:TEMP` |
| Logs | `journalctl --disk-usage`; `/var/log`; `coredumpctl` | `log show`; `~/Library/Logs`; `/Library/Logs` | Event Logs (`Get-WinEvent`); `$env:TEMP`; Disk Cleanup / Storage Sense |
| Package/tool caches | package manager + pip/npm/uv/go/cargo etc. | Homebrew + same tool caches | winget/choco/scoop + same tool caches; Disk Cleanup / Storage Sense |
| Containers | `podman system df`; `docker system df` | Docker Desktop / Colima / OrbStack; same commands | Docker Desktop / Windows containers; same commands |
| Snapshots | Btrfs, Snapper, Timeshift, LVM | `tmutil listlocalsnapshots /` | System Restore / VSS (`vssadmin list shadows`, elevated) |
| Trash | `~/.local/share/Trash` | `~/.Trash` | Recycle Bin via Shell.Application |
| Services | `systemctl` | `launchctl` | `Get-Service` |

- WSL: `$WSL_DISTRO_NAME` set. Container: `systemd-detect-virt --container` or container marker files. Remote: `$SSH_CONNECTION`.
- Inside WSL, a container, or a remote host, measure that environment, not the host.
- Never run Linux-only commands on macOS or Windows; use the equivalent above and verify it works first. If no verified equivalent exists, that phase is report-only.
- If the OS or target volume is unclear, ask before touching anything.

## Exact Preview and Deletion Safety
- Label size numbers "estimate" unless summed from exact listed files or tool output.
- Preview the exact paths (or exact documented command), count, size, and volume. After approval, re-enumerate and compare; any difference → fresh preview.
- Prefer each tool's native clean command (package manager, cache tool, container runtime). Do not invent flags; verify its documented scope.
- Close the app that owns a cache before deleting it; ask the user, never kill.
- Manual file deletion: one file at a time. Do not follow symlinks. Stay on one device/mount. Skip files owned by another user or with multiple hard links. Verify identity, then unlink. Stop at first error.
- For high-risk directories, if safe per-file deletion is not available, report only that phase.

## Confirmation Protocol (REQUIRED)
Before each destructive phase, show a terse preview, then ask via the native question tool. No silent deletion, even if the user previously approved other phases.

```
Do: <action and exact command(s)>
Delete: <category, count, size, volume>
Keep: <what stays>
Risk: low | medium | high
Undo: yes | no
Regenerable: yes | partly | no
```

Then ask with 2–4 concrete choices: one approving this exact preview, one skipping this phase, and one stopping the cleanup. Add a narrower alternative only if meaningful. Put Delete, Keep, and size in the question text. One phase per call. Never batch phases.
- Approve: recheck the target set, run the deletion exactly as previewed, re-measure, report, then continue to the next phase's preview and question.
- Skip: record skipped, continue to the next phase's preview and question.
- Stop: stop the cleanup now. Report final state. Do not continue to later phases.
- Free-text/scope change: not approval. Make a fresh preview and ask again.
- Ambiguous: clarify, then ask again.
- Timeout/silence: treat as skip.
- After an approved or skipped phase finishes: continue to the next phase. Show its preview and ask. Do not end the run unless Stop is chosen, the target is reached, the user says stop, or no phases remain.

Low risk = regenerable caches, temp files, dangling images. Medium = old logs, uninstalled-app leftovers, old versions, build outputs. High = Trash/Recycle Bin, app data, snapshots, old kernels, named images or volumes, tracked outputs.

Never batch a high-risk phase with a low-risk phase.

## Ordered Phases
1. **Baseline.** Identify OS/environment and target volume. Use Platform Detect and Measure plus the platform's largest-items check. Record free space. Ask for a free-space target if the user did not give one.
2. **Caches.** Package-manager, browser, and tool caches (pip, npm, pnpm, yarn, cargo, go, uv, ccache, thumbnails). Prefer each tool's native clean command; show count/size, get approval, then run it.
3. **Temp, logs, cores.** Platform-appropriate temp files, log rotation/vacuum, and coredumps: Linux journal/cores; macOS unified log and log files; Windows Event Logs, temp, Disk Cleanup/Storage Sense. Admin/elevated steps need approval or exact commands for the user.
4. **Uninstalled-app leftovers.** Stale config/data only after confirming the app is absent. Keep data for installed apps.
5. **Old versions.** Keep current; verify current works before removing old kernels or binaries. Keep one fallback kernel.
6. **Containers.** Prune stopped containers, dangling images, unused networks first. `-a --volumes` only as a separate explicit approval.
7. **Build artifacts.** Generated outputs, bytecode, caches. Keep virtualenvs unless asked. Never delete tracked outputs or deliverables.
8. **Linux Flatpak/Snap; N/A on macOS/Windows.** List apps and runtimes; remove unused runtimes. Remove apps only on request; app data is separate. On macOS/Windows use OS package caches/app data instead.
9. **Trash/Recycle Bin.** High risk, irreversible. Confirm separately.
10. **Personal files and snapshots.** Highest risk. Includes Time Machine local snapshots on macOS and System Restore/VSS on Windows. Confirm each item; never auto-delete.
11. **Verify.** Re-run baseline with the same command. Report freed, skipped, root-required, and services affected. Runtime tuning (search index, DNS, icons, autostart) is optional; only if asked, and claim no disk gain without measuring.

## Read-Only Inventory Reference
Use only commands that exist and work on the target. Sizes are estimates unless reported by the tool.
- Linux: `du -xk -d 1 "<dir>" 2>/dev/null | sort -n | tail -20`; `df -P -k "<path>"`; `df -i "<path>"`; `lsof +L1`; `journalctl --disk-usage`; `coredumpctl list`; `podman system df`; `docker system df`; `flatpak list --app --columns=application,runtime,size`; `snap list --all`; `gio list -l trash:///`; `uname -r`; `btrfs subvolume list /`; `snapper list`.
- macOS: `df -k "<path>"`; `du -xk -d 1 "<dir>"`; `lsof +L1`; `log show` (read-only); `brew cleanup -n`; `~/Library/Logs`; container tools if installed; `tmutil listlocalsnapshots /`; `ls -lA ~/.Trash`. No inodes, Flatpak, or Snap.
- Windows PowerShell: `Get-Volume -FilePath "<path>"`; `Get-ChildItem -LiteralPath "<dir>" -Directory -Force | ForEach-Object { ... Measure-Object -Property Length -Sum }` (estimate); `Get-WinEvent`; Recycle Bin via `Shell.Application`; Disk Cleanup / Storage Sense; package-manager cache commands; `vssadmin list shadows` (elevated, read-only); `Get-Service`. No inodes, Flatpak, or Snap.
- Tool caches (all OS; verify tool exists first): `pip cache info`, `npm config get cache`, `uv cache dir`, `go env GOCACHE`, Cargo cache path, `brew cleanup -n` (macOS).

## Quick Reference
| Data | Risk |
|---|---|
| caches, temp, dangling images | low |
| old logs, uninstalled-app leftovers, old versions, build outputs | medium |
| Trash, app data, snapshots, old kernels, named images or volumes, tracked outputs | high |

## Report
After each approved phase and at the end: free space before/after (same measure command), freed amount, target reached or not, skipped/declined phases with reason, root-required steps, errors, excluded entries by reason if enumerated, and anything left alone.

## Common Mistakes
- Emptying Trash or deleting app data without asking.
- Running `prune -a --volumes` without separate approval.
- Deleting the running kernel or active snapshot.
- Deleting tracked outputs, deliverables, or virtualenvs without asking.
- Approving from top-level estimates instead of exact deletion scope.
- Following symlinks or crossing mounts during manual deletion.
- Killing an app instead of asking the user to close it.
- Skipping recheck/re-measure, so "freed" is claimed, not proven.
- Treating an earlier approval as blanket approval.
- Treating Skip as Stop. Skip moves to the next phase; Stop ends cleanup.
- Using a Linux-only command on macOS or Windows; use the verified platform equivalent.

## Red Flags — Stop
- "They already approved other deletions."
- "It's just a cache, no need to ask."
- "I'll confirm after I delete."
- "Batch them all in one command to save time."
- "The prompt timed out, assume yes."
- "The directory size is preview enough."
- "It's a symlink, but it points to a cache."
- "One file failed, skip it and keep going."

All mean: stop, show the preview, ask with the native question tool.

## Real-World Impact
Ordered, confirmed cleanup reclaimed about 21 GB on a full Fedora disk without touching personal files.
