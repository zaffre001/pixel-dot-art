# Colouring rules: splitting a surface into tones

[한국어](coloring.md) | **English** — same content; read either one.

**Colouring rules** worked out by copying large monsters and character costumes in the Dungeon & Fighter tradition. This is not about
what to draw. It is about how many tones a surface you have already drawn is split into, and which tones may touch.
Every picture here was drawn for this document. Where the measured numbers come from, and their limits, is at the end.

A **ramp** is one material's tones lined up from dark to light. A **step** is the distance along that ramp.

## In short

1. **Start with one tone per surface.** If it does not read like that, more tones will not save it.
2. **Place the shadow shape first; light only goes where the shadow is not.**
3. **On cloth, skin and feathers only neighbouring tones touch.** Metal alone skips steps.
4. **A lighter tone is a small island inside the previous one,** pushed towards the light, not centred.
5. **The order of the bands makes the material, not the colour.**
6. **Separate overlapping pieces with shade, not with a line.**
7. **Things further away use the lower part of the same ramp.** No new colours.
8. **Do not fill the gap between tones with dithering.** End the border as a solid shape.
9. **The smaller the part, the more freely you use both extremes.** Crowding one tone makes it dull.
10. **Keep dark cloth narrow and white cloth wide.** The lightness range of black, red and navy cloth is a little over half that of white cloth.
11. **To recolour, keep the tones and swap only the ramps.** The trim alone flips to the opposite of the cloth.

## 1. Order of work

![Four stages: flat, shadow, light tone, both extremes](coloring/order.png)

| Stage | What to do | Keep to |
|---|---|---|
| 1. Base | Fill the whole surface with one middle tone | Check that it differs in lightness from the parts beside it |
| 2. Shadow | Place the shadow **shape** one step darker | One large connected shape, not fragments |
| 3. Light | Place an island one step lighter inside the base | Never on top of the shadow |
| 4. Extremes | Darkest tone inside the shadow, lightest inside the light island | Each smaller than the tone it sits in |

Measuring the original dragon's belly stage by stage gives exactly this order.

- The tones go from 2 to 6 to 7. The first two are the middle tone (lightness 0.49) and the shadow (0.26); there is no light tone yet.
- In the first step that adds tones, 60 % of the dots got lighter and **0 % got darker**, because the shadow was already settled.
- The lightest 15 % landed on **base-tone dots**, 100 % after rounding. It stays out of the shadow.
- Finishing does not add tones, it **spreads the extremes**: the darkest goes from 0.25 to 0.21, the lightest from 0.65 to 0.69.

## 2. Round surfaces: which tones may touch

![Shading gathered in the middle, shading that skips steps, shading pushed towards the light](coloring/form.png)

- Left (×): it gets lighter by the same width all along the outline. With no light direction it looks like a cushion.
- Middle (×): the lightest tone sits right against the darkest. The surface looks cut out and pasted on instead of curved.
- Right (○): one step at a time, with the light islands nested and pushed towards the light. Bands are narrow on the lit side and wide on the shaded side.

I counted every border between tones in the originals and took the share that touches the neighbouring step.
"Chance" is the value if the same amounts of each tone were placed at random.

| Material | Borders with the next step | Chance | Light/dark reversals (per 10 dots) |
|---|---|---|---|
| Cape | 97 % | 78 % | 0.6 |
| Feathers (near wing / far wing) | 83 % / 88 % | 64 % / 67 % | 0.8 / 0.9 |
| Dark scales | 88 % | 62 % | 1.4 |
| Belly skin | 82 % | 39 % | 1.5 |
| Rock | 79 % | 31 % | 2.2 |
| Gold scales | 74 % | 46 % | 1.9 |
| Shoulder plate | 56 % | 44 % | 3.0 |
| Blue plate armour | 35 % | 23 % | 2.9 |

- The softer the material, the more it changes one step at a time; the harder and shinier, the more it skips.
- On soft materials, skips of two steps or more have fixed places. Marking them on the near wing showed 67 % on the **outline**
  and nearly all the rest **where pieces overlap**. Inside the surface of one piece there are almost none.

## 3. Materials: the order of the bands

![Cloth and metal painted with the same shape and the same five colours](coloring/material.png)

Both pictures have the same shape and the same five colours. Only the order of the bands differs. The left reads as cloth, the right as metal.

