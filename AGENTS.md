# AGENTS.md

Notes for coding agents (Codex, Claude Code, ...) working **on this repository**.
To *use* the skill, read `skills/pixel-dot-art/SKILL.md` instead.

## Layout
- `skills/pixel-dot-art/` — the skill itself (SKILL.md, scripts/, references/, palettes/, styles/, examples/).
  `.agents/skills/` (Codex) and `.claude/skills/` (Claude Code) are symlinks to it, so the skill
  is available automatically when an agent runs inside this repo.
- `docs/` — GitHub Pages site, Korean (`docs/index.html`) and English (`docs/en/index.html`) sharing
  `docs/assets/site.css` and `site.js`. `tools/build_site.py` regenerates `docs/assets/` and the generated
  blocks of both pages from the examples.
- `unity/DotRuns/` — Unity package (C#, separate from the skill): anchor-relative run-length sprites decoded by a
  Burst job, plus an on-device benchmark in `Samples~/Benchmark`. Docs: `README.md` / `README.en.md` in that folder.
- `install.sh` — installs the skill into `~/.claude/skills` and/or `~/.agents/skills`.

## Rules
- Python 3.8+ standard library only. No third-party imports in `scripts/` (Pillow is optional, import-guarded).
- Colors follow `references/coloring.md`: no color limit, one middle color per material, five tones built from it
  (`palettes/open.json`, `styles/default.json`). DawnBringer 16 with dithering is the opt-in `classic` style.
  Do not change these defaults without the maintainer's OK.
- After changing rendering code, re-render every example and keep the lint numbers at zero:
  ```bash
  for f in skills/pixel-dot-art/examples/*.json; do
    python3 skills/pixel-dot-art/scripts/dot.py render "$f" --out out/ | grep -E '"(orphan_dots|stuck_dots|l_corners)"'
  done
  ```
  Then look at the `*_preview.png` files -- lint at zero does not mean the art still looks right.
- Rebuild the site assets with `python3 tools/build_site.py` when examples or rendering change.
- Docs are bilingual. Keep each pair in sync when you change one: `README.md` / `README.en.md`,
  `docs/index.html` / `docs/en/index.html`, `references/*.md` / `references/*.en.md`.
