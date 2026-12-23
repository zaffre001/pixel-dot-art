#!/usr/bin/env bash
# Install the skills of this repository (pixel-dot-art, dot-costume, dot-animation) for Claude Code and/or OpenAI Codex.
#
#   ./install.sh            # all skills for both, as symlinks (git pull updates them)
#   ./install.sh --claude   # only Claude Code  (~/.claude/skills)
#   ./install.sh --codex    # only Codex        (~/.agents/skills)
#   ./install.sh --copy     # copy files instead of symlinking
#   ./install.sh --uninstall
#   ./install.sh pixel-dot-art            # name the skills to install only those
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ALL=(pixel-dot-art dot-costume dot-animation)
names=()
want_claude=0; want_codex=0; mode=link; action=install

for a in "$@"; do
  case "$a" in
    --claude) want_claude=1 ;;
    --codex) want_codex=1 ;;
    --copy) mode=copy ;;
    --uninstall) action=uninstall ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    pixel-dot-art|dot-costume|dot-animation) names+=("$a") ;;
    *) echo "unknown option or skill: $a" >&2; exit 2 ;;
  esac
done
if [ $want_claude -eq 0 ] && [ $want_codex -eq 0 ]; then want_claude=1; want_codex=1; fi
if [ ${#names[@]} -eq 0 ]; then names=("${ALL[@]}"); fi

targets=()
[ $want_claude -eq 1 ] && targets+=("$HOME/.claude/skills")
[ $want_codex -eq 1 ] && targets+=("$HOME/.agents/skills")

for dir in "${targets[@]}"; do
  for name in "${names[@]}"; do
    dest="$dir/$name"
    if [ "$action" = uninstall ]; then
      if [ -L "$dest" ] || [ -d "$dest" ]; then rm -rf "$dest"; echo "removed $dest"; fi
      continue
    fi
    mkdir -p "$dir"
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      echo "skip: $dest already exists (run with --uninstall first to replace it)"
      continue
    fi
    if [ "$mode" = copy ]; then cp -R "$HERE/skills/$name" "$dest"; else ln -s "$HERE/skills/$name" "$dest"; fi
    echo "installed ($mode): $dest"
  done
done

if [ "$action" = install ]; then
  command -v python3 >/dev/null || echo "warning: python3 not found -- the scripts need Python 3.8+"
  case " ${names[*]} " in
    *" dot-costume "*|*" dot-animation "*)
      command -v node >/dev/null || echo "warning: node not found -- dot-costume and dot-animation need Node.js 18+ and Chrome with Playwright" ;;
  esac
  echo "done. Restart Claude Code / Codex if a skill does not show up."
fi