| Material | How to place the bands |
|---|---|
| Cloth | Long dark valleys and light ridges. They start as a point where the cloth hangs and widen downwards. Neighbouring steps only |
| Plate | Light → middle → dark → **back to light**. The darkest band lies inside, not at the edge. Add one weaker light band at the shaded end |
| Plate seams | A light line directly under the dark line. This gives thickness |
| Feathers, scales | Split each piece in two along its length: light tone by the lit edge, shade on the other side |
| Muscle, skin | Two or three nested oval islands. Separate muscles with a tone one or two steps darker, not with black |
| Hair, fur | Lay the masses at the back dark, then add strands that get lighter as they come forward |
| Rock | Two-tone chunks per plane. A dent is a pair: a light dot above, a dark dot below |
| Chain mail | The only place that uses a checker. It is a pattern, not shading |

Where the lightest tone goes also depends on the material.

- **Round things and folds**: inside the light island, never along the edge.
- **Thin pieces (feathers, blades)**: just inside the one-dot outline on the lit edge.
- **Plate**: two places, a round spot on the bulge and a thin line beside a seam.

## 4. Overlapping pieces

![Scales separated by black lines and scales separated by shade](coloring/overlap.png)

On the left every piece has a black line around it; on the right only tones separate them. This style is the right one.

- Leave the edge of the upper piece light and **drop shade on the piece below**. The border is where light meets dark.
- The shade is a **wedge**, not an even band: thick at the root where the piece goes under, gone towards the tip.
- Keep the darkest tone for the gaps at the root. On the near wing it was 1 % of the area.

## 5. Near and far

![A far wing painted with the same tones and one painted lower on the ramp](coloring/depth.png)

On the left both wings are painted alike and merge into one mass. On the right the far wing has lost the two lightest tones.

The original angel uses **no new colour** for the far wing. It takes only the three darker of the near wing's five tones.

| Tone (dark → light) | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Near wing | 1 % | 22 % | 33 % | 37 % | 8 % |
| Far wing | 29 % | 34 % | 37 % | none | none |

The near side's base tone becomes the far side's lightest. That makes distance without adding colours. It should also work for the far arm, the far leg and the inside of a cape.

## 6. How much of each tone

| Material | Area per tone (dark → light) |
|---|---|
| Cape | 38 · 46 · 15 · 1 % |
| Dark scales | 35 · 38 · 18 · 4 · 4 % |
| Shoulder plate | 42 · 24 · 15 · 9 · 7 · 2 % |
| Gold scales | 14 · 27 · 26 · 21 · 8 · 4 % |
| Belly skin | 13 · 24 · 24 · 15 · 13 · 11 % |
| Near wing | 1 · 22 · 33 · 37 · 8 % |

- **The two largest tones set the impression.** Dark materials have 66–84 % in their two darkest tones; the light wing has 70 % in tones 3 and 4.
- The lightest tone is **1–11 %** in the table above. With more, it stops glinting and just looks washed out. Costume parts only a few dots wide are different (section 9).
- Four tones are enough for cloth, about six for skin and metal. Fix the areas before adding another tone.

## 7. Building a ramp

Measured from the originals, as OKLCH lightness/chroma/hue.

| Material | Dark → light | How to read it |
|---|---|---|
| Gold | .20/.07/26 → .32/.07/35 → .45/.10/59 → .63/.13/65 → .73/.14/74 → .84/.16/86 | Turns 60° from red-brown to yellow. Chroma rises with lightness |
| Blond hair | .51/.09/51 → .59/.10/60 → .66/.12/66 → .75/.13/72 → .85/.13/83 | Same direction as gold, with a shallower dark end |
| Cream feathers | .66/.11/56 → .77/.11/71 → .87/.10/85 → .96/.07/96 → .99/.01/95 | The shadow is orange. No grey mixed in |
| White fur | .65/.03/11 → .80/.03/52 → .93/.02/56 → .99/.00 | **The shadow of white is a reddish grey-violet, not a neutral grey** |
| Blue plate | .42/.03/282 → .54/.05/282 → .65/.08/280 → .71/.09/279 → .84/.05/288 → .91/.04/296 | Chroma peaks in the middle-light tone and drops in the highlight |
| Navy cloth | .18/.01/261 → .23/.02/264 → .31/.03/260 → .37/.03/260 | Hue stays, only lightness moves, in small steps |
| Rock | .39/.01/107 → .58/.02/107 → .68/.03/96 → .76/.04/85 → .82/.02/56 → .89/.01/51 | Shadow is greenish grey, light is pinkish white |

