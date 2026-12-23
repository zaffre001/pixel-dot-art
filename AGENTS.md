# AGENTS.md

Notes for coding agents (Codex, Claude Code, ...) working **on this repository**.
To *use* a skill, read its `SKILL.md` under `skills/` instead.

## Layout
- `skills/pixel-dot-art/` — the drawing skill (SKILL.md, scripts/, references/, palettes/, styles/, examples/).
- `skills/dot-costume/` — costumes modelled in three.js and worn by a body's own dots. `three/` is the engine
  (`rig.js` pose, `kit.js` pattern pieces, `look.js` cel shading, `doll.js` figure, `stage.js` layers, `viewer.js` plan page),
  `scripts/costumelib/` drives it from Python and dresses the body. Uses the renderer of `pixel-dot-art`.
  `references/handoff.md` is the one document to give an agent that draws a whole costume and knows nothing of this repository.
- `skills/dot-animation/` — animation sheets on top of `dot-costume` (`scripts/animlib/`).
- `.agents/skills/` (Codex) and `.claude/skills/` (Claude Code) hold symlinks to the skills, so they
  are available automatically when an agent runs inside this repo.
- `docs/` — GitHub Pages site, Korean (`docs/index.html`) and English (`docs/en/index.html`) sharing
  `docs/assets/site.css` and `site.js`. `tools/build_site.py` regenerates `docs/assets/` and the generated
  blocks of both pages from the examples.
- `unity/DotRuns/` — Unity package (C#, separate from the skill): anchor-relative run-length sprites decoded by a
  Burst job, plus an on-device benchmark in `Samples~/Benchmark`. Docs: `README.md` / `README.en.md` in that folder.
- `install.sh` — installs the skills into `~/.claude/skills` and/or `~/.agents/skills`.

## Rules
- Python 3.8+ standard library only. No third-party imports in `scripts/` (Pillow is optional, import-guarded).
  `dot-costume` and `dot-animation` also run Node with Playwright and three.js; load modules directly, add no bundler.
- Never commit pictures of a game's bodies, contest entries or anything drawn on them. They live in `~/.dot-costume/bodies`;
  example pictures use the `mannequin` body.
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
- After changing `three/`, `costumelib/` or `animlib/`, draw the costumes and both motions on the mannequin
  (`stray_dots` 0, `foot_slips` empty) and look at the pictures:
  ```bash
  python3 skills/dot-costume/scripts/costume.py draw skills/dot-costume/examples/spring_walk --out out/
  python3 skills/dot-animation/scripts/anim.py draw skills/dot-animation/examples/walk.json --costume skills/dot-costume/examples/midnight_tea_party --out out/
  ```
- Rebuild the site assets with `python3 tools/build_site.py` when examples or rendering change.
- Docs are bilingual. Keep each pair in sync when you change one: `README.md` / `README.en.md`,
  `docs/index.html` / `docs/en/index.html`, `references/*.md` / `references/*.en.md` of every skill.
- Know-how guides (`silhouette`, `coloring`, `model`, `figure`, `motion`): a linked list of core sentences first, then one section per rule
  with its core sentence and a DO / DON'T table. Measurements, sources and limits go into `silhouette-data`, `coloring-data`
  and `motion-data`.
