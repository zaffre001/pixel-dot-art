# AGENTS.md

Notes for coding agents (Codex, Claude Code, ...) working **on this repository**.
To *use* the skill, read `skills/pixel-dot-art/SKILL.md` instead.

## Layout
- `skills/pixel-dot-art/` — the skill itself (SKILL.md, scripts/, references/, palettes/, styles/, examples/).
  `.agents/skills/` (Codex) and `.claude/skills/` (Claude Code) are symlinks to it, so the skill
  is available automatically when an agent runs inside this repo.
- `skills/pixel-dot-art/scripts/model/` — the three.js half: `solid.js` (volumes, cloth, blocks), `body.js`, `scene.js`, `page.js` (runs in headless Chrome and reads the model
  off dot by dot), `viewer.js`, and `vendor/` (three.js r170, unchanged). `scripts/dotlib/model.py` starts Chrome, saves the `.ref` and gives it to the drawing script.
- `assets/` — pictures shown in the READMEs, rebuilt from the examples by `tools/build_gallery.py`.
- The GitHub Pages site (`docs/`, `tools/build_site.py`) is taken down for now at the maintainer's wish. It shows the old 16-color style;
  to bring it back: `git checkout b7f540c -- docs tools/build_site.py`.
- `install.sh` — installs the skill into `~/.claude/skills` and/or `~/.agents/skills`.

## Rules
- Python 3.8+ standard library only. No third-party imports in `scripts/` (Pillow is optional, import-guarded). By the maintainer's decision reference models are built with the
  bundled three.js in the user's Chrome/Chromium/Edge (`dot.py model`); no Node.js, no npm. Everything else, `paint` with a saved `.ref` included, must work without a browser.
- Pictures in which pose and solidity matter are drawn from a reference model (`references/model.md`): the maintainer turned down the forge that was drawn from flat shapes
  because of its drawing (form, pose, construction), not its colouring. Colours stay out of the model files; faces and small details are laid by hand in the `.py`.
- **`references/coloring.md` is the first rule of the base style**, given by the maintainer. Where another document, a hint or the code disagrees with it, the guide wins.
  `scripts/dotlib/ramps.py` holds its numbers for the five tones; do not tune them by eye.
- The base style is the lit style (`scripts/dotlib/lit.py`, `references/lit-style.md`). Its reference picture is the forge by day
  (`examples/forge.py`, `assets/forge.png`), confirmed by the maintainer on 2026-12-23. The sunset and night versions are examples, not part of that decision.
  Changes to the engine must not change the reference picture unless that is the point of the change; to check, rebuild it and see that git finds no difference:
  ```bash
  python3 tools/build_gallery.py && git diff --exit-code --stat assets/forge.png
  ```
- `scripts/dotlib/cel.py` is a simpler way to shade (`paint ... cel`), made from a cel shader the maintainer gave: each material in its own colour with one shade and one light part, light on the side a figure looks to,
  colours by `references/coloring.md`: each material keeps its own hue and the guide's distances in lightness, darker pictures come from darker middle colours (`CEL`), not from more contrast. The maintainer sets those colours by hand with `python3 tools/color_editor.py` (writes `out/color_editor.html`; its formulas must stay the same as in `ramps.py`) and hands the settings back; `python3 tools/color_editor.py apply FILE` puts them into
  `ramps.RED` and `CEL` in `examples/things.py`, which only the simple way reads. It is an option until the maintainer makes it the default; the reference picture stays in the five-tone way.
  The maintainer's limits for it: two colours for skin, three for what covers more than the skin, two more for what covers less; outlines apart from that, in two to four colours by the direction they face.
  `paint` counts them (`too_many_colors` must stay `[]`).
- `scripts/dotlib/depth.py` sorts a picture into near, middle and far planes (`paint ... --planes`). Only the simple way paints by plane; on a five-tone picture it is a measurement and changes nothing.
- The base style has no fixed view, proportions or faces; do not write such rules into it.
- `references/design.md` (costume and composition) is taken from Pixelcore at the maintainer's request. Its numbers are for comparison, not limits, and the confirmed forge is not to be
  changed to suit them. Its four listings are not in `examples/`; run them from the document again when drawing or model code changes.
- One number of tones over a whole figure, the same five for face and clothes: the maintainer rejected a knight whose face alone was painted finer ("only the face is realistic").
- The hints for each material and the lone-dot shares in `references/lit-style.md` (sections 6 and 7) come from the maintainer. The shares are for
  comparison: never scatter dots to reach them. `orphan_dots` counts only dust and must stay 0.
- The 16-color mode (`render`, `pixelize`) is an option the user asks for. Its default palette is DawnBringer 16 (`db16`); do not change it
  without the maintainer's OK.
- After changing `scripts/model/` or an `examples/*.js`, build the models again and look at the clay and the black figures (commit the new `.ref` with the `.js`):
  ```bash
  for f in forge things; do python3 skills/pixel-dot-art/scripts/dot.py model skills/pixel-dot-art/examples/$f.js --out out/ & done; wait
  ```
- After changing drawing code, render every example and keep the numbers at zero:
  ```bash
  for f in forge things; do
    python3 skills/pixel-dot-art/scripts/dot.py paint skills/pixel-dot-art/examples/$f.py --out out/ | grep -o '"orphan_dots": [0-9]*'
  done
  python3 skills/pixel-dot-art/scripts/dot.py paint skills/pixel-dot-art/examples/forge.py draw night --out out/ | grep -o '"orphan_dots": [0-9]*'   # lamps
  python3 skills/pixel-dot-art/scripts/dot.py paint skills/pixel-dot-art/examples/things.py draw all cel --out out/ | grep -o '"orphan_dots": [0-9]*'
  python3 skills/pixel-dot-art/scripts/dot.py paint skills/pixel-dot-art/examples/forge.py draw day lift cel --out out/ | grep -o '"orphan_dots": [0-9]*'
  for f in skills/pixel-dot-art/examples/classic/*.json; do
    python3 skills/pixel-dot-art/scripts/dot.py render "$f" --out out/ | grep -E '"(orphan_dots|stuck_dots|l_corners)"'
  done
  ```
  Then look at the pictures -- zeros do not mean the art still looks right.
- Rebuild the README pictures with `python3 tools/build_gallery.py` when examples or drawing code change; with `--models` when a model changed (also rebuilds `assets/model.png`).
- Docs are bilingual. Keep each pair in sync when you change one: `README.md` / `README.en.md`, `references/*.md` / `references/*.en.md`.
