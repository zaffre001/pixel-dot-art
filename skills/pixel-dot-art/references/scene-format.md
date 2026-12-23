# 장면 JSON 형식

**한국어** | [English](scene-format.en.md) — 내용은 같다. 둘 중 하나만 읽으면 된다.

## 목차
1. 최상위 구조
2. 좌표 규칙
3. 도형 종류
4. 공통 속성 (재질·form·역할·그룹·명암 조절, 재질 색과 색 변형, 금속·겹친 조각·먼 부위)
5. 레시피 (자주 그리는 것)
6. 흔한 실수

---

## 1. 최상위 구조

```json
{
  "name": "slime",
  "size": [48, 48],
  "palette": "db16",
  "style": "default",
  "style_overrides": {"outline": "black"},
  "background": null,
  "shapes": [ ... ]
}
```

| 키 | 필수 | 설명 |
|---|---|---|
| `name` | | 출력 파일 이름. 없으면 JSON 파일 이름 |
| `size` | | `[가로, 세로]` 도트 수. 없으면 스타일의 base/unit (기본 64×64). 출력 unit은 base÷가로의 정수 몫 |
| `palette` | | 팔레트 id 또는 경로. 없으면 스타일 값(db16) |
| `style` / `style_overrides` | | 화풍 파일 / 이 장면만 바꿀 값 |
| `background` | | `null`(투명, 기본) 또는 팔레트 색 이름 — 단색 배경 |
| `materials` / `colorings` | | 재질마다 자기 램프를 만들기 / 램프만 바꾼 색 변형 (4장의 "재질 색과 색 변형") |
| `shapes` | ✔ | 도형 목록. **앞에서부터 그리고, 뒤의 도형이 앞에 온다** |

## 2. 좌표 규칙

- 단위는 도트. 도트 (x, y)는 [x, x+1) × [y, y+1) 정사각형이고 중심은 (x+0.5, y+0.5). y는 아래로 증가.
- 도형이 도트 면적의 절반 이상을 덮으면 그 도트를 차지한다 (4×4 서브샘플).
- 좌우 대칭이 필요하면: 짝수 폭은 중심을 정수(예: `cx: 24`), 홀수 폭은 .5(예: `cx: 24.5`)에 둔다.
- 격자 밖으로 나간 부분은 잘린다. 외곽선 1도트가 들어갈 여백(최소 1–2도트)을 남긴다.

## 3. 도형 종류

| type | 필드 | 기본 form | 용도 |
|---|---|---|---|
| `circle` | `cx, cy, r` | sphere | 공, 머리, 열매 |
| `ellipse` | `cx, cy, rx, ry`, `rot`(도) | sphere | 몸통, 잎, 그림자 |
| `rect` | `x, y, w, h`, `r`(모서리 반경) | flat | 상자, 벽, 띠 |
| `polygon` | `points: [[x,y],...]`, `holes: [[[x,y],...], ...]` | dome | 자유 실루엣 (슬라임, 산, 칼날, 모자). `holes`로 구멍(투구 얼굴창, 고리) |
| `capsule` | `x1, y1, x2, y2, w` | cylinder | 팔다리, 줄기, 손잡이, 굵은 선 |
| `line` | `x1,y1,x2,y2` 또는 `points` | — | 1도트 선 (입, 금, 털). 브레젠험으로 그려 L자 없음 |
| `pixels` | `x, y, rows, legend` | — | 도트 직접 찍기 (눈, 반짝임, 문양) |

`line`은 `color`(팔레트 이름) 또는 `material` + `tone`(기본 -3, 램프 기준 오프셋)으로 색을 정한다.

`pixels` 예:
```json
{"type": "pixels", "x": 17, "y": 27,
 "rows": ["#.....#",
          "#.....#"],
 "legend": {"#": "black", "o": "white"}}
```
`.`과 공백은 비움. legend에 없는 글자는 그 자체를 색 이름으로 본다. `line`과 `pixels`는 정리(cleanup) 대상에서 보호되고 맨 마지막에 그려진다.

## 4. 공통 속성

