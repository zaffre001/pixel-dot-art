# pixel-dot-art

**한국어** | [English](README.en.md)

**프롬프트 한 줄로 도트 그림(픽셀아트)을 만드는 에이전트 스킬** — Claude Code와 OpenAI Codex에서 같은 폴더 그대로 동작합니다.

![산기슭 대장간: 부러진 칼을 든 기사, 새 칼을 벼리는 대장장이, 칼끝이 머리에 박힌 채 따라온 슬라임](assets/forge.png)

에이전트가 짧은 파이썬 그림 스크립트를 쓰면, 엔진이 **빛과 그림자와 색을 계산해서** 도트로 찍습니다.
아래는 같은 대장간에서 빛의 시간대와 하늘색을 바꾼 것입니다. 밤에는 화덕 불을 키우고 등불을 켜고 별을 띄웠습니다.

![같은 그림의 해 지기 전](assets/forge_golden.png)

![같은 대장간의 밤: 화덕과 처마 밑 등불이 켜져 있다](assets/forge_night.png)

![기사, 대장장이, 물약, 버섯, 사과, 슬라임, 보물상자](assets/things.png)

| 규칙 | 내용 |
|---|---|
| 빛은 계산 | 해나 달 하나와 등불이 만드는 밝은 면·그늘·드리운 그림자를 형태에서 계산합니다. 손으로 칠한 명암이 없어 한 장면으로 묶입니다 |
| 고유색 하나 | 재질마다 중간 톤 하나만 정합니다. 밝은 면은 햇빛을, 그늘은 하늘빛을 받아 색이 만들어집니다 |
| 질감 | 벽돌·널빤지·기와처럼 그 물건의 조각 단위로 낡습니다. 둥근 얼룩은 없습니다 |
| 층 | 하늘 → 먼 곳 → 중간 → 활동하는 곳 → 바로 앞. 멀수록 옅고 단순해집니다 |
| 적은 색 | 빛이 실제로 만든 색만 추려 거기에 맞춥니다 (단일 그림 5–30색, 장면 24–96색) |
| 고정 격자 | 한 그림 안에서 도트 크기가 섞이지 않습니다 |
| 정리 | 뜻 없는 외톨이 점(먼지)을 지우고 0개인지 확인합니다. 못·반사·눈처럼 이름 있는 점은 손으로 찍어 남깁니다 |

화풍의 원리는 [Pixelcore](https://github.com/xikhar/pixelcore)(MIT)에서 증류했고, 색은 제임스 거니의 『컬러 앤 라이트』와 Pixelcore를 따랐습니다.
16색 고정 팔레트·디더링·PICO-8 게임풍도 고를 수 있습니다.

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
해 질 녘 숲속 오두막을 320×180 배경으로.
PICO-8 느낌으로 16×16 고양이 캐릭터.
이 이미지를 64도트 도트 그림으로 바꿔줘 (첨부: photo.png)
```

Codex에서는 `$pixel-dot-art 슬라임 몬스터 그려줘`처럼 직접 부를 수도 있습니다.

결과물:

| 파일 | 내용 |
|---|---|
| `이름.png` | 1배 원본 — 게임 엔진에 넣는 파일 |
| `이름@8x.png` | 기준해상도로 정수배 확대 (흐림 없음) |
| `이름_preview.png` | 도트 격자 + 사용한 색 + 1배·2배 썸네일 (검수용) |
| `이름_report.json` | 쓴 색, 뜻 없는 외톨이 점 수(`orphan_dots`, 0이어야 통과), 외딴 점 비율(`lone_share`) |

## 스크립트 직접 쓰기

에이전트 없이도 쓸 수 있습니다.

```bash
cd skills/pixel-dot-art
python3 scripts/dot.py paint examples/forge.py --out out/                 # 기준 그림 (320×180)
python3 scripts/dot.py paint examples/forge.py draw golden --out out/     # 같은 그림, 해 지기 전
python3 scripts/dot.py paint examples/forge.py draw night --out out/      # 같은 대장간, 불 켜진 밤
python3 scripts/dot.py paint examples/things.py --out out/                 # 기사·대장장이·슬라임·사과·물약·버섯·상자
python3 scripts/dot.py render examples/classic/slime.json --out out/       # 16색 방식: 장면 JSON → 도트 그림
python3 scripts/dot.py pixelize photo.png --size 64 --outline --out out/   # 이미지 → 도트
python3 scripts/dot.py dump out/apple.png                                  # 좌표가 붙은 텍스트 맵
```

그림 스크립트 예:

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

- 화풍 안내와 함수: [`references/lit-style.md`](skills/pixel-dot-art/references/lit-style.md)
- 16색·레트로·PICO-8 방식과 이미지 변환: [`references/classic-style.md`](skills/pixel-dot-art/references/classic-style.md),
  장면 JSON 형식 [`scene-format.md`](skills/pixel-dot-art/references/scene-format.md), 디더링 조사 [`dithering.md`](skills/pixel-dot-art/references/dithering.md)

## 저장소 구조

```text
skills/pixel-dot-art/     스킬 본체 (SKILL.md, scripts/, references/, palettes/, styles/, examples/)
  agents/openai.yaml      Codex UI 메타데이터 (Claude Code는 무시)
.claude/skills/           → skills/ 심볼릭 링크 (Claude Code가 저장소 안에서 자동 인식)
.agents/skills/           → skills/ 심볼릭 링크 (Codex가 저장소 안에서 자동 인식)
assets/                   README 그림 (tools/build_gallery.py로 재생성)
install.sh                ~/.claude/skills, ~/.agents/skills 에 설치
```

## 라이선스

[MIT](LICENSE). 화풍의 원리는 Pixelcore(MIT, © 2026 Shikhar)에서 증류했고 코드는 새로 썼습니다. 팔레트는 각 작가의 공개 팔레트입니다 —
DawnBringer 16 (DawnBringer), PICO-8 (Lexaloffle), Sweetie 16 (GrafxKid), Endesga 16 (Endesga).
