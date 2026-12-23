---
name: pixel-dot-art
description: 이미지 설명(프롬프트)으로 도트 그림(픽셀아트 스프라이트·아이템 아이콘·캐릭터·배경)을 만드는 스킬. 이미지 생성 모델 없이 에이전트가 파이썬 그림 스크립트로 직접 그린다. 기본 화풍은 빛을 계산하는 셀 명암 도트(재질마다 고유색 하나 + 햇빛·하늘빛, 적은 색, 외톨이 점 0개). 16색 고정 팔레트·디더링·PICO-8 게임풍과 이미지→도트 변환도 고를 수 있다. "도트 그려줘", "도트 찍어줘", "픽셀아트", "8비트/16비트 스프라이트", "게임 아이템 아이콘", "레트로 게임 그래픽", "이 이미지를 도트로 바꿔줘", "16색 팔레트", "디더링" 같은 요청이면 스킬 이름을 말하지 않아도 반드시 이 스킬을 사용할 것. Also use for English requests about pixel art, sprites, retro game graphics, limited-palette art, dithering, or pixelating an image.
---

# 도트 그림 (Pixel Dot Art)

이 스킬은 이미지 생성 모델 없이 동작한다. **에이전트(Claude, Codex 등)가 짧은 파이썬 그림 스크립트를 쓰고**,
엔진(`scripts/dotlib/lit.py`)이 빛·그림자·색을 계산해 도트로 찍는다. 에이전트는 **무엇이 어떤 모양이고,
어느 쪽을 보고, 얼마나 앞에 있고, 무슨 색인가**만 정한다. 밝은 색과 그늘 색은 고르지 않는다.

필요 환경: Python 3.8+ 표준 라이브러리만, 네트워크 불필요. Claude Code와 OpenAI Codex에서 같은 폴더 그대로 동작한다.

## 어떤 방식으로 그릴까

| 요청 | 방식 | 읽을 문서 |
|---|---|---|
| 보통의 도트 그림 전부 (**기본**) | `dot.py paint 그림.py` | `references/lit-style.md` |
| "16색", "디더링", "레트로", "PICO-8 느낌"을 **명시적으로** 원할 때 | `dot.py render 장면.json` | `references/classic-style.md` |
| 사용자가 준 이미지를 도트로 | `dot.py pixelize 이미지` | `references/classic-style.md`의 "이미지 입력" |

references는 한국어판(`이름.md`)과 영어판(`이름.en.md`)의 내용이 같다. 편한 쪽 하나만 읽는다.

경로: 아래 명령의 `SKILL_DIR`은 이 SKILL.md가 있는 폴더의 절대 경로로 바꿔 쓴다.
그림 스크립트와 출력은 사용자 작업 폴더에 둔다 — 스킬 폴더 안에는 쓰지 않는다.

## 작업 흐름 (기본 화풍)

1. **`references/lit-style.md`를 읽는다.** 그리는 순서, 함수, 재질 색 표, 자주 하는 실수가 있다.
2. 스크립트를 쓰기 전에 네 줄로 정한다: 무엇을 하고 있는 장면인가 / 빛은 어디서 오는가 / 먼 것부터 가까운 것까지의 층 /
   단색 그림자로만 봐도 무엇인지 알 수 있는 윤곽.
3. 가장 비슷한 견본 함수를 `examples/`에서 찾아 시작한다.
   - `things.py` — 기사, 대장장이, 슬라임, 사과, 물약, 버섯, 보물상자 (단일 그림)
   - `forge.py` — 산기슭 대장간 320×180 (배경·인물·소품이 있는 장면, 기준 그림). `draw night`는 화덕과 등불이 켜진 밤
4. `paint`로 렌더한다.
5. **결과 PNG를 직접 열어 보고** 고친다 (보통 2–4회).
6. 결과를 보고한다.

최소 예시 (`mug.py`):

```python
from dotlib.lit import BASE, DAYS, DEEP, Frame, Mat, blob, ellipse, limb, rect

CLAY, TEA, BLUE = Mat('#b8654c'), Mat('#8c5a34', .3), Mat('#40709f')        # 재질마다 고유색 하나

def draw():
    f = Frame(32, 32, DAYS['day'])                                         # 가로, 세로, 빛
    f.put(limb([(21, 12, 3), (28, 14, 3), (27, 21, 3), (21, 23, 3)]), CLAY, near=2, thick=3)      # 손잡이
    f.put(blob([(6, 9, 0), (22, 9, 0), (21, 25), (18, 28, 0), (10, 28, 0), (7, 25)]).tube(), CLAY, near=4, bulge=4, part='mug')
    f.put(rect(6, 17, 16, 3), BLUE, near=8, part='mug', face=lambda x, y: ((x - 13.5) / 9, 0, .7))  # 띠: 몸통과 같은 면
    f.put(ellipse(14, 9, 8, 3), CLAY, near=9, part='mug', face=(0, -.8, .6))
    f.put(ellipse(14, 9.5, 6.4, 1.9), TEA, near=9, thick=0, fix=DEEP)
    return f
```

```bash
python3 SKILL_DIR/scripts/dot.py paint mug.py --out out/
```

- `draw()`는 `Frame` 하나, 또는 색을 함께 쓸 스프라이트 묶음 `{이름: Frame}`을 돌려준다.
- 다른 함수나 인자도 부를 수 있다: `paint forge.py draw golden`, `paint forge.py draw night`, `paint forge.py sprites`.
- 옵션: `--name`, `--base 512`(긴 변의 출력 px), `--unit 8`(도트 1개의 px), `--bg "#d6e2e8"`(기본은 투명).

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
2. 빛 방향이 하나로 보이는가? (밤이면 등불마다 빛 웅덩이가 또렷한가?) 그림자가 물건을 바닥과 벽에 붙여 주는가?
3. 넓고 조용한 면이 약 70 %, 자세한 곳이 약 30 %인가? 자세한 곳이 봐야 할 곳에 모였는가?
4. 큰 면이 통째로 그늘에 묻히지 않았는가? (앞 물건의 `near`·`thick`을 줄이거나 면의 `face`를 빛 쪽으로)
5. 작은 강조색이 옆 색으로 합쳐지지 않았는가? (`KEEP`에 넣는다)
6. 재질마다 다루는 법이 다른가? 천은 조용하고, 갑옷·얼굴·손에는 이름 있는 점(못, 반사, 눈)이 있는가? (`references/lit-style.md` 6–7장)
   **얼굴만 옷보다 곱게 칠하지 않았는가?** 얼굴도 두 톤이다 — 톤이 많아지면 그곳만 사진처럼 뜬다.
7. `orphan_dots`가 0인가? 단일 그림은 5–30색, 장면은 24–96색 안인가?

정확한 좌표가 필요하면 `python3 SKILL_DIR/scripts/dot.py dump out/이름.png --region 10,5,40,30`,
여러 장을 비교하려면 `python3 SKILL_DIR/scripts/dot.py sheet out/a.png out/b.png --scale 8 --out out/compare.png`.

## 결과 보고

사용자가 쓴 언어로 짧게 알린다: 확대본을 보여 주고 파일 경로, 격자 크기와 출력 해상도, 쓴 색 수,
외톨이 점이 0개인지, 기본값으로 정한 것(크기·시간대 등). 눈에 띄는 약점이 남았으면 그것도 적는다.
