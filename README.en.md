# pixel-dot-art

[한국어](README.md) | **English**

**An agent skill that turns a one-line prompt into pixel art** — the same folder works in both Claude Code and OpenAI Codex.

![A forge at the foot of a hill: a knight with a broken sword, a smith hammering a new one, a slime that followed with the lost tip still in its head](assets/forge.png)

The agent writes a short Python drawing script; the engine **computes light, shadow and colour** and lays the dots.
Below is the same forge with the hour of the light and the colours of the sky changed. At night the fire burns higher, a lantern is lit and the stars are out.

![The same picture before sunset](assets/forge_golden.png)

![The same forge at night: the furnace and a lantern under the eave](assets/forge_night.png)

![Knight, smith, potion, mushroom, apple, slime, treasure chest](assets/things.png)

| Rule | What it means |
|---|---|
| Computed light | One sun or moon, plus lamps: lit faces, shade and cast shadows are computed from the form. No hand-painted shading, so everything belongs to one scene |
| One local colour | Each material gets a single mid-tone. Sunlight makes its lit face, skylight its shade |
| Texture | Things wear in their own units: blocks, boards, tiles. No round stains |
| Planes | Sky → far → middle → where things happen → right in front. Farther means paler and simpler |
| Few colours | Only the colours the light really made are kept (5–30 for a single subject, 24–96 for a scene) |
| Fixed grid | Dot sizes never mix inside one picture |
| Cleanup | Lone dots without a meaning (dust) are removed and checked to be zero. Dots with a name, such as rivets, glints and eyes, are laid by hand and stay |

The principles are distilled from [Pixelcore](https://github.com/xikhar/pixelcore) (MIT); colour follows James Gurney's *Color and Light* and Pixelcore.
A fixed 16-color palette, dithering and a PICO-8 game look can be chosen too.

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
A cabin in the woods at dusk as a 320×180 background.
A 16×16 cat character with a PICO-8 feel.
Turn this image into 64-dot pixel art (attach photo.png)
```

In Codex you can also call it directly: `$pixel-dot-art draw a slime monster`.

Outputs:

| File | Contents |
|---|---|
| `name.png` | 1x original — the file for your game engine |
| `name@8x.png` | Integer upscale to the base resolution (no blur) |
| `name_preview.png` | Dot grid + colours used + 1x/2x thumbnails, for review |
| `name_report.json` | Colours used, number of lone dots without a meaning (`orphan_dots`, must be 0), share of all lone dots (`lone_share`) |

## Using the scripts directly

The scripts work without an agent too.

```bash
cd skills/pixel-dot-art
python3 scripts/dot.py paint examples/forge.py --out out/                 # the reference picture (320×180)
python3 scripts/dot.py paint examples/forge.py draw golden --out out/     # the same picture before sunset
python3 scripts/dot.py paint examples/forge.py draw night --out out/      # the same forge by firelight
python3 scripts/dot.py paint examples/things.py --out out/                 # knight, smith, slime, apple, potion, mushroom, chest
python3 scripts/dot.py render examples/classic/slime.json --out out/       # 16-color mode: scene JSON -> pixel art
python3 scripts/dot.py pixelize photo.png --size 64 --outline --out out/   # image -> pixel art
python3 scripts/dot.py dump out/apple.png                                  # text map with coordinates
```

A drawing script:

```python
from dotlib.lit import BASE, DAYS, DEEP, Frame, Mat, blob, ellipse, limb, rect

CLAY, TEA, BLUE = Mat('#b8654c'), Mat('#8c5a34', .3), Mat('#40709f')        # one local colour for each material

def draw():
    f = Frame(32, 32, DAYS['day'])                                         # width, height, light
    f.put(limb([(21, 12, 3), (28, 14, 3), (27, 21, 3), (21, 23, 3)]), CLAY, near=2, thick=3)      # handle
    f.put(blob([(6, 9, 0), (22, 9, 0), (21, 25), (18, 28, 0), (10, 28, 0), (7, 25)]).tube(), CLAY, near=4, bulge=4, part='mug')
    f.put(rect(6, 17, 16, 3), BLUE, near=8, part='mug', face=lambda x, y: ((x - 13.5) / 9, 0, .7))  # band: same surface as the body
    f.put(ellipse(14, 9, 8, 3), CLAY, near=9, part='mug', face=(0, -.8, .6))
    f.put(ellipse(14, 9.5, 6.4, 1.9), TEA, near=9, thick=0, fix=DEEP)
    return f
```

- Style guide and functions: [`references/lit-style.en.md`](skills/pixel-dot-art/references/lit-style.en.md)
- 16-color, retro and PICO-8 mode, image conversion: [`references/classic-style.en.md`](skills/pixel-dot-art/references/classic-style.en.md),
  scene JSON format [`scene-format.en.md`](skills/pixel-dot-art/references/scene-format.en.md), dithering research [`dithering.en.md`](skills/pixel-dot-art/references/dithering.en.md)

## Repository layout

```text
skills/pixel-dot-art/     the skill (SKILL.md, scripts/, references/, palettes/, styles/, examples/)
  agents/openai.yaml      Codex UI metadata (ignored by Claude Code)
.claude/skills/           -> symlink to skills/ (Claude Code finds it inside the repo)
.agents/skills/           -> symlink to skills/ (Codex finds it inside the repo)
assets/                   README pictures (rebuilt by tools/build_gallery.py)
install.sh                installs into ~/.claude/skills and ~/.agents/skills
```

## License

[MIT](LICENSE). The style's principles are distilled from Pixelcore (MIT, © 2026 Shikhar); the code is written new. The palettes are their authors' public palettes —
DawnBringer 16 (DawnBringer), PICO-8 (Lexaloffle), Sweetie 16 (GrafxKid), Endesga 16 (Endesga).
