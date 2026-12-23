---
name: pixel-dot-art
description: 이미지 설명(프롬프트)으로 도트 그림(픽셀아트 스프라이트·아이템 아이콘·캐릭터·배경)을 만드는 스킬. 이미지 생성 모델 없이 에이전트가 three.js로 입체 레퍼런스 모형을 먼저 만들어 자세와 형태를 잡고, 그것을 보며 파이썬으로 직접 그린다. 기본 화풍은 재질마다 다섯 톤으로 칠하는 셀 명암 도트(그림자 먼저, 재질별 띠 순서, 외톨이 점 0개). 16색 고정 팔레트·디더링·PICO-8 게임풍과 이미지→도트 변환도 고를 수 있다. "도트 그려줘", "도트 찍어줘", "픽셀아트", "8비트/16비트 스프라이트", "게임 아이템 아이콘", "레트로 게임 그래픽", "이 이미지를 도트로 바꿔줘", "16색 팔레트", "디더링" 같은 요청이면 스킬 이름을 말하지 않아도 반드시 이 스킬을 사용할 것. Also use for English requests about pixel art, sprites, retro game graphics, limited-palette art, dithering, or pixelating an image.
---

# 도트 그림 (Pixel Dot Art)

이 스킬은 이미지 생성 모델 없이 동작한다. 화가가 모델을 세워 놓고 그리듯이, **에이전트(Claude, Codex 등)가 three.js로 입체 모형을 먼저 만들어
자세와 형태를 확인하고, 그 모형을 보며 짧은 파이썬 스크립트로 도트를 찍는다.** 톤과 그림자는 엔진(`scripts/dotlib/lit.py`)이 놓는다.
에이전트는 **무엇이 어떤 형태이고 무슨 재질인가**와 재질마다 중간색 하나를 정하고, 눈·입·못처럼 작은 것을 손으로 찍는다. 밝은 색과 그늘 색은 고르지 않는다.

**색칠의 첫 번째 규칙은 `references/coloring.md`다.** 다른 문서와 어긋나면 그 문서를 따른다.

필요 환경: Python 3.8+ 표준 라이브러리. 모형을 만들 때만 Chrome·Chromium·Edge 중 하나 (three.js는 들어 있고 Node.js와 네트워크는 불필요).
Claude Code와 OpenAI Codex에서 같은 폴더 그대로 동작한다.

## 어떤 방식으로 그릴까

| 요청 | 방식 | 읽을 문서 |
|---|---|---|
| 보통의 도트 그림 전부 (**기본**) | `dot.py model 그림.js` → `dot.py paint 그림.py` | `references/coloring.md`, `references/model.md`, `references/lit-style.md` |
| "16색", "디더링", "레트로", "PICO-8 느낌"을 **명시적으로** 원할 때 | `dot.py render 장면.json` | `references/classic-style.md` |
| 사용자가 준 이미지를 도트로 | `dot.py pixelize 이미지` | `references/classic-style.md`의 "이미지 입력" |

references는 한국어판(`이름.md`)과 영어판(`이름.en.md`)의 내용이 같다. 편한 쪽 하나만 읽는다.

경로: 아래 명령의 `SKILL_DIR`은 이 SKILL.md가 있는 폴더의 절대 경로로 바꿔 쓴다.
그림 스크립트와 출력은 사용자 작업 폴더에 둔다 — 스킬 폴더 안에는 쓰지 않는다.

## 작업 흐름 (기본 화풍)

1. **`references/coloring.md`를 먼저, 이어서 `model.md`와 `lit-style.md`를 읽는다.** 칠하는 규칙, 모형을 만드는 함수, 재질 색 표, 자주 하는 실수가 있다.
2. 쓰기 전에 네 줄로 정한다: 무엇을 하고 있는 장면인가 / 빛은 어디서 오는가 / 먼 것부터 가까운 것까지의 층 /
   단색 그림자로만 봐도 무엇인지 알 수 있는 윤곽. **인물의 옷을 새로 짓거나 배경이 있는 장면이면 `references/design.md`(의상과 구도)를 읽고,**
   옷은 표 한 줄로, 화면은 덩어리로 짠 초안으로 시작한다.
