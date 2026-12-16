#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Install Disk Cleanup Skills for an Agent Skills runtime.

Usage:
  bash install.sh                    # ~/.agents/skills
  bash install.sh --runtime claude   # ~/.claude/skills
  bash install.sh --project          # ./.agents/skills
  bash install.sh --runtime claude --project
EOF
}

runtime="agents"
project=0
while [ $# -gt 0 ]; do
  case "$1" in
    --runtime)
      [ $# -ge 2 ] || { echo "Missing value for --runtime" >&2; exit 2; }
      runtime="$2"
      shift 2
      ;;
    --runtime=*)
      runtime="${1#*=}"
      shift
      ;;
    --project)
      project=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

case "$runtime" in
  agents|claude) ;;
  *) echo "Runtime must be 'agents' or 'claude'" >&2; exit 2 ;;
esac

root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ "$project" -eq 1 ]; then
  base="$PWD"
else
  base="$HOME"
fi
dest="$base/.$runtime/skills"
mkdir -p "$dest"

for skill in freeing-disk-space freeing-disk-space-full-access; do
  src="$root/skills/$skill"
  if [ ! -f "$src/SKILL.md" ]; then
    echo "Missing skill: $src" >&2
    exit 1
  fi
  rm -rf "$dest/$skill"
  cp -R "$src" "$dest/$skill"
done

echo "Installed 2 skills to $dest"
