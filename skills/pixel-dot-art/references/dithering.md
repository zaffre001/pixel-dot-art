# 디더링 조사 정리

**한국어** | [English](dithering.en.md) — 내용은 같다. 둘 중 하나만 읽으면 된다.

> 이 스킬의 기본 화풍은 디더와 점묘를 쓰지 않는다([`coloring.md`](coloring.md) 규칙 8). 색 수에 제한이 없어 중간 톤을 램프에서 바로 얻기 때문이다.
> 사용자가 16색, 레트로, 디더링을 **직접 요청했을 때만** `--style classic`과 함께 이 문서를 쓴다.

## 디더링이란
색 수가 제한된 화면에서 **두 색을 일정한 패턴으로 섞어 그 사이 색처럼 보이게** 하는 기법.
16색 팔레트에서는 새 중간색을 만들 수 없으므로, 그라데이션·부드러운 그림자·질감을 표현하는 거의 유일한 수단이다.

## 방식 비교

| 방식 | 원리 | 표현 단계 | 인상 | 도트 그림 적합도 |
|---|---|---|---|---|
| 체커 (50%) | 바둑판 1:1 | 3단계 (A / 반반 / B) | 단정, 레트로, 기계적 | ◎ 그림자 경계, 하늘 띠 |
| 베이어 2×2 | 임계값 행렬 4칸 | 5단계 | 체커보다 부드러움 | ◎ 작은 그라데이션 |
| 베이어 4×4 | 16칸 | 17단계 | 격자무늬(크로스해치) 보임 | ○ 넓은 하늘·물·배경 |
| 베이어 8×8 | 64칸 | 65단계 | 매끈하지만 패턴이 큼 | △ 큰 배경 전용 |
| Yliluoma (임의 팔레트 순서 디더) | 픽셀마다 "섞을 색 조합"을 고른 뒤 베이어 임계로 배치 | 팔레트 의존 | 정돈됨 + 색 정확 | ○ 이미지 변환용 |
| 오차 확산: Floyd–Steinberg | 양자화 오차를 오른쪽·아래 이웃에 7/16, 3/16, 5/16, 1/16로 분배 | 연속 | 흩뿌린 점, 노이즈 | ✕ 사진 변환용 |
| 오차 확산: Atkinson | 오차의 6/8만 6칸에 분배 | 연속 | 대비 높고 덜 뭉갬 | △ |
| 블루 노이즈 / 점묘 | 서로 멀리 떨어진 무작위 점 | 밀도로 표현 | 손으로 찍은 듯한 자연스러움 | ○ 평평한 면 질감 |

순서 디더(체커·베이어·Yliluoma)는 **같은 비율이면 늘 같은 패턴**이 나온다. 그래서 움직이는 스프라이트에서도 패턴이
떨리지 않고, 손으로 찍은 디더와 비슷하게 정돈돼 보인다. 오차 확산은 이웃 픽셀 결과에 따라 패턴이 매번 달라져
도트 그림에서는 "먼지"처럼 보인다 — 도트 작가들이 사진 변환 외에는 잘 쓰지 않는 이유.

## 도트 작가들의 실무 규칙 (조사 요약)

- **아껴 쓴다.** 현대 도트 그림은 디더를 최소한으로, 질감이나 특정 효과에만 쓴다. 레트로/NES 풍은 색 부족을 메우려 적극적으로 쓴다.
- **두 색만, 인접한 두 색만.** 3색 이상을 한꺼번에 섞거나 명도가 먼 색끼리 섞으면 지저분해진다.
- **작은 스프라이트·좁은 부위엔 쓰지 않는다.** 패턴이 읽힐 면적이 없으면 그냥 노이즈다. 작은 화면에선 패턴이 뭉개져 지글거린다.
- **외곽선·실루엣에는 쓰지 않는다.** 실루엣은 깨끗해야 읽힌다.
- **"질감을 넣으려고" 습관적으로 쓰지 않는다.** 디더가 꼭 필요한 곳(명암 경계, 넓은 그라데이션)에만.

## 이 스킬의 구현 (`classic` 화풍)

| 어디 | 무엇을 | 규칙 |
|---|---|---|
| 스프라이트 명암 경계 | 체커 (`dither.mode`) | -1↔0 경계에만(`pairs`), 경계 양쪽 1.5도트(`width`), 주변 2도트가 모두 같은 영역인 곳만, 48도트 이상 그림만 |
| 그라데이션 도형 (하늘 등) | 베이어 4×4 권장 (`dither_mode`) | 모든 톤 경계, `dither_width`로 띠 폭 조절 |
| 넓은 평평한 단색 면 | 블루 노이즈 점묘 | 점끼리 대각으로도 안 닿음, 면 가장자리 2도트 안쪽만, 빛 쪽은 밝은톤 점·반대쪽은 그림자톤 점, 외곽선 색은 쓰지 않음 |
| 이미지 변환 | 베이어 4×4 (`classic`의 기본) / `--dither`로 선택 | 원본이 실제로 그라데이션인 칸만, 램프 이웃 두 색 사이에서만, 경계 칸은 디더 안 함 |

**데드 픽셀과 디더 점의 구분**: 디더·점묘 점도 혼자 떨어진 점이다. 그래서 스킬은 다음을 만족하는 점만 "의도된 패턴"으로 남긴다.
- 체커의 일부 (같은 톤이 대각선에 있음), 또는 주변 5×5 안에 다른 디더 점이 2개 이상
- 점묘는 한 면에 3개 이상일 때만 (1–2개는 실수처럼 보이므로 제거)
- 섞는 색은 항상 램프에서 바로 옆 톤
그 밖의 외딴 점은 정리 단계에서 지워지고, 린트(`orphan_dots`)에 남으면 0이 될 때까지 고친다.

## 비교 이미지 만들기

```bash
python3 scripts/dot.py dither-demo --palette db16 --color blue --out dither_demo.png
```
위에서부터: none, checker, bayer2, bayer4, bayer8, floyd, atkinson. 같은 파랑 램프로 왼쪽(어두움)→오른쪽(밝음) 그라데이션.

## 출처
- [Dithering for Pixel Artists — Pixel Parmesan](https://pixelparmesan.com/dithering-for-pixel-artists)
- [Pixel Art Dithering: When to Use It and When to Stop — Divoom](https://divoom.com/blogs/setup-ideas/pixel-art-dithering-when-to-use-and-stop)
- [Dithering Technique Guide — Pixnote](https://pixnote.net/en/learn/dithering)
- [Understanding dithering in pixel art — pixie.haus](https://pixie.haus/articles/understanding-dithering-in-pixel-art)
- [Ordered dithering — Wikipedia](https://en.wikipedia.org/wiki/Ordered_dithering)
- [Joel Yliluoma, Arbitrary-palette positional dithering algorithm](https://bisqwit.iki.fi/story/howto/dither/jy/)
- [Dithering and the Engoodening of Computer Graphics — beltoforion](https://beltoforion.de/en/dithering/)
- 정리 용어(orphan, jaggies, L-corner): [ProPixelizer artefacts](https://propixelizer.github.io/docs/tips_and_tricks/artefacts), [Pixel Grimoire #7](https://medium.com/pixel-grimoire/how-to-start-making-pixel-art-7-e504bfa4ddf2)
