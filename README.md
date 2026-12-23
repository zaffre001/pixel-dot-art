# pixel-dot-art

**한국어** | [English](README.en.md)

**프롬프트 한 줄로 도트 그림(픽셀아트)을 만드는 에이전트 스킬** — Claude Code와 OpenAI Codex에서 같은 폴더 그대로 동작합니다.

![예시: 기사, 슬라임, 보물상자, 사과](docs/assets/readme_gallery.png)

> 사이트(사용법·예시): **https://zaffre001.github.io/pixel-dot-art/**

에이전트가 그림을 도형 장면(JSON)으로 설계하면, 파이썬 스크립트가 화풍 규칙을 기계적으로 강제합니다.

| 규칙 | 내용 |
|---|---|
| 고정 화풍 | 좌상단 광원, 5톤 명암, 재질의 어두운 톤으로 두른 외곽선, 반사광 — 몇 장을 그려도 한 게임의 그림처럼 보입니다 |
| 고정 격자 | `격자 = 기준해상도 ÷ 도트 크기` (예: 512px ÷ 8 = 64×64). 한 그림 안에서 도트 크기가 섞이지 않습니다 |
| 색 수 제한 없음 | 재질마다 중간색 하나만 고르면 나머지 네 톤을 만듭니다. 규칙은 [색칠하기 노하우](skills/pixel-dot-art/references/coloring.md)를 따릅니다 |
| 재질별 채색 | 천의 주름, 금속의 띠, 겹친 깃털과 비늘, 먼 팔다리를 도형에 적으면 톤을 놓는 순서가 달라집니다 |
| 깨끗한 톤 경계 | 디더와 점묘를 쓰지 않습니다. 16색, 디더링, 레트로는 요청할 때만 (`--style classic`, `--style retro`) |
| 정리 | 고립(데드) 픽셀, 코너에 끼인 픽셀, L자 꺾임을 지우고 린트로 0개를 확인합니다 |

이미지 생성 모델이나 외부 API가 필요 없습니다. **Python 3.8+ 표준 라이브러리만** 씁니다.

이 그림 스킬 위에서 움직이는 스킬이 두 개 더 있습니다.

| 스킬 | 하는 일 |
|---|---|
| [`dot-costume`](skills/dot-costume/SKILL.md) | 의상을 three.js 3D 모델로 디자인해 캐릭터의 원본 도트 바디에 입힙니다. 색 변형, 부위별 레이어, 구조도, 돌려 보는 3D 시안까지 |
| [`dot-animation`](skills/dot-animation/SKILL.md) | 그 의상을 입은 캐릭터의 애니메이션 시트를 만듭니다. 걷기와 대기, 러프에서 완성, 엔진용 JSON과 GIF까지 |

## 설치

### Claude Code

```bash
git clone https://github.com/zaffre001/pixel-dot-art.git
cd pixel-dot-art
./install.sh --claude      # ~/.claude/skills 에 세 스킬을 심볼릭 링크
```

`--copy`를 붙이면 링크 대신 복사하고, `./install.sh pixel-dot-art`처럼 이름을 적으면 그 스킬만 설치합니다. 저장소 안에서 Claude Code를 열면 `.claude/skills/`로 설치 없이 바로 쓸 수 있습니다.

