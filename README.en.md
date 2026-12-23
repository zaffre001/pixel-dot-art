# pixel-dot-art

[한국어](README.md) | **English**

**An agent skill that turns a one-line prompt into pixel art** — the same folder works in both Claude Code and OpenAI Codex.

![Examples: knight, slime, treasure chest, apple](docs/assets/readme_gallery.png)

> Site (usage and examples): **https://zaffre001.github.io/pixel-dot-art/en/**

The agent designs the picture as a scene of shapes (JSON); a Python script enforces the house style mechanically.

| Rule | What it means |
|---|---|
| Fixed style | Light from the top-left, 5-tone shading, outlines in the dark tone of each material, bounce light — every sprite looks like it belongs to the same game |
| Fixed grid | `grid = base resolution ÷ dot size` (e.g. 512px ÷ 8 = 64×64). Dot sizes never mix inside one picture |
| No color limit | Pick one middle color per material and the script builds the other four tones, following the [colouring know-how](skills/pixel-dot-art/references/coloring.en.md) |
| Shading per material | Mark folds in cloth, metal, overlapping feathers and scales, or far limbs on a shape, and the order of its tones changes |
| Clean tone edges | No dithering, no stippling. 16 colors, dithering and retro looks only when you ask (`--style classic`, `--style retro`) |
| Cleanup | Orphan (dead) pixels, pixels stuck between corners and L-shaped jaggies are removed, and a lint checks they are all zero |

No image model and no external API. **Python 3.8+ standard library only.**

## Install

### Claude Code

```bash
git clone https://github.com/zaffre001/pixel-dot-art.git
cd pixel-dot-art
./install.sh --claude      # symlink into ~/.claude/skills/pixel-dot-art
```

Add `--copy` to copy instead of linking. Opening Claude Code inside the repository picks the skill up from `.claude/skills/` without installing.

**Claude.ai / Claude desktop app**: download `pixel-dot-art.skill` from [Releases](https://github.com/zaffre001/pixel-dot-art/releases)
and upload it under Settings → Capabilities → Skills.

### OpenAI Codex

```bash
git clone https://github.com/zaffre001/pixel-dot-art.git
cd pixel-dot-art
./install.sh --codex       # symlink into ~/.agents/skills/pixel-dot-art
```

Or use the built-in installer skill inside Codex:

```text
$skill-installer install https://github.com/zaffre001/pixel-dot-art/tree/main/skills/pixel-dot-art
```

Opening Codex inside the repository picks the skill up from `.agents/skills/` without installing. Restart Codex after installing.

## Usage

Just ask. You don't have to name the skill — words like "pixel art", "sprite", "16 colors" or "dithering" trigger it.
The agent replies in the language you write in.

```text
Draw a pixel-art knight in blue armor with a red cape, standing with a sword.
A 32×32 red apple icon for an RPG inventory, with one leaf.
Hills on a clear day at 128×72, with clouds and the sun.
Turn this image into 64-dot pixel art (attach photo.png)
```

In Codex you can also call it directly: `$pixel-dot-art draw a slime monster`.

Outputs:

| File | Contents |
|---|---|
| `name.png` | 1x original — the file for your game engine |
| `name@8x.png` | Integer upscale to the base resolution (no blur) |
| `name_preview.png` | Dot grid + ramp of each material + 1x/2x thumbnails, for review |
| `name_report.json` | Lint results (`orphan_dots`, `stuck_dots`, `l_corners` must all be 0) |
| `name_palette.json` | Five tones per material |

## Using the scripts directly

The scripts work without an agent too.

```bash
cd skills/pixel-dot-art
python3 scripts/dot.py render examples/slime.json --out out/      # scene JSON -> pixel art
python3 scripts/dot.py pixelize photo.png --size 64 --outline --out out/   # image -> pixel art
python3 scripts/dot.py ramps                                       # color names and their five tones
python3 scripts/dot.py lint sprite.png                             # check for stray pixels
python3 scripts/dot.py dump out/slime.png                          # text map with coordinates
python3 scripts/dot.py dither-demo --out dither.png                # compare dithering modes
```

Scene JSON example (`examples/slime.json`):

```json
{
 "name": "slime",
 "size": [48, 48],
 "shapes": [
  {"type": "ellipse", "role": "shadow", "cx": 24, "cy": 41, "rx": 15, "ry": 3},
  {"type": "polygon", "material": "lime", "form": "dome", "light": -0.02,
   "points": [[8,40],[9,30],[13,22],[19,17],[24,15],[29,17],[35,22],[39,30],[40,40]]},
  {"type": "pixels", "x": 17, "y": 27, "rows": ["##....##", "#w....#w", "##....##"], "legend": {"#": "black", "w": "white"}},
  {"type": "line", "points": [[21,33],[23,34],[25,34],[27,33]], "color": "lime-2"}
 ]
}
```

The full format is in [`references/scene-format.en.md`](skills/pixel-dot-art/references/scene-format.en.md),
the colouring know-how (core sentences and DO / DON'T) in [`references/coloring.en.md`](skills/pixel-dot-art/references/coloring.en.md),
and the dithering research in [`references/dithering.en.md`](skills/pixel-dot-art/references/dithering.en.md).

### Colour variants

List `colorings` in the scene and the renderer makes colour variants of the same picture by swapping only the ramps (`examples/traveler.json`).

```bash
python3 scripts/dot.py render examples/traveler.json --out out/
```

![The same tones in red, white, black and navy ramps](skills/pixel-dot-art/references/coloring/recolor.png)

## Repository layout

```text
skills/pixel-dot-art/     the skill (SKILL.md, scripts/, references/, palettes/, styles/, examples/)
  agents/openai.yaml      Codex UI metadata (ignored by Claude Code)
.claude/skills/           -> symlink to skills/ (Claude Code finds it inside the repo)
.agents/skills/           -> symlink to skills/ (Codex finds it inside the repo)
docs/                     GitHub Pages site (tools/build_site.py regenerates the example images)
install.sh                installs into ~/.claude/skills and ~/.agents/skills
```

## License

[MIT](LICENSE). The fixed palettes, used on request, are their authors' public palettes —
DawnBringer 16 (DawnBringer), PICO-8 (Lexaloffle), Sweetie 16 (GrafxKid), Endesga 16 (Endesga).