- **For gold, hair and skin, do not change lightness alone.** Move the hue as well: towards yellow as it gets lighter, towards red as it gets darker. Some materials, such as navy cloth, keep nearly the same hue.
- Blue plate and cream feathers lose chroma in the highlight. Gold and blond hair keep it to the end.
- This table is an observation, not a proposal to change the skill's default palette. With a fixed palette, pick the nearest neighbouring colours.

### One set of tones, several ramps

![The same tones in black, white, red and navy ramps](coloring/recolor.png)

All four pictures have the same tone number on every dot. Only the ramps change. For the cloak, clothes, trim and boots I picked one middle colour each and built the other four tones with the rules below.

One sheet shows 9 costume designs in four colourings each, so the same costume could be laid over itself. The dots of each design fell into 42–91 groups,
and a group always changed together in all four colourings. A colour variant is not repainted; **only its ramps are swapped**.

| Cloth | Lightness (dark → light) | Range | Hue | Chroma |
|---|---|---|---|---|
| Black | .13 · .18 · .24 · .32 · .42 | .29 | 310–325° | About .015, a slight violet tint |
| Red | .22 · .26 · .32 · .39 · .47 | .25 | 16° → 20° | .06 → .12, stronger as it gets lighter |
| Navy | .14 · .18 · .21 · .31 · .44 | .30 | 272–282° | About .035 |
| Pink | .51 · .60 · .72 · .82 · .91 | .40 | 1° → 19° | .09 → .05 |
| Gold, cream | .48 · .57 · .70 · .81 · .90 | .42 | 30° → 82° | About .05 |
| White | .52 · .63 · .74 · .87 · .98 | .47 | 292–305° | .02 → .01, the shadow is a grey-violet |

![A black cloak with a wide lightness range and one with a narrow range, a white cloak whose trim is lost and one with dark trim](coloring/range.png)

- **Do not give black cloth the lightness range of white cloth.** The first picture (×) lightens the black cloak up to white and it turns into grey silk. The second (○) stops at .43 and stays black.
- **Give the trim the opposite lightness of the cloth.** The third (×) has cream trim on a white cloak and the line disappears. The fourth (○) flips it to navy.
  Across 4 men's designs I counted 805 trim and pattern dots that are light on black, red and navy cloth; on the white version 95 % of them became darker than the cloth.
- Leave the skin mostly unchanged in colour variants. Of the two costumes I copied, only the gold dress got a slightly tanned skin.

### Building a ramp from one middle colour

Once the middle tone's lightness is set, the other four usually land here. For values in between, read between two rows.

| Middle tone | Darkest | Dark | Light | Lightest |
|---|---|---|---|---|
| .24 | .15 | .19 | .32 | .42 |
| .33 | .22 | .26 | .43 | .54 |
| .45 | .31 | .36 | .56 | .68 |
| .60 | .42 | .49 | .72 | .83 |
| .74 | .52 | .62 | .86 | .95 |
| .82 | .57 | .69 | .93 | .99 |

How far the hue turns depends on the material. These are degrees per 0.1 of lightness.

| Material | Turn | Chroma |
|---|---|---|
| Black, navy, white cloth | 0–1° | Constant. White drops it only in the lightest tone |
| Red, pink cloth | 2–3° towards yellow | Red rises as it gets lighter, pink falls |
| Gold, cream | 9° towards yellow (9–16° in the first two costumes I copied) | Constant, or slightly lower at the light end |

I tested these rules on 52 original ramps, looking only at the middle colour. The colour error (OKLab) was .016 for ramps made by mixing in black and white and .013 for these rules.
The gain came from red (.028 → .021) and gold (.026 → .014); black, navy, white and pink were about the same either way.
The lightness error, .025, was larger than the colour error. **Get the lightness spacing right before turning the hue.**

### Two ways to hold an outfit together

![Ramps where each cloth keeps its own hue, ramps from violet to yellow, ramps from violet to sky blue](coloring/hue-path.png)

These three pictures share their tone numbers too. On the left **each cloth keeps its own hue**. In the middle and on the right every material **starts at the same dark hue and ends at the same light hue**.
Both exist in the originals. The left is easier for a costume that needs several colour variants; the other two suit a single outfit with one strong mood.

Costumes that share a hue path move like this. The numbers are the mean hue per lightness band.