### 색
- `material`: 팔레트 색 이름. 이 색이 기본톤(0)이 되고 명암은 그 색의 램프에서 고른다.
- `ramp`: 램프를 직접 지정 `["black","plum","red","orange","peach"]` (material이 그 안에 있어야 기본톤 위치가 정해짐).
- `color`: 명암 없이 한 색으로 칠함 (단, 넓으면 점묘는 적용됨). 단색 아이콘·로고 같은 면.
- `tone`: 고정 톤 오프셋 (-2…+2). 조명 무시.

### 재질 색과 색 변형
팔레트 16색 대신 재질마다 자기 색을 쓰고 싶을 때 켠다. 적지 않으면 지금까지처럼 고정 팔레트만 쓴다. 견본: `examples/traveler.json`

```json
"style": "costume",
"materials": {
  "cloak": "#a92a35",
  "trim": {"mid": "#d09a3e", "opposite": "cloak"},
  "skin": ["#a8765e", "#cf9a78", "#f2c79c", "#fbe0c0", "#fff4e4"]
},
"colorings": {
  "white": {"cloak": "#bcb5c9"},
  "black": {"cloak": "#2b2733", "trim": "#cfc8d8"}
}
```

- `materials`의 이름은 도형의 `material`과 `color`, `legend`에 쓴다. `material`에 쓰면 그 재질의 다섯 톤으로 칠한다.
  한 톤만 콕 집을 때는 `cloak-2`, `cloak-1`, `cloak`, `cloak+1`, `cloak+2`로 쓴다. 팔레트 색 이름과 같은 이름은 쓸 수 없다.
- 값은 셋 중 하나다. 중간색 하나(`"#a92a35"`, 나머지 네 톤은 자동), 어두운 것부터 다섯 색, 또는 `{"mid": …, "opposite": …}`.
- `opposite`: 테두리처럼 옷과 갈라져야 하는 재질에 옷의 이름을 적는다. 두 중간색의 명도 차이가 .22보다 작으면 테두리를 반대 명도로 옮기고
  리포트의 `moved_trims`에 적는다. 다섯 색을 직접 적은 재질은 옮기지 않는다.
- `colorings`: 변형마다 바꿀 재질만 적는다. 그림은 한 번만 그리고 램프만 갈아 끼우므로 도트마다 톤이 똑같다.
- 추가 출력: `이름_<변형>.png`(확대본, 미리보기 포함), 나란히 붙인 `이름_colorings.png`, 램프가 모두 든 `이름_palette.json`.
  `lint`와 `dump`에는 이 파일을 `--palette`로 준다.
- `"style": "costume"`: 다섯 톤을 조명만으로 다 쓰고, 디더와 점묘를 끄고, 밝은 면에 닿은 외곽선을 한 톤 밝게 한다. `default`와 섞어 써도 된다.
- 램프만 미리 보기: `python3 scripts/dot.py ramps --from "#a92a35" "#bcb5c9" --out ramps.png`

어떤 중간색을 고르고 톤을 어디에 놓을지는 [`coloring.md`](coloring.md)에 있다.

### 금속, 겹친 조각, 먼 부위
빛만으로는 나오지 않는 세 가지 채색 규칙이다. 적은 도형에만 작동하고, 고정 팔레트에서도 `materials`에서도 쓸 수 있다. 견본: `examples/eagle.json`

| 속성 | 하는 일 |
|---|---|
| `"surface": "metal"` | 밝음 → 중간 → 어두움 다음에 가장자리에서 다시 밝아진다. 도형에 적거나 `materials`의 재질에 적는다 (`{"mid": "#7f92cf", "surface": "metal"}`). 도형에 적은 값이 우선한다 (`"cloth"`로 끌 수 있다) |
| `"piece": true` | 깃털, 비늘, 머리 가닥, 옷 조각처럼 겹친 조각. **같은 `group`에 넣고 조각마다** 적는다. 사이에 선을 긋지 않고 아래 조각에 그늘을 드리운다. 그늘은 뿌리가 두껍고 끝으로 갈수록 사라진다 |
| `"root": [x, y]` | 조각이 붙은 자리. 적지 않으면 다른 도형에 덮인 부분의 한가운데로 본다. 그늘이 엉뚱한 곳에서 두꺼우면 적는다 |
| `"far": true` | 몸 뒤쪽의 날개, 팔, 다리. 톤을 한 칸 내리고 기본톤보다 밝은 톤을 쓰지 않는다. 숫자로도 적는다: `1` 한 겹 뒤(가장 밝은 톤만 뺀다), `2`는 `true`와 같다, `3` 그 뒤의 안감 |

