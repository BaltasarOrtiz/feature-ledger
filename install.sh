#!/usr/bin/env bash
# Install the skills in this repository into agent skill directories.
# Default is a symlink, so `git pull` updates every install in place.
#
#   ./install.sh                 # ~/.claude/skills
#   ./install.sh --claude        # ~/.claude/skills
#   ./install.sh --codex         # ~/.codex/skills
#   ./install.sh --agents        # ~/.agents/skills (open convention)
#   ./install.sh --all           # all three
#   ./install.sh --target DIR    # any skills directory (repeatable)
#   ./install.sh --copy          # copy instead of link (default on Windows shells)
#   ./install.sh --list          # show what would be installed
#   ./install.sh --uninstall     # remove installs that came from this repo
#
# Requires bash. No other dependencies.

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$REPO/skills"
MARKER=".installed-by-feature-ledger"
targets=()
mode=install
copy=0

case "$(uname -s 2>/dev/null)" in
  MINGW*|MSYS*|CYGWIN*) copy=1 ;;  # plain `ln -s` silently copies there; use install.ps1 for junctions
esac

while [[ $# -gt 0 ]]; do
  case "$1" in
    --claude) targets+=("$HOME/.claude/skills") ;;
    --codex)  targets+=("$HOME/.codex/skills") ;;
    --agents) targets+=("$HOME/.agents/skills") ;;
    --all)    targets+=("$HOME/.claude/skills" "$HOME/.codex/skills" "$HOME/.agents/skills") ;;
    --target) shift; [[ $# -gt 0 ]] || { echo "--target needs a directory" >&2; exit 2; }; targets+=("$1") ;;
    --copy)   copy=1 ;;
    --list)   mode=list ;;
    --uninstall) mode=uninstall ;;
    -h|--help) awk 'NR>1 { if ($0 !~ /^#/) exit; sub(/^# ?/, ""); print }' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
  shift
done
[[ ${#targets[@]} -gt 0 ]] || targets=("$HOME/.claude/skills")

skills=()
for d in "$SRC"/*/; do
  [[ -f "${d}SKILL.md" ]] && skills+=("$(basename "$d")")
done
[[ ${#skills[@]} -gt 0 ]] || { echo "no skills found in $SRC" >&2; exit 1; }

if [[ $mode == list ]]; then
  for s in "${skills[@]}"; do echo "$s -> $SRC/$s"; done
  exit 0
fi

owned() { # true if $1 is a link into this repo, or a copy we made
  local p="$1"
  if [[ -L "$p" ]]; then
    local t; t="$(readlink "$p")"
    [[ "$t" == "$SRC"/* ]]
  else
    [[ -f "$p/$MARKER" ]]
  fi
}

for target in "${targets[@]}"; do
  for s in "${skills[@]}"; do
    dest="$target/$s"
    if [[ $mode == uninstall ]]; then
      if [[ -e "$dest" || -L "$dest" ]] && owned "$dest"; then rm -rf "$dest"; echo "removed $dest"
      else echo "skip   $dest (not installed from this repo)"; fi
      continue
    fi
    mkdir -p "$target"
    if [[ -e "$dest" || -L "$dest" ]]; then
      if owned "$dest"; then rm -rf "$dest"
      else echo "skip   $dest (exists and was not installed from this repo)" >&2; continue; fi
    fi
    if [[ $copy -eq 1 ]]; then
      cp -R "$SRC/$s" "$dest" && : > "$dest/$MARKER" && echo "copied $dest"
    else
      ln -s "$SRC/$s" "$dest" && echo "linked $dest -> $SRC/$s"
    fi
  done
done