**Claude.ai / Claude 데스크톱 앱**: [Releases](https://github.com/zaffre001/pixel-dot-art/releases)에서 `pixel-dot-art.skill`을 받아
설정 → 기능(Capabilities) → 스킬에서 업로드합니다.

### OpenAI Codex

```bash
git clone https://github.com/zaffre001/pixel-dot-art.git
cd pixel-dot-art
./install.sh --codex       # ~/.agents/skills 에 세 스킬을 심볼릭 링크
```

또는 Codex 안에서 내장 설치 스킬을 씁니다:

```text
$skill-installer install https://github.com/zaffre001/pixel-dot-art/tree/main/skills/pixel-dot-art
```

저장소 안에서 Codex를 열면 `.agents/skills/`로 설치 없이 바로 쓸 수 있습니다. 설치 후 Codex를 다시 시작하세요.

## 사용법

그냥 말로 요청하면 됩니다. 스킬 이름을 말하지 않아도 "도트", "픽셀아트", "스프라이트" 같은 말에 반응합니다.

```text
기사 캐릭터 도트 그려줘. 파란 갑옷에 빨간 망토, 칼 들고 서 있는 모습으로.
RPG 인벤토리에 넣을 빨간 사과 아이콘을 32×32 도트로.
맑은 날 언덕 풍경을 128×72로 — 구름과 해도 넣어서.
이 이미지를 64도트 도트 그림으로 바꿔줘 (첨부: photo.png)
```

Codex에서는 `$pixel-dot-art 슬라임 몬스터 그려줘`처럼 직접 부를 수도 있습니다.

결과물:

| 파일 | 내용 |
|---|---|
| `이름.png` | 1배 원본 — 게임 엔진에 넣는 파일 |
| `이름@8x.png` | 기준해상도로 정수배 확대 (흐림 없음) |
| `이름_preview.png` | 도트 격자 + 재질별 램프 + 1배·2배 썸네일 (검수용) |
| `이름_report.json` | 린트 결과 (`orphan_dots`, `stuck_dots`, `l_corners`가 모두 0이어야 통과) |
| `이름_palette.json` | 재질마다 다섯 톤 |

## 스크립트 직접 쓰기

에이전트 없이도 쓸 수 있습니다.

```bash
cd skills/pixel-dot-art
python3 scripts/dot.py render examples/slime.json --out out/      # 장면 JSON → 도트 그림
python3 scripts/dot.py pixelize photo.png --size 64 --outline --out out/   # 이미지 → 도트
python3 scripts/dot.py ramps                                       # 색 이름과 다섯 톤 보기
python3 scripts/dot.py lint sprite.png                             # 잡픽셀 검사
python3 scripts/dot.py dump out/slime.png                          # 좌표가 붙은 텍스트 맵
python3 scripts/dot.py dither-demo --out dither.png                # 디더 방식 비교
```

장면 JSON 예 (`examples/slime.json`):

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

형식 전체는 [`references/scene-format.md`](skills/pixel-dot-art/references/scene-format.md),
색칠하는 법은 아래 [노하우 문서](#노하우-문서),
디더링 조사는 [`references/dithering.md`](skills/pixel-dot-art/references/dithering.md)에 있습니다.

### 색 변형

장면에 `colorings`를 적으면 같은 그림에 램프만 바꾼 색 변형을 뽑습니다 (`examples/traveler.json`).

```bash
python3 scripts/dot.py render examples/traveler.json --out out/
```

![같은 톤에 빨강, 흰색, 검정, 남색 램프를 입힌 네 벌](skills/pixel-dot-art/references/coloring/recolor.png)

## 의상과 애니메이션

```text
이 캐릭터에게 입힐 고스로리 드레스를 디자인해줘. 색 변형도 세 가지 보여줘.
드레스 입은 캐릭터가 걷는 애니메이션 프레임을 만들어줘.
```

![마네킹에 입힌 드레스: 도트, 정면, 옆, 뒤](skills/dot-costume/examples/midnight_tea_party/plan.png)

옷은 몸을 감싸는 입체로 만들어 어느 방향에서도 투시가 맞습니다. 얼굴, 손, 다리는 바디에 그려진 도트를 그대로 둡니다.

![마네킹이 드레스를 입고 걷는 모습](skills/dot-animation/examples/walk.gif)

움직일 때 천과 머리카락은 3D로 다시 그리고, 몸의 도트는 한 도트 단위로 옮깁니다. 디딘 발이 땅과 함께 움직이는지 매번 검사합니다.

두 스킬에는 Node.js 18+, Chrome, Playwright가 더 필요합니다. three.js는 없으면 처음 한 번 `~/.dot-costume/node`에 설치합니다.

게임의 바디 그림은 저작권이 게임 회사에 있어 이 저장소에 없습니다. 예시는 직접 만든 마네킹 바디입니다.

## 노하우 문서

규칙마다 핵심 한 문장과 DO / DON'T가 있습니다. 게임 그림을 모작하며 재고, 스킬로 만들어 보며 고친 것입니다.

| 언제 | 문서 | 핵심 문장 | 측정값과 출처 |
|---|---|---|---|
| 칠하기 전에 윤곽을 잡을 때 | [실루엣](skills/pixel-dot-art/references/silhouette.md) | 10개 | [`silhouette-data.md`](skills/pixel-dot-art/references/silhouette-data.md) |
| 색을 고르고 톤을 놓을 때 | [색칠하기](skills/pixel-dot-art/references/coloring.md) | 11개 | [`coloring-data.md`](skills/pixel-dot-art/references/coloring-data.md) |
| 의상을 3D로 만들 때 | [의상 모델](skills/dot-costume/references/model.md) | 8개 | |
| 새 바디를 넣거나 돌린 얼굴을 만들 때 | [바디의 3D 자세](skills/dot-costume/references/figure.md) | 3개 | |
| 걷기, 대기, 공격을 만들 때 | [움직임](skills/dot-animation/references/motion.md) | 11개 | [`motion-data.md`](skills/dot-animation/references/motion-data.md) |

이 저장소를 처음 보는 에이전트에게 의상 한 벌과 대기 GIF를 통째로 맡길 때는 [작업 지시서](skills/dot-costume/references/handoff.md)를 줍니다. 순서, 통과 기준, 합격표, 다섯 벌의 설계가 들어 있습니다.

색은 어느 작업에서나 색칠하기 문서가 먼저입니다. 원본 그림은 저작권이 있어 싣지 않았고, 문서의 그림은 모두 새로 만든 예시입니다.

## 저장소 구조

```text
skills/pixel-dot-art/     스킬 본체 (SKILL.md, scripts/, references/, palettes/, styles/, examples/)
  agents/openai.yaml      Codex UI 메타데이터 (Claude Code는 무시)
skills/dot-costume/       의상 기획 스킬 (three/ 3D 엔진, bodies/ 바디의 관절과 자세, examples/)
skills/dot-animation/     애니메이션 시트 스킬 (dot-costume 위에서 동작)
.claude/skills/           → skills/ 심볼릭 링크 (Claude Code가 저장소 안에서 자동 인식)
.agents/skills/           → skills/ 심볼릭 링크 (Codex가 저장소 안에서 자동 인식)
docs/                     GitHub Pages 사이트 (tools/build_site.py로 예시 이미지 재생성)
install.sh                ~/.claude/skills, ~/.agents/skills 에 설치
```

## 라이선스

[MIT](LICENSE). 요청할 때 쓰는 고정 팔레트는 각 작가의 공개 팔레트입니다 —
DawnBringer 16 (DawnBringer), PICO-8 (Lexaloffle), Sweetie 16 (GrafxKid), Endesga 16 (Endesga).