- 금속 띠는 둥근 form(`cylinder`, `sphere`, `dome`)이고 폭이 5도트 이상일 때만 나온다. `flat`이나 더 가는 도형은 평소처럼 칠한다. 금속에는 `shiny`가 필요 없다.
- 폭이 14도트보다 가는 조각은 길이 방향으로 반을 갈라 한쪽은 밝게, 반대쪽은 그늘로 칠한다. 더 큰 조각은 도형의 form을 따른다.
- 리스트에서 나중에 온 조각이 위다. 깃털과 비늘은 끝에서 뿌리 쪽으로, 아래에 깔리는 것부터 적는다.
- 세 규칙으로 정한 톤에는 디더와 점묘를 넣지 않는다. 팔레트의 검정은 쓰지 않는다. 검은 띠가 외곽선과 붙어 모양을 먹기 때문이다.

### form (입체감 = 법선을 만드는 방법)
| form | 모양 | 어울리는 것 |
|---|---|---|
| `sphere` | 타원 기준 구 | 공, 머리, 과일, 물방울 |
| `dome` | 가장자리에서 둥글게 솟음 (외곽선까지 거리로 계산) | 다각형 덩어리, 슬라임, 언덕, 모자 |
| `cylinder` | 세로 기둥 (`"axis": "h"`면 가로). capsule은 축 방향 | 팔다리, 병목, 통나무, 띠 |
| `flat` | 평면. `"tilt": [tx, ty]`로 면 방향 (예: 윗면 `[0,-0.8]`, 오른쪽 면 `[0.8,0]`) | 상자 면, 벽, 바닥, 판 |
| `gradient` | 조명 대신 선형 값 `"gradient": {"axis": "y", "from": 0.35, "to": 0.75}` (0–1) | 하늘, 물, 노을 |

### 역할·관계
- `role`: `sprite`(기본) | `background`(외곽선·실루엣 제외) | `shadow`(바닥 그림자: 투명 위엔 가장 어두운 색, 배경 위엔 한 톤 어둡게)
- `group`: 같은 group의 도형은 한 물체 — 내부선 없음, 정리도 한 덩어리로 판단.
- `outline: false` 이 도형은 바깥 외곽선에서 제외. `line: false` 이 도형 둘레에 내부선 안 그림 (예: 병 속 액체).
- `cast: false` 이 도형이 뒤 도형에 그림자를 드리우지 않음.
  그림자 규칙: 리스트에서 **나중에 오는(앞에 있는) 다른 group 도형**이, 그보다 먼저 그린 도형 위에 빛 반대쪽(오른쪽 아래)으로
  2도트까지 그림자를 드리운다 (밝기 ×0.6). 투구 안의 얼굴처럼 "앞에 그리지만 실제로는 움푹 들어간" 부위는 `cast: false`.
  `light`는 그림자 곱하기 전에 더해진다.

### 명암 조절
- `contrast`: 기본 1.0. 0.6–0.8이면 밝은톤·그림자 띠가 좁아지고 기본색 면이 넓어진다 (큰 둥근 몸통, 과일). 1.2–1.5면 더 극적.
- `shiny`: 0–1. 반사 하이라이트(+2톤) 세기. 금속·유리·젖은 표면 0.6–1.0, 천·나무 0. 48도트 이하에선 `pixels` 하이라이트 권장.
- `light`: 밝기 보정 (-0.3 … +0.3). 너무 어두운/밝은 부위 미세 조정.
- `bevel`: dome의 둥근 테두리 폭(도트). 작게 하면 가운데가 평평한 판, 크게 하면 둥근 언덕.
- `texture`: `auto`(기본: 평평한 넓은 면만 점묘, 48도트 이상 그림) | `stipple`(항상) | `none`
  점묘가 어울리는 것: 돌, 흙, 거친 천, 나무껍질, 풀밭. 매끈해야 하는 것(피부, 금속, 유리, 비단 망토)은 `none`.
- `dither: false`, `dither_mode`(`checker`/`bayer2`/`bayer4`/`bayer8`), `dither_width`(경계 양쪽 도트 수, 기본 1.5)

## 5. 레시피