3. 가장 비슷한 견본을 `examples/`에서 찾아 시작한다. `.js`가 모형, 같은 이름의 `.py`가 그림이다.
   - `things.js`, `things.py` — 대장장이, 기사, 슬라임, 사과, 물약, 버섯, 보물상자 (단일 그림)
   - `forge.js`, `forge.py` — 대장간 안 320×180 (방·인물·소품이 있는 장면, 기준 그림). `draw night`는 화덕과 등불만 켜진 밤, `draw day blow`는 내리치는 순간
4. **모형**: `dot.py model 그림.js --view 이름`으로 찰흙 그림과 검은 그림자를 뽑아 **직접 열어 보고** 고친다 (2–4회).
   검은 그림자만으로 무슨 일인지 읽히기 전에는 색으로 넘어가지 않는다. 다 되면 `--view` 없이 돌려 `그림.ref`를 만든다.
5. **그림**: 재질과 중간색을 고르고, 먼 쪽에 `far`를 주고, 얼굴과 작은 것을 찍은 뒤 `paint`로 렌더한다. **결과 PNG를 직접 열어 보고** 고친다 (2–4회).
6. 결과를 보고한다.

모형을 건너뛰어도 되는 경우: Chrome이 없을 때, 또는 32×32 과일처럼 모양 몇 개로 충분한 아이콘. 이때는 `lit-style.md` 3장의 모양 함수로 그린다.

최소 예시 — 모형 `mug.js`:

```js
import { Solid, turn } from 'solid';
import { group, place, flat } from 'scene';

function mug() {
  const G = group('mug'), up = turn();                                  // 방향은 [앞, 왼쪽, 위], 바닥은 위 = 0
  G.part('body', 'CLAY', new Solid(1).drum([0, 0, 10], up, 9, 10, 1).cut(new Solid().drum([0, 0, 13], up, 7.6, 9, .5), .5));
  G.part('handle', 'CLAY', new Solid(1).path([[8, 0, 16], [13, 0, 15], [14, 0, 9], [8.6, 0, 5]], 1.5));
  G.part('band', 'BLUE', new Solid(.2).drum([0, 0, 7], up, 9.3, 1.6, .3));
  G.part('tea', 'TEA', new Solid(.2).drum([0, 0, 16.4], up, 7.8, .4, .1));
  G.marks.steam = [0, 0, 22];                                           // 그림에서 이 자리를 찾을 이름표
  return G;
}
export const views = { mug: () => ({ size: [34, 34], eye: flat(34, 34, { pitch: 28, on: [14, 28] }), groups: [place(mug(), [0, 0, 0], -25)] }) };
```

그림 `mug.py`:

```python
from dotlib.lit import DAYS, Frame, Mat
from dotlib.model import Reference

M = {'CLAY': Mat('#c4664a'), 'BLUE': Mat('#3e6fc4'), 'TEA': Mat('#8c5a34'), 'WHITE': Mat('#ffffff', flat=True)}   # 재질마다 중간색 하나

def draw():
    v = Reference(__file__)['mug']                                      # mug.ref의 'mug' 장면
    f = Frame(v.w, v.h, DAYS['day'])
    v.put(f, M, {'body': dict(soft=1), 'band': dict(line=False, thick=1), 'tea': dict(line=False)})   # 부분마다 다루는 법
    v.glint(f, 'mug/body', M['WHITE'], rows=['w', 'w'])                 # 유약의 반짝임
    return f
```

```bash
python3 SKILL_DIR/scripts/dot.py model mug.js --out out/      # out/mug_mug_model.png (찰흙과 검은 그림자), mug.ref
```

```bash
python3 SKILL_DIR/scripts/dot.py paint mug.py --out out/      # out/mug.png 외
```

