---
name: dot-costume
description: 게임 캐릭터의 의상을 기획하고 직접 그리는 스킬. 의상을 three.js 3D 모델로 먼저 디자인하고, 그 결과를 캐릭터의 원본 도트 바디 위에 1도트 단위로 입힌다. 얼굴·손·다리는 원본 도트를 그대로 둔다. 착용 시안, 색 변형, 부위별 레이어, 정면·옆·뒤 구조도, 돌려 볼 수 있는 3D 시안 페이지를 만든다. "의상 디자인해줘", "코스튬 기획", "아바타 만들어줘", "이 캐릭터에 드레스 입혀줘", "던파 의상공모전 시안", "의상 시안 보여줘", "스킨 디자인" 같은 요청이면 스킬 이름을 말하지 않아도 이 스킬을 쓴다. Also use for English requests to design, plan or draw a costume, outfit, skin or avatar for a pixel-art game character.
---

# 도트 의상 기획 (Dot Costume)

의상을 **3D로 디자인하고 도트로 입힌다.** 평면 도형을 바디 위에 바로 그리면 챙, 허리띠, 치맛단의 투시가 어긋난다.
옷을 몸을 감싸는 입체로 만들면 어느 쪽에서 봐도 맞는다.

필요한 것: 옆 폴더의 `pixel-dot-art` 스킬, Python 3.8+, Node.js 18+, Chrome과 Playwright.
three.js가 없으면 처음 한 번 `~/.dot-costume/node`에 설치한다. 다른 곳에 있으면 `DOT_THREE`, `DOT_PLAYWRIGHT`, `DOT_CHROME`으로 알려 준다.

`SKILL_DIR`은 이 파일이 있는 폴더다. 결과물은 사용자의 작업 폴더에 둔다.

## 지킬 것

1. **3D 모델보다 캐릭터의 바디 윤곽이 먼저다.** 인형과 바디가 다르면 인형과 옷을 바디에 맞춘다. 붙는 옷은 `costume.json`의 `snug`에 적는다.
2. **원본 바디를 지운 채 보여 주지 않는다.** 3D 인형은 옷 뒤를 가리는 데만 쓴다. 얼굴, 귀, 손, 다리, 발은 게임의 도트다.
3. **스타킹과 신발은 새로 그리지 않고 원본 다리의 색만 바꾼다.** (`costume.json`의 `dye`)
4. **색은 `../pixel-dot-art/references/coloring.md`를 따른다.** 재질마다 중간색 하나만 고르고 다섯 톤은 스크립트가 만든다.
5. **게임의 바디 그림과 공모전 시트는 저장소에 넣거나 공개하지 않는다.** `~/.dot-costume/bodies`에만 둔다. 공개할 예시는 `mannequin` 바디로 만든다.
6. 던파 의상공모전은 AI로 만든 작품을 받지 않는다. 출품하려는 사용자에게 먼저 알린다.

## 순서

### 1. 바디 준비

```bash
python3 SKILL_DIR/scripts/costume.py bodies
python3 SKILL_DIR/scripts/costume.py grid mage_f --out grid.png
```

- 그림이 없는 바디는 목록에 나온 공모전 글에서 1280×975 시트를 받아 `costume.py body 이름 --from sheet.png`로 되살린다.
- `3D figure`가 없는 바디는 자세를 3D로 적어야 한다. `costume.py fit 이름`이 그림에서 굵기를 재어 첫 값을 만든다. [`references/figure.md`](references/figure.md)를 읽는다.
- 바디는 반쯤 돌아서 있어 앞 허벅지가 뒤 허벅지를, 몸통이 뒤쪽 팔을 가린다. 보이는 폭을 굵기로 읽지 않는다. 사타구니와 팔의 경계는 바디의 `groin`과 `inner`에 있고, `costume.py match 이름`의 노란 곳이 어긋난 곳이다.

### 2. 기획

그리기 전에 한 문단으로 정한다: 콘셉트, **실루엣을 이끄는 부위 하나**, 재질 4~6개와 중간색, 색 변형 2~3개.
공모전 수상작을 재 보니 주색 : 보조색 : 강조색이 67 : 22 : 11이고 옷의 폭은 몸의 약 2배였다. 출발점으로 삼되 규칙은 아니다.

### 3. 모델

폴더 하나에 `costume.json`(재질, 색 변형, 부위 설명)과 `costume.js`(3D 옷)를 만든다.
[`references/model.md`](references/model.md)의 핵심 문장 8개와 DO / DON'T를 읽고 견본에서 시작한다: `examples/plain_fit/`(어느 바디에나 맞는 붙는 옷. 새 의상은 이것을 복사한다), `examples/spring_walk/`(짧다. 후드 티, 반바지, 모자),
`examples/midnight_tea_party/`(드레스. 겹치마, 레이스, 날개, 손에 든 양산).

### 4. 입히기

```bash
python3 SKILL_DIR/scripts/costume.py draw my_costume/ --out out/
```

`이름.png`(1배), `이름@8x.png`, `이름_look2.png`…(색 변형), `이름_부위.png`(부위별 레이어), `이름_front.png`·`_side`·`_back`(구조도),
`이름.html`(돌려 볼 수 있는 시안 페이지, 파일 하나), `이름_report.json`(검사 숫자)이 나온다. 영어 페이지는 `--lang en`.

### 5. 직접 보고 고친다

`@8x.png`를 이미지로 열어 본다. 숫자는 그다음이다. 윤곽은 `python3 SKILL_DIR/scripts/black.py out/이름.png 바디`로 본다. 바디 밖으로 나간 자리, 검게 채운 그림, 초록 배경에 놓은 그림을 나란히 그리고 깎인 도트, 덩어리, 틈을 센다.

- 얼굴이 보이는가? 앞머리와 옆머리가 눈을 가리지 않는가?
- 원본 바디와 나란히 놓았을 때 머리, 턱, 허리, 무릎, 발의 높이가 같은가?
- 팔, 허리, 다리의 윤곽이 원본과 같은가? `outside_body`의 `body_lost`가 0에 가까운가?
- 1배 크기에서 이끄는 부위가 한눈에 읽히는가?
- 진한 배경에 놓았을 때 목, 얼굴 옆, 손목에 배경이 비치지 않는가?
- `own_dots`의 손이 전부 원본인가? `stray_dots`가 0인가?

작은 무늬가 뭉개지면 3D에서 키우거나 `at: 'dot'`으로 1도트용 모양을 따로 만든다. 그래도 남는 곳은 손으로 찍어야 한다고 알린다.

처음 맡는 에이전트에게 한 벌을 통째로 맡길 때는 [`references/handoff.md`](references/handoff.md)를 준다. 순서와 통과 기준, 합격표가 한 문서에 있다.

## 결과 보고

착용 그림을 먼저 보여 주고, 콘셉트와 이끄는 부위, 색 변형, 손질이 더 필요한 곳을 짧게 알린다.
움직이는 시트가 필요하면 `dot-animation` 스킬로 이어 간다.
