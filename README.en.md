# pixel-dot-art

[한국어](README.md) | **English**

**An agent skill that turns a one-line prompt into pixel art** — the same folder works in both Claude Code and OpenAI Codex.

![Inside a forge: a red-bearded smith lifting a hammer over the anvil, a fire burns in a brick hearth, a water butt and a bench stand by](assets/forge.png)

Like a painter with a sitter, the agent first **builds a model in three.js** and checks pose and form on it.
Looking at that model, it writes a Python script that chooses the materials and lays the face and the small things; the engine **splits every material into five tones** and draws the dots.

![From left: the smith as a clay model, the black figure that tests the pose, and the dots drawn from them](assets/model.png)

Below is the same forge at other hours. The tones stay nearly the same and only the ramps of the colours are swapped. At night the hearth and the lantern light the room.

![The same picture before sunset](assets/forge_golden.png)

![The same forge at night: the hearth and a hanging lantern glow in the blue dark](assets/forge_night.png)

![Smith, potion, mushrooms, knight, slime, apple, treasure chest](assets/things.png)

| Rule | What it means |
|---|---|
| Model first | People, animals and rooms are built in three dimensions before they are drawn. No colour before the black figure alone tells what is happening |
| Shadow first | The shade is one large connected shape; light tones go only where it is not. Overlapping pieces are told apart by shade, not by lines |
| Five tones | Each material gets one middle colour; the other four follow from rules for lightness and hue |
| Bands make the material | Cloth gets darker one step at a time, metal gets dark and then light again, and hair is lighter the farther forward a strand lies |
| Texture | Things wear in their own units: blocks, boards, tiles. No round stains |
| Planes | Sky → far → middle → where things happen → right in front. Farther means fewer light tones and less detail |
| Fixed grid | Dot sizes never mix inside one picture |
| Cleanup | Lone dots without a meaning (dust) are removed and checked to be zero. Dots with a name, such as rivets, glints and eyes, are laid by hand and stay |

The first rule for colour is the [colouring know-how](skills/pixel-dot-art/references/coloring.en.md). The other principles, such as planes, shadows and texture, are distilled from [Pixelcore](https://github.com/xikhar/pixelcore) (MIT).
A fixed 16-color palette, dithering and a PICO-8 game look can be chosen too.

No image model and no external API. It runs on the **Python 3.8+ standard library**; only the step that builds a model opens
**one of Chrome, Chromium or Edge** without a window. three.js is included, so there is no Node.js and nothing else to install.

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
python3 scripts/dot.py model examples/things.js --view knight --out out/   # look at one model: clay and black figure (needs Chrome)
python3 scripts/dot.py model my.js --out out/ --viewer                     # read your own model -> my.ref, plus an HTML page to turn it
python3 scripts/dot.py paint examples/forge.py --out out/                 # the reference picture (320×180)
python3 scripts/dot.py paint examples/forge.py draw golden --out out/     # the same picture before sunset
python3 scripts/dot.py paint examples/forge.py draw night --out out/      # the same forge by firelight
python3 scripts/dot.py paint examples/forge.py draw day blow --out out/   # the same forge at the moment of the blow
python3 scripts/dot.py paint examples/things.py --out out/                 # smith, knight, slime, apple, potion, mushrooms, chest
python3 scripts/dot.py render examples/classic/slime.json --out out/       # 16-color mode: scene JSON -> pixel art
python3 scripts/dot.py pixelize photo.png --size 64 --outline --out out/   # image -> pixel art
python3 scripts/dot.py dump out/apple.png                                  # text map with coordinates
```

An example: the model `mug.js` and the picture `mug.py`.

```js
import { Solid, turn } from 'solid';
import { group, place, flat } from 'scene';

function mug() {
  const G = group('mug'), up = turn();                                  // directions are [forward, left, up]; the ground is up = 0
  G.part('body', 'CLAY', new Solid(1).drum([0, 0, 10], up, 9, 10, 1).cut(new Solid().drum([0, 0, 13], up, 7.6, 9, .5), .5));
  G.part('handle', 'CLAY', new Solid(1).path([[8, 0, 16], [13, 0, 15], [14, 0, 9], [8.6, 0, 5]], 1.5));
  G.part('band', 'BLUE', new Solid(.2).drum([0, 0, 7], up, 9.3, 1.6, .3));
  G.part('tea', 'TEA', new Solid(.2).drum([0, 0, 16.4], up, 7.8, .4, .1));
  G.marks.steam = [0, 0, 22];                                           // a name by which the picture finds this place
  return G;
}
export const views = { mug: () => ({ size: [34, 34], eye: flat(34, 34, { pitch: 28, on: [14, 28] }), groups: [place(mug(), [0, 0, 0], -25)] }) };
```

```python
from dotlib.lit import DAYS, Frame, Mat
from dotlib.model import Reference

M = {'CLAY': Mat('#c4664a'), 'BLUE': Mat('#3e6fc4'), 'TEA': Mat('#8c5a34'), 'WHITE': Mat('#ffffff', flat=True)}   # one middle colour for each material

def draw():
    v = Reference(__file__)['mug']                                      # the view 'mug' of mug.ref
    f = Frame(v.w, v.h, DAYS['day'])
    v.put(f, M, {'body': dict(soft=1), 'band': dict(line=False, thick=1), 'tea': dict(line=False)})   # how each part is handled
    v.glint(f, 'mug/body', M['WHITE'], rows=['w', 'w'])                 # the glaze shines
    return f
```

You can also draw from flat shapes without a model ([`lit-style.en.md`](skills/pixel-dot-art/references/lit-style.en.md), section 3).

- Colouring rules: [`references/coloring.en.md`](skills/pixel-dot-art/references/coloring.en.md)
- Building models: [`references/model.en.md`](skills/pixel-dot-art/references/model.en.md)
- Planning costume and composition: [`references/design.en.md`](skills/pixel-dot-art/references/design.en.md)
- Style guide and functions: [`references/lit-style.en.md`](skills/pixel-dot-art/references/lit-style.en.md)
- 16-color, retro and PICO-8 mode, image conversion: [`references/classic-style.en.md`](skills/pixel-dot-art/references/classic-style.en.md),
  scene JSON format [`scene-format.en.md`](skills/pixel-dot-art/references/scene-format.en.md), dithering research [`dithering.en.md`](skills/pixel-dot-art/references/dithering.en.md)

## Repository layout

```text
skills/pixel-dot-art/     the skill (SKILL.md, scripts/, references/, palettes/, styles/, examples/)
  scripts/model/          the model kit (volumes, cloth, body, camera) and three.js
  examples/*.js, *.ref    the models of the examples, and what was read from them (so that paint works without Chrome)
  agents/openai.yaml      Codex UI metadata (ignored by Claude Code)
.claude/skills/           -> symlink to skills/ (Claude Code finds it inside the repo)
.agents/skills/           -> symlink to skills/ (Codex finds it inside the repo)
assets/                   README pictures (rebuilt by tools/build_gallery.py)
install.sh                installs into ~/.claude/skills and ~/.agents/skills
```

## License

[MIT](LICENSE). The style's principles are distilled from Pixelcore (MIT, © 2026 Shikhar); the code is written new.
[three.js](https://github.com/mrdoob/three.js) (MIT, © 2010-2024 three.js authors) is included unchanged in `scripts/model/vendor/`. The palettes are their authors' public palettes —
DawnBringer 16 (DawnBringer), PICO-8 (Lexaloffle), Sweetie 16 (GrafxKid), Endesga 16 (Endesga).