| Costume | Dark → light |
|---|---|
| Red mage | 353° → 356° → 2° → 28° → 96° |
| Red priest | 338° → 350° → 27° → 46° → 92° |
| Cream priest | (none) → 344° → 22° → 49° → 91° |
| Blue gunblader | 283° → 279° → 275° → 250° → 228° |
| Ice priest | 296° → 291° → 284° → 267° → 219° |

- **The dark end is not always violet.** In the lightness band .25–.45, 17 of the first 19 costumes were violet to magenta (279–360°), but only 25 of the 62 measured later.
  30 of those 62 were red (0–30°). Red cloth stays red at its dark end and gold cloth goes brown. None of the 62 had a green dark end.
- The share of lightness bands where different materials gather at one hue (agreement 0.85 or more) was 76 % in the first set and 53 % in the second.
- **The shadow of white cloth** also comes in two kinds. In costumes with a shared path it takes the colour of the outfit: pinkish brown on the cream priest. On the colour-variant sheet it is always a pale grey-violet.

## 8. Light and outline

- Light comes from above. In **all** 9 pictures I checked, the upper third was lighter than the lower third. Left or right varies, so only keep it consistent within one picture.
- The outline follows the tone of the **surface it touches**, not a direction: a middle tone beside a light surface, the darkest tone beside a dark one.
  Darkening everything on the right and below puts black dots into a light top plane.
- There is almost no dithering between tones. Continuous checker patterns were 0.15 % of the dots or less, and the cape had none.
- Isolated dots were 0.3 % on cloth, 9.7 % on plate and 13.8 % on the head. Only place dots that have a name: an eye, a rivet, a glint.

## 9. Character costumes: painting small surfaces

![Flat, shading crowded into the middle tone, shading that uses both extremes](coloring/spread.png)

Left is one flat tone per part, the middle (×) crowds the middle tone, the right (○) uses all five tones. The middle and right pictures use the same colours.
The middle tone covers 49 % in the middle picture and 25 % on the right.

**Use the tones evenly.** On a costume the limbs are 5–9 dots wide, so one band averages only 1.3–1.9 dots. Unlike the large monsters led by two broad tones (section 6),
each tone takes up a similar area.

| Part | Area per tone (dark → light) |
|---|---|
| Mage, white cloth | 14 · 22 · 24 · 16 · 24 % |
| Mage, gold trim | 13 · 18 · 19 · 19 · 31 % |
| Mage, feathers | 19 · 20 · 20 · 14 · 28 % |
| Priest, gold trim | 16 · 28 · 18 · 19 · 19 % |
| Priest, cream cloth (broad surfaces) | 10 · 21 · 16 · 27 · 17 · 9 % |
| Suit, cloth | 10 · 16 · 30 · 23 · 22 % |
| Suit, white trim | 20 · 17 · 22 · 22 · 19 % |
| Dress, cloth (broad surfaces) | 16 · 16 · 18 · 19 · 31 % |

This is where my copies were furthest off. In the first pass I gave the gold trim 66 % middle tone on the mage and 64 % on the priest; the originals have 19 % and 18 %.
White cloth was 48 % against 24 %. I did it again on the next two costumes: 76 % of the suit's trim went into one light tone, where the original's largest tone has 22 %,
and the dress's hair was 50 % against 24 %. **When a small part looks dull, do not add tones; spread the crowded tone to both sides.**

| Part | How to paint it |
|---|---|
| Arms, legs, boots | Treat them as tubes. **Darken both edges** and put a light core inside. In 9 places I measured, the core covers 28–59 % of the width, and in 8 of them its centre sits 51–62 % from the left, slightly off the middle |
| Long trouser legs | **Do not run the same brightness from top to bottom.** On the suit's trousers the lightest tone covers 68 % of the near thigh, 0 % of the shin and 40 % of the hem; on the far leg 39 %, 0 % and 18 %. On the shin the core drops one step, and at the hem folds the lightest tone returns as short diagonals |
| Broad robe panels | Keep the bands wide and **lower the lightest tone by one step for every layer further back**. Of six tones, the front panel goes up to 6, the side panel to 5, the back panel to 4, and the lining is mostly 2 and 3. Gold trim divides the layers |
| Broad linings | Spend few tones. On the dress lining one dark base tone covers 69 %, with only a few lighter wedges on top |
| Gold trim, hems | Not a line of one colour. Use the whole ramp, but change it **in runs of a few dots**. The next dot has the same tone 40–49 % of the time, twice the chance value (21–22 %) |
| Outline | Do not make a separate one. **The two darkest tones of each material's own ramp** form the outline. These made up 77–100 % of the outline dots in the first two costumes; on the suit it was 100 % for cloth and 76 % for the wings, but only about half for hair and skin. In the gaps where materials meet inside the body, they share one darkest colour |

