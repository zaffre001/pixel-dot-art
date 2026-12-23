# Measurements and sources behind the motion know-how

[한국어](motion-data.md) | **English** — same content.

This page tells where the rules of [`motion.en.md`](motion.en.md) come from. You do not need it to make a motion. The numbers are the rule numbers of `motion.en.md`.
Read the figures as tendencies, not as the right answer.

## 1. The rough

The rough that was copied had six colors. Its three skin tones told parts, and near from far, apart; they were not light.

## 2. Time

| The copied thrust | Time |
|---|---|
| Ready pose | 300 ms |
| Pull back and sink, three frames | 140, 120, 120 ms |
| The strike | 60 ms |
| Hold at full stretch | 120 ms |

Ten frames used only five drawings of the body. The rest were the same drawing pushed by one or two dots; only the sword and its trail were drawn anew.

## 3. Dots kept from the frame before

Each frame was matched with the frame before and the dots used again were counted. A dot that was kept but moved counts as kept.

| Motion | Dots kept |
|---|---|
| Idle (4 clips) | 63-95 % |
| Walk (8 clips) | 5-89 % |
| Wind-up of an attack | 75 % |
| The swing itself (3 clips) | 0-8 % |
| Hold and settle | 36-99 % |

## 4. The walk

| | Real game | The default `walk` | `mage_walk` |
|---|---|---|---|
| Widest step | 33-50 % of the height (7 clips) | 17-19 % | 41 % |
| Chest | turns in every frame; 19-38 % of its dots kept (6 clips) | does not turn | ±26 degrees |
| When the body is lowest | when the feet are farthest apart (6 of 7) | one frame later | when the feet are farthest apart |
| Way of the far hand | 48 dots (the copied walk) | 4 dots | 45 dots |

- Only the walk with a spear on the shoulder kept 80 % of the dots of the chest. It seems to be because its arm cannot swing.
- `speed` 8 and `twist` ±14 took the step of the mannequin from 17 % to 34 %.

## 5. The head

- Five of the seven walks used one drawing of the head, moved by one or two dots. The copied walk of the female mage uses three.
- All 41 dots of the face seen in the first of them are the face of the standing body, so the dots tell what was changed for the other two.
- The two ears on the hairband stood 11, 6.5 and 5.5 dots apart. With the standing head 57 degrees to the side, as in `mage_f`, that is 14 and 17 degrees more. Even in profile the shape of the head does not turn to 90.
- The first guess was 33 degrees. The side hair covered the eye and the face was gone, and that is why the ears were measured.

## 6. The attack

In the slash that was copied, the dots kept from the frame before were 75 % in the wind-up, 3, 3 and 8 % in the swing, and 36, 51, 55 and 55 % in the settle. What was drawn anew in the settle was almost only the cape. The head moved by 6, 3, 2 and 2 dots while settling.

## 7. The planted foot

In the walk that was copied the planted foot moved unevenly, by 2 to 17 dots a frame. This skill keeps it even so that slips can be checked.

## 8. The legs

In the walk that was copied the legs kept 4-16 % of their dots. Real walks draw the legs anew in nearly every frame.

## 10. The ornament

One bow at the hem was counted over the 8 frames of the mannequin's walk. Bent with the cloth it had 13 to 21 dots and all eight drawings differed. Moved as one piece it had 22 to 26 dots in six drawings. What differed were edge dots that sank into the cloth beside it.

## 11. The check

While making the walk, the plan had the feet exactly right, but in one frame of the finished picture a foot was one or two dots short: the leg had run out of bone. That is why `foot_slips` is measured where the foot was drawn.

## Copying record

| Motion | Frames | Outline shared with the original |
|---|---|---|
| Walk of the female mage | 10 | 91 % |
| Slash of the knight | 9 | 92 % |

The thrust rough was copied before these.

## Sources and limits

- Material: TDF's public [academy course examples](https://www.designfrontier.co.kr/class) and [Dungeon & Fighter work](https://www.designfrontier.co.kr/project/199), and moving pictures posted to the costume contest.
  The artwork belongs to Neople, TDF and the entrants and is not included in this repository. Every picture in the documents shows a mannequin made for it.
- Most of the walks are clothes that entrants drew over the walk of the game. The body under the clothes could not be measured.
- The figures for legs and face come from the one copied walk of the female mage. The heads of other characters were not checked.
- The wide step was confirmed only on a figure whose clothes cover the chest.
- This document once said "the body is never redrawn". Measuring real walks showed that this only holds for idles and small steps, so it was corrected.
