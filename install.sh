#!/usr/bin/env bash
# Install the pixel-dot-art skill for Claude Code and/or OpenAI Codex.
#
#   ./install.sh            # both, as symlinks (git pull updates them)
#   ./install.sh --claude   # only Claude Code  (~/.claude/skills)
#   ./install.sh --codex    # only Codex        (~/.agents/skills)
#   ./install.sh --copy     # copy files instead of symlinking
#   ./install.sh --uninstall
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/skills/pixel-dot-art"
NAME="pixel-dot-art"
want_claude=0; want_codex=0; mode=link; action=install

for a in "$@"; do
  case "$a" in
    --claude) want_claude=1 ;;
    --codex) want_codex=1 ;;
    --copy) mode=copy ;;
    --uninstall) action=uninstall ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done
if [ $want_claude -eq 0 ] && [ $want_codex -eq 0 ]; then want_claude=1; want_codex=1; fi

targets=()
[ $want_claude -eq 1 ] && targets+=("$HOME/.claude/skills")
[ $want_codex -eq 1 ] && targets+=("$HOME/.agents/skills")

for dir in "${targets[@]}"; do
  dest="$dir/$NAME"
  if [ "$action" = uninstall ]; then
    if [ -L "$dest" ] || [ -d "$dest" ]; then rm -rf "$dest"; echo "removed $dest"; fi
    continue
  fi
  mkdir -p "$dir"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    echo "skip: $dest already exists (run with --uninstall first to replace it)"
    continue
  fi
  if [ "$mode" = copy ]; then cp -R "$SRC" "$dest"; else ln -s "$SRC" "$dest"; fi
  echo "installed ($mode): $dest"
done

if [ "$action" = install ]; then
  if ! command -v python3 >/dev/null; then
    echo "warning: python3 not found -- the skill's scripts need Python 3.8+"
  elif ! (cd "$SRC/scripts" && python3 -B -c 'import sys; from dotlib.model import find_chrome; sys.exit(not find_chrome())'); then
    echo "note: no Chrome, Chromium or Edge found -- reference models (dot.py model) need one; drawing from shapes and the 16-color mode work without"
  fi
  echo "done. Restart Claude Code / Codex if the skill does not show up."
fi