- `draw()`는 `Frame` 하나, 또는 색을 함께 쓸 스프라이트 묶음 `{이름: Frame}`을 돌려준다.
- 다른 함수나 인자도 부를 수 있다: `paint forge.py draw golden`, `paint forge.py draw night`, `paint things.py draw knight`.
- `model`의 옵션: `--view 이름`(한 장면만 보기, `.ref`는 안 쓴다), `--viewer`(돌려 볼 수 있는 HTML 한 장 — 사용자가 모형을 보고 싶어 할 때).
- `paint`의 옵션: `--name`, `--base 512`(긴 변의 출력 px), `--unit 8`(도트 1개의 px), `--bg "#d6e2e8"`(기본은 투명), `--planes`(근경·중경·원경의 몫과 명도를 재고 층 그림을 함께 저장).

출력 (`out/`): `이름.png`(1배 원본, 게임에 넣는 파일), `이름@8x.png`(정수배 확대), `이름_preview.png`(격자·쓴 색·실제 크기 썸네일),
`이름_report.json`(`colors` 쓴 색 수, `orphan_dots` 뜻 없는 외톨이 점(먼지) 수, `lone_share` 외딴 점 전체의 비율 %, `palette`).

## 크기

| 용도 | 격자 |
|---|---|
| 아이템·아이콘 | 32×32 ~ 48×48 |
| 생물·소품 | 48×40 ~ 72×48 |
| 캐릭터 | 64×96 안팎 (사람 키 80도트 정도) |
| 장면·배경 | 320×180, 작게는 160×90 |

크기를 말하지 않으면 위 값으로 정하고 보고에 적는다. 한 그림 안의 도트 크기는 항상 같다.
같은 게임의 그림은 같은 빛(`DAYS`)과 같은 `Mat`를 쓴다 — 그래야 한 세트로 보인다.

## 직접 보고 다듬기

확대본(또는 `_preview.png`)을 이미지 보기 도구로 **실제로 열어 본다.** 숫자만 보고 끝내지 않는다. 확인할 것:

1. 실제 크기 썸네일에서도 무엇인지 한눈에 읽히는가? (아니면 윤곽 문제)
2. 빛 방향이 하나로 보이는가? (밤이면 등불마다 빛 웅덩이가 또렷한가?) 그림자가 하나로 이어진 큰 모양인가?
3. 넓고 조용한 면이 약 70 %, 자세한 곳이 약 30 %인가? 자세한 곳이 봐야 할 곳에 모였는가?
4. 큰 면이 통째로 그늘에 묻히지 않았는가? (앞 물건의 `near`·`thick`을 줄이거나 면의 `face`를 빛 쪽으로)
5. 작은 강조색이 옆 색으로 합쳐지지 않았는가? (`KEEP`에 넣는다)
6. 재질마다 다루는 법이 다른가? 천은 조용하고, 갑옷·얼굴·손에는 이름 있는 점(못, 반사, 눈)이 있는가? (`references/lit-style.md` 6–7장)
   금속은 어두워졌다가 다시 밝아지는가? 먼 팔다리는 밝은 톤 없이 뒤로 물러나는가? `references/coloring.md`의 DON'T 칸을 하나씩 대조한다.
   **얼굴만 옷보다 곱게 칠하지 않았는가?** 얼굴도 옷과 같은 다섯 톤이다 — 톤이 많아지면 그곳만 사진처럼 뜬다.
7. 3D 렌더를 줄인 것처럼 보이지 않는가? (천은 `soft`로 조용하게, 얼굴과 반짝임은 손으로 찍었는지)
8. `orphan_dots`가 0인가? 색이 재질 수 × 5보다 많지 않은가? (많으면 손으로 만든 색이 섞인 것이다)

정확한 좌표가 필요하면 `python3 SKILL_DIR/scripts/dot.py dump out/이름.png --region 10,5,40,30`,
여러 장을 비교하려면 `python3 SKILL_DIR/scripts/dot.py sheet out/a.png out/b.png --scale 8 --out out/compare.png`.

## 결과 보고

사용자가 쓴 언어로 짧게 알린다: 확대본을 보여 주고 파일 경로, 격자 크기와 출력 해상도, 쓴 색 수,
외톨이 점이 0개인지, 기본값으로 정한 것(크기·시간대 등). 눈에 띄는 약점이 남았으면 그것도 적는다.