**과일·아이템 아이콘(32도트)** — 몸통 polygon `form: sphere` + `contrast` 0.7 → 꼭지 capsule(brown, w=2) → 잎 polygon(green, 다른 group, 작으면 자동 평면) → 잎맥 `line`(forest) → 3–4도트 `pixels` 하이라이트(peach/white). 바닥 그림자 없음. 32도트에선 디더가 자동으로 꺼진다.

**동그란 생물(슬라임·젤리)** — dome 다각형 1개 + `shiny` 0.8–1.0 + `pixels` 눈 + 바닥 shadow. `examples/slime.json`

**병·물약** — glass(circle + 목 rect, cyan, shiny 1.0, 같은 group) → 액체 polygon(`line:false`, 다른 group) → 코르크 rect(brown, cylinder). `examples/potion.json`

**버섯** — 줄기 capsule(peach) → 갓 polygon dome(red, shiny 0.4) → 흰 점 circle들(`line:false`, 작으면 자동 평면). `examples/mushroom.json`

**상자·건물** — 앞면 rect `flat` + 약한 `tilt`, 뚜껑 polygon `cylinder axis:h`, 금속 띠 rect `cylinder` + `shiny`. `examples/chest.json`

**풍경** — 하늘 rect `gradient`(+ `dither_mode: bayer4`, `dither_width: 6`) → 해·달 `flat` → 먼 산(forest, dome) → 가까운 땅(green, flat: 자동 점묘). 모두 `role: background`. 도형끼리 1도트 이상 겹치게 둔다. `examples/hills.json`

**캐릭터(48–64도트)** — `examples/knight.json`. 그리는 순서: 망토 → 뒤쪽 팔·다리 → 몸통 → 머리 → 앞쪽 팔·무기. 머리는 크게(2–3등신). 
머리 circle(peach) / 머리카락 polygon dome(다른 group, 머리보다 뒤에 오면 머리가 앞에 그려지므로 **머리카락을 머리 다음에**) / 몸통 rect r=2 또는 polygon / 팔다리 capsule w=3–4 / 눈 `pixels` 1×2 또는 2×2.

**칼·무기** — 칼날 polygon(steel, `form: cylinder`, shiny 1.0 → 칼날을 따라 반사 줄이 생김) / 가드 rect(yellow, shiny) / 손잡이 capsule(brown). 손잡이를 가드보다 **먼저** 그려야 가드 아래에 홈이 안 생긴다. 칼날이 5도트보다 좁으면 평면 처리되므로 반사는 `line`(white)으로 직접 긋는다. DB16 `steel` 램프는 black > charcoal > steel > white로 고정돼 있다.

**망토·큰 천(인물 뒤)** — polygon `form: flat`(+ 필요하면 `contrast` 0.8). dome은 보이는 가장자리가 전부 바깥을 향해 거의 다 그림자 톤이 된다. 주름은 `line`(material과 같은 재질, tone -1) 2–3개, 외곽선에서 2도트 이상 떨어뜨린다. 매끈한 천이면 `texture: none`. `examples/knight.json` 참고.

**나무** — 줄기 capsule(brown) → 잎 덩어리 circle 3–5개 같은 group(green, sphere). 위·왼쪽 덩어리를 크게.

## 6. 흔한 실수

- 도형 사이 1–2도트 틈 → 투명 구멍/잡점. 도형을 1도트 이상 겹치게.
- 머리카락처럼 "위에 얹히는" 것을 먼저 그림 → 뒤로 숨는다. 순서 = 앞뒤.
- 모든 것을 `shiny`로 → 반사점이 여기저기 생겨 산만해진다. 주인공 재질 1–2개만.
- 작은 그림(32도트)에 디테일 과다 → 판독 불가. 실루엣 + 눈 + 하이라이트 1개면 충분.
- 같은 물체인데 group을 안 맞춤 → 물체 내부에 선이 생긴다.
- 색 이름 오타 → 에러 메시지에 사용 가능한 이름 목록이 나온다.
- `pixels` 눈을 다른 부품 경계 바로 옆에 둠 → 내부선과 붙어 안 보인다. 경계에서 1도트 이상 띄운다.
- 디자인 확인을 확대 미리보기로만 함 → `dot.py dump`로 좌표를 읽고, 미리보기 하단 1배 썸네일로 판독성을 본다.
