# pixel-dot-art

**한국어** | [English](README.en.md)

**프롬프트 한 줄로 도트 그림(픽셀아트)을 만드는 에이전트 스킬** — Claude Code와 OpenAI Codex에서 같은 폴더 그대로 동작합니다.

![대장간 안: 모루 앞에서 망치를 치켜든 붉은 수염의 대장장이, 불이 타는 벽돌 화덕, 물통과 작업대](assets/forge.png)

화가가 모델을 세워 놓고 그리듯이, 에이전트가 먼저 **three.js로 입체 모형을 만들어** 자세와 형태를 확인합니다.
그 모형을 보며 파이썬 스크립트로 재질을 고르고 얼굴과 작은 것을 찍으면, 엔진이 **재질마다 다섯 톤으로 나누어** 도트로 그립니다.

![왼쪽부터: 찰흙으로 본 대장장이 모형, 자세를 확인하는 검은 그림자, 그것을 보고 그린 도트](assets/model.png)

아래는 같은 대장간에서 시간대만 바꾼 것입니다. 톤은 거의 그대로 두고 색의 램프만 갈아 끼웁니다. 밤에는 화덕과 등불이 방을 비춥니다.

![같은 그림의 해 지기 전](assets/forge_golden.png)

![같은 대장간의 밤: 푸른 어둠 속에 화덕과 매달린 등불이 켜져 있다](assets/forge_night.png)

![대장장이, 물약, 버섯, 기사, 슬라임, 사과, 보물상자](assets/things.png)

| 규칙 | 내용 |
|---|---|
| 모형 먼저 | 사람·동물·방은 입체로 만들어 보고 그립니다. 검은 그림자만으로 무슨 일인지 읽힐 때까지 색으로 넘어가지 않습니다 |
| 그림자 먼저 | 그늘을 하나로 이어진 큰 모양으로 놓고, 밝은 톤은 남은 자리에만 놓습니다. 겹친 조각은 선이 아니라 그늘로 가릅니다 |
| 다섯 톤 | 재질마다 중간색 하나만 정하면 나머지 네 톤이 명도 간격과 색상 규칙에서 나옵니다 |
| 재질은 띠의 순서 | 천은 한 칸씩 어두워지고, 금속은 어두워졌다가 다시 밝아지고, 머리카락은 앞 가닥일수록 밝습니다 |
| 질감 | 벽돌·널빤지·기와처럼 그 물건의 조각 단위로 낡습니다. 둥근 얼룩은 없습니다 |
| 층 | 하늘 → 먼 곳 → 중간 → 활동하는 곳 → 바로 앞. 멀수록 밝은 톤이 빠지고 단순해집니다 |
| 고정 격자 | 한 그림 안에서 도트 크기가 섞이지 않습니다 |
| 정리 | 뜻 없는 외톨이 점(먼지)을 지우고 0개인지 확인합니다. 못·반사·눈처럼 이름 있는 점은 손으로 찍어 남깁니다 |

색칠의 첫 번째 규칙은 [색칠하기 노하우](skills/pixel-dot-art/references/coloring.md)입니다. 층, 그림자, 질감 같은 나머지 원리는 [Pixelcore](https://github.com/xikhar/pixelcore)(MIT)에서 증류했습니다.
16색 고정 팔레트·디더링·PICO-8 게임풍도 고를 수 있습니다.

이미지 생성 모델이나 외부 API가 필요 없습니다. **Python 3.8+ 표준 라이브러리**로 동작하고, 모형을 만드는 단계에서만
**Chrome·Chromium·Edge 중 하나**를 창 없이 엽니다. three.js는 들어 있어서 Node.js나 추가 설치가 필요 없습니다.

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
python3 scripts/dot.py model examples/things.js --view knight --out out/   # 모형 한 장면 보기: 찰흙과 검은 그림자 (Chrome 필요)
python3 scripts/dot.py model my.js --out out/ --viewer                     # 내 모형 읽기 → my.ref, 돌려 볼 수 있는 HTML도 함께
python3 scripts/dot.py paint examples/forge.py --out out/                 # 기준 그림 (320×180)
python3 scripts/dot.py paint examples/forge.py draw golden --out out/     # 같은 그림, 해 지기 전
python3 scripts/dot.py paint examples/forge.py draw night --out out/      # 같은 대장간, 불 켜진 밤
python3 scripts/dot.py paint examples/forge.py draw day blow --out out/   # 같은 대장간, 내리치는 순간
python3 scripts/dot.py paint examples/things.py --out out/                 # 대장장이·기사·슬라임·사과·물약·버섯·상자
python3 scripts/dot.py render examples/classic/slime.json --out out/       # 16색 방식: 장면 JSON → 도트 그림
python3 scripts/dot.py pixelize photo.png --size 64 --outline --out out/   # 이미지 → 도트
python3 scripts/dot.py dump out/apple.png                                  # 좌표가 붙은 텍스트 맵
```

예 — 모형 `mug.js`와 그림 `mug.py`:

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

모형 없이 평평한 모양만으로 그릴 수도 있습니다 ([`lit-style.md`](skills/pixel-dot-art/references/lit-style.md) 3장).

- 색칠하는 규칙: [`references/coloring.md`](skills/pixel-dot-art/references/coloring.md)
- 모형 만드는 법: [`references/model.md`](skills/pixel-dot-art/references/model.md)
- 의상과 구도 짜기: [`references/design.md`](skills/pixel-dot-art/references/design.md)
- 화풍 안내와 함수: [`references/lit-style.md`](skills/pixel-dot-art/references/lit-style.md)
- 16색·레트로·PICO-8 방식과 이미지 변환: [`references/classic-style.md`](skills/pixel-dot-art/references/classic-style.md),
  장면 JSON 형식 [`scene-format.md`](skills/pixel-dot-art/references/scene-format.md), 디더링 조사 [`dithering.md`](skills/pixel-dot-art/references/dithering.md)

## 저장소 구조

```text
skills/pixel-dot-art/     스킬 본체 (SKILL.md, scripts/, references/, palettes/, styles/, examples/)
  scripts/model/          모형 도구 (부피·천·인체·카메라)와 three.js
  examples/*.js, *.ref    견본의 모형과, 거기서 읽어 둔 값 (Chrome 없이 paint하기 위한 것)
  agents/openai.yaml      Codex UI 메타데이터 (Claude Code는 무시)
.claude/skills/           → skills/ 심볼릭 링크 (Claude Code가 저장소 안에서 자동 인식)
.agents/skills/           → skills/ 심볼릭 링크 (Codex가 저장소 안에서 자동 인식)
assets/                   README 그림 (tools/build_gallery.py로 재생성)
install.sh                ~/.claude/skills, ~/.agents/skills 에 설치
```

## 라이선스

[MIT](LICENSE). 화풍의 원리는 Pixelcore(MIT, © 2026 Shikhar)에서 증류했고 코드는 새로 썼습니다.
[three.js](https://github.com/mrdoob/three.js)(MIT, © 2010-2024 three.js authors)가 `scripts/model/vendor/`에 원본 그대로 들어 있습니다. 팔레트는 각 작가의 공개 팔레트입니다 —
DawnBringer 16 (DawnBringer), PICO-8 (Lexaloffle), Sweetie 16 (GrafxKid), Endesga 16 (Endesga).
