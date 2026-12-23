---
name: dot-animation
description: 도트 캐릭터의 애니메이션 프레임과 스프라이트 시트를 만드는 스킬. 걷기와 대기 동작을 바로 만들고, 자세를 한 도트 단위로 적어 다른 동작도 만든다. 옷과 머리카락은 three.js 3D 모델로 움직이고 얼굴·손·다리는 원본 도트를 옮겨 쓴다. 러프 프레임, 완성 프레임, 1배 시트, 엔진용 JSON(칸, 기준점, 시간), GIF, 발 미끄러짐 검사까지 만든다. "걷는 애니메이션 만들어줘", "스프라이트 시트", "애니메이션 프레임 생성", "대기 모션", "캐릭터 움직이게 해줘", "도트 애니메이션" 같은 요청이면 스킬 이름을 말하지 않아도 이 스킬을 쓴다. Also use for English requests about sprite animation, walk cycles, idle loops, animation frames or sprite sheets for a pixel-art character.
---

# 도트 애니메이션 시트 (Dot Animation)

**천은 3D로 움직이고, 몸은 그려진 도트를 옮긴다.** 매 프레임을 새로 그리면 얼굴이 프레임마다 달라져 자글거린다.
옮기기만 한 도트는 그대로 남는다. 어디를 남기고 어디를 새로 그릴지는 동작마다 다르다([`references/motion.md`](references/motion.md) 3장).

필요한 것: 옆 폴더의 `dot-costume`과 `pixel-dot-art` 스킬. 의상은 `dot-costume` 형식의 폴더(`costume.json`, `costume.js`)로 준비한다.
`SKILL_DIR`은 이 파일이 있는 폴더다. 결과물은 사용자의 작업 폴더에 둔다.

## 순서

### 1. 동작 만들기

```bash
python3 SKILL_DIR/scripts/anim.py new walk --costume my_costume/ --out walk.json
python3 SKILL_DIR/scripts/anim.py new walk --costume my_costume/ --out walk.json --set speed=5 --set held=[-13,-13]
```

동작은 `walk`(8프레임)와 `idle`(4프레임)이 있다. `walk`의 설정:

| 설정 | 기본 | 뜻 |
|---|---|---|
| `speed` | 4 | 한 프레임에 땅이 지나가는 도트. 디딘 발이 정확히 이만큼 뒤로 간다 |
| `ms` | 100 | 프레임 시간 |
| `bob` | 1 | 몸이 오르내리는 도트 |
| `arms` | 3 | 팔이 앞뒤로 흔들리는 도트 |
| `gap` | 6 | 두 발바닥의 높이 차이 |
| `held` | [0, 0] | 손에 든 물건의 끝을 옮길 도트. 발을 가리면 뒤로 눕힌다 |

기본 걷기는 긴 치마에 맞춘 작은 걸음이다. 실제 게임 걷기는 보폭이 두 배쯤 넓고 가슴이 돌며 팔을 크게 젓는다. 다리가 보이는 옷이면 `motion.md`의 "걷기에 쓰는 숫자"로 큰 걸음을 만든다.
마법사(여) 바디라면 고개까지 돌리는 큰 걸음이 `examples/mage_walk.json`에 있다.

바지 입은 긴 다리의 `idle`은 `--set chest=true`로 가슴만 움직인다. 골반을 내리면 무릎이 휘어 보인다.

다른 동작은 나온 JSON을 고쳐서 만든다. **고치기 전에 [`references/motion.md`](references/motion.md)의 핵심 문장 11개와 DO / DON'T를 읽는다.** 적는 법도 같은 문서의 "동작 파일"에 있다.

### 2. 러프 먼저

```bash
python3 SKILL_DIR/scripts/anim.py draw walk.json --costume my_costume/ --rough --out out/
```

`이름_rough.png`를 이미지로 열어 본다. 색 몇 개뿐인 이 그림에서 동작이 안 읽히면 옷을 입혀도 안 읽힌다. 여기서 고친다.

### 3. 완성

```bash
python3 SKILL_DIR/scripts/anim.py draw walk.json --costume my_costume/ --out out/
```

| 파일 | 쓰임 |
|---|---|
| `이름.png` + `이름.json` | 1배 시트와 칸 크기, 기준점, 프레임 시간, 속도 |
| `이름.gif` | 확대한 움직임. 걷기는 바닥 표시가 땅의 속도로 흐른다 |
| `이름_frames.png` | 러프와 완성을 위아래로 놓은 프레임 그림 |
| `이름_report.json` | 검사 결과 |

`--look 이름`으로 색 변형 하나, `--look all`로 전부 뽑는다. `--body 이름`으로 다른 바디에 입힌다.

### 4. 확인

`_frames.png`를 이미지로 열어 보고, 검사 숫자를 읽는다.

- `foot_slips`가 비어 있어야 한다. 디딘 발이 땅과 다르게 움직인 프레임이 여기 나온다.
- `own_dots_seen_min_max_of`의 최소와 최대가 같아야 한다. 다르면 원본 도트가 어떤 프레임에서 가려졌다. `behind`에 적은 손은 세지 않는다. 고개를 돌린 얼굴은 `head_look17`처럼 그림마다 따로 센다.
- `stray_dots`가 모두 0이어야 한다.
- `out_of_reach`는 다리가 뼈 길이보다 멀리 뻗은 프레임이다. 치마 속이면 괜찮고, 드러난 다리면 `speed`를 줄인다.
- 두 다리가 겹치는 프레임에서 앞뒤가 구분되는가? 손에 든 물건이 발을 가리지 않는가?
- 얼굴 옆, 턱 밑, 손목을 진한 배경에 놓았을 때 배경이 비치지 않는가?

## 한계

- 한 방향, 한 자세의 바디에서 출발한다. 몸을 돌리거나 눕히는 동작은 그 자세의 원본 바디가 있어야 한다.
- 빠른 공격의 잔상은 아직 그리지 않는다. 필요하면 시트에 직접 찍는다.
- 무릎 위까지 드러난 다리는 줄 단위로 민 흔적이 보일 수 있다.
- 큰 걸음은 옷이 가슴을 덮은 캐릭터에서만 확인했다. 가슴이 드러난 옷은 원본 가슴 도트를 돌릴 수 없어 새로 그려야 한다.

게임의 바디가 들어간 시트는 저장소에 넣거나 공개하지 않는다. 공개할 예시는 `--body mannequin`으로 만든다.

## 결과 보고

GIF를 먼저 보여 주고 프레임 수, 한 바퀴 시간, 속도(프레임당 도트), 검사 결과, 손볼 곳을 짧게 알린다.
