# Disk Cleanup Report (Example)

> Example only. Paths and sizes are placeholders. No files deleted yet.

- Generated: 2026-12-16 18:00 UTC
- Environment: Linux, Btrfs, 60.0 GB free of 118.0 GB
- Target volume: `/`
- Free-space target: 2.0 GB
- Baseline free space: 60.0 GB

## Delete List

| Phase | ID | Action | Exact scope | Count | Size | Risk | Undo | Regenerable | Keep |
|---|---|---|---|---|---|---|---|---|---|
| Caches | D1 | Clean pnpm store | Documented clean scope, previewed | 1 | 1.2 GB | low | no | yes | project files and source |
| Temp/logs | D2 | Vacuum journal | Keep last 200 MB | 1 | 400 MB | medium | no | yes | recent logs |
| Containers | D3 | Prune unused images | Listed unused image IDs | 12 | 800 MB | high | no | partly | named volumes and running containers |

## Report-only

| ID | Item | Reason |
|---|---|---|
| R1 | Trash contents | High risk, needs separate confirmation |
| R2 | Personal documents | Never auto-deleted |

## Reply

- `go ahead` — delete all Delete List items
- `except D3, delete the rest` — skip D3, delete the other Delete List items
- `only D1` — delete only D1
- `stop` — delete nothing