- Dark on both sides of a narrow tube is not the cushion shading of section 2. A cushion wraps a broad surface in rings along its outline; a tube has a core that runs along its length.
- I found no rule for where the trim gets light. I compared it with the tone of the cloth beside it, distance to the outline, height and left/right, and every link was weak (correlation -0.2 to 0.4).

## Checklist

Check at 1× size after painting.

- [ ] Does the shape still read with only the base and shadow tones?
- [ ] Is the shadow one connected shape rather than scattered pieces?
- [ ] Is the light island on the lit side rather than in the middle of the surface?
- [ ] On cloth and skin, is the lightest tone kept away from the darkest?
- [ ] On broad surfaces, does the lightest tone stay at around 10 % or less?
- [ ] On small parts, does every single tone stay well under half?
- [ ] Has black cloth stayed black instead of turning into grey silk?
- [ ] Does the trim differ from the cloth in lightness, also after recolouring?
- [ ] On metal, does it get light again after the dark band?
- [ ] Are overlaps shaded rather than patched with a line?
- [ ] Is the lightest tone absent from the far parts?

## Extra: what the animation taught

- In a rough, tones are not light. They **mark parts and near/far**. Three skin tones are enough.
- Impact comes from the difference in timing. The thrust had 380 ms of wind-up, 60 ms of release and a 120 ms hold at full reach.
- The trail is a one-dot line along the weapon's path. No blur and no transparency.
- You can reuse body drawings, but draw the in-between pose at the moment of release separately.

## If this moves into the skill (not done yet)

- Give materials a band order: one step at a time for cloth, returning to light for metal.
- Give shapes a "far" flag that paints them without the two lightest tones.
- Offer wedge shade between overlapping groups as an alternative to the inner line.
- Allow `orphan_dots` per material instead of requiring zero everywhere.
- Build five tones from one middle colour per material (the tables in section 7), and make colour variants by keeping the tones and swapping the ramps.

## Sources and limits

- Material: TDF's public [academy course examples](https://www.designfrontier.co.kr/class) and
  [Dungeon & Fighter work](https://www.designfrontier.co.kr/project/199). The artwork belongs to Neople and TDF and is not included in this repository.
- The last three parts of section 7 and all of section 9 come from six Dungeon & Fighter costume sheets, 81 costumes: first three sheets with 19, later three with 62. Compression had smeared the colours of five sheets, so I merged close colours before counting.
  The areas and widths in section 9 come only from the four costumes I copied (red mage, cream priest, dress, suit). The robe layers were seen on the priest alone and the trouser legs on the suit alone.
- The ramps per cloth colour and the middle-colour rules come from a single colour-variant sheet (9 designs × 4 colourings). In the test on 52 ramps, lightness was fitted without the design being tested, but the hue and chroma rules were set after seeing all of them.
- This document first said "the dark end is nearly always violet" and "one character shares one hue path". Measuring 62 more costumes showed many that do not fit, so it now describes two ways.
- Each material was measured on a single picture. Read the numbers as tendencies, not as targets. GIF conversion may have shifted colours slightly.
- The × in sections 2, 4 and 5 means "does not fit this style". Styles that outline in black exist too.
- The example pictures were measured the same way: next-step borders are 100 % for the round form, 100 % for cloth, 91 % for scales and 51 % for metal, in line with the originals.
- I actually copied only the rock, the knight, the thrust rough and four costumes. The monsters' feathers, gold, blue plate and skin were measured, and tried only as the examples here.
- For the costumes I took the outline, the material regions and the colours from the original and repainted only the tones. On the first try by eye the dots that matched the original were 51.7 % on the mage, 52.0 % on the priest, 60.4 % on the dress and 49.9 % on the suit.
  After enlarging and correcting row by row they were 93.7 %, 94.8 %, 90.2 % and 88.7 %. The first numbers are the ones that show skill, and they did not clearly improve over the four. The dress was easier because of its broad surfaces.
