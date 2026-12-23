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

## 설치

### Claude Code

```bash
git clone https://github.com/zaffre001/pixel-dot-art.git
cd pixel-dot-art
./install.sh --claude      # ~/.claude/skills/pixel-dot-art 에 심볼릭 링크
```

`--copy`를 붙이면 링크 대신 복사합니다. 저장소 안에서 Claude Code를 열면 `.claude/skills/`로 설치 없이 바로 쓸 수 있습니다.

**Claude.ai / Claude 데스크톱 앱**: [Releases](https://github.com/zaffre001/pixel-dot-art/releases)에서 `pixel-dot-art.skill`을 받아
설정 → 기능(Capabilities) → 스킬에서 업로드합니다.

### OpenAI Codex

```bash
git clone https://github.com/zaffre001/pixel-dot-art.git
cd pixel-dot-art
./install.sh --codex       # ~/.agents/skills/pixel-dot-art 에 심볼릭 링크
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
색칠 노하우(핵심 문장과 DO / DON'T)는 [`references/coloring.md`](skills/pixel-dot-art/references/coloring.md),
디더링 조사는 [`references/dithering.md`](skills/pixel-dot-art/references/dithering.md)에 있습니다.

### 색 변형

장면에 `colorings`를 적으면 같은 그림에 램프만 바꾼 색 변형을 뽑습니다 (`examples/traveler.json`).

```bash
python3 scripts/dot.py render examples/traveler.json --out out/
```

![같은 톤에 빨강, 흰색, 검정, 남색 램프를 입힌 네 벌](skills/pixel-dot-art/references/coloring/recolor.png)

## 저장소 구조

```text
skills/pixel-dot-art/     스킬 본체 (SKILL.md, scripts/, references/, palettes/, styles/, examples/)
  agents/openai.yaml      Codex UI 메타데이터 (Claude Code는 무시)
.claude/skills/           → skills/ 심볼릭 링크 (Claude Code가 저장소 안에서 자동 인식)
.agents/skills/           → skills/ 심볼릭 링크 (Codex가 저장소 안에서 자동 인식)
docs/                     GitHub Pages 사이트 (tools/build_site.py로 예시 이미지 재생성)
install.sh                ~/.claude/skills, ~/.agents/skills 에 설치
```

## 라이선스

[MIT](LICENSE). 요청할 때 쓰는 고정 팔레트는 각 작가의 공개 팔레트입니다 —
DawnBringer 16 (DawnBringer), PICO-8 (Lexaloffle), Sweetie 16 (GrafxKid), Endesga 16 (Endesga).
