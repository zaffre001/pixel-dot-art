# 의상과 구도: 그리기 전에 정하는 것

**한국어** | [English](design.en.md) — 내용은 같다. 둘 중 하나만 읽으면 된다.

인물에게 옷을 입히거나 배경이 있는 장면을 짤 때 읽는다. [Pixelcore](https://github.com/xikhar/pixelcore)(MIT)가 의상과 화면을 짜는 방식을
이 스킬의 모형(`.js`)과 그림(`.py`)에 맞게 옮긴 것이다. **색은 [`coloring.md`](coloring.md)가 먼저다.** 어긋나면 그 문서를 따른다.
여기 적힌 숫자는 견주어 보는 값이다. 맞추려고 그림을 억지로 바꾸지 않는다.

## 목차
1. 의상: 안쪽부터 한 겹씩
2. 의상: 고르는 손잡이
3. 의상: 만나는 조각의 밝기
4. 의상: 여러 벌, 여러 사람
5. 의상 예제: 한 몸, 세 벌
6. 구도: 먼저 답할 질문
7. 구도: 층과 넓이
8. 구도: 눈이 갈 곳
9. 구도 예제: 덩어리로 짠 초안
10. 확인
11. 가져오지 않은 것

---

## 1. 의상: 안쪽부터 한 겹씩

옷은 그림이 아니라 **몸을 덮는 겹**이다. 안쪽 겹이 있어야 바깥 겹이 어디서 떠 있고 어디서 걸리는지 정해진다.

| 겹 | 무엇 | 모형에서 |
|---|---|---|
| 1 몸 | 살, 바지, 신발 | `armForm`, `legForm(b, 굵기, 'R')`, `bootForm` |
| 2 윗옷 | 셔츠, 웃옷, 긴 옷 | `new Solid(6).over(trunkForm(b), 1)`을 만들고 `.keep`으로 밑단에서 자른다 |
| 3 소매 | 어깨에서 손목까지 | `bone(어깨, 팔꿈치, …)`, 끝을 넓히면 넓은 소매 |
| 4 덧옷 | 앞치마, 조끼, 띠, 끈 | `over(윗옷, .8)`에서 필요한 띠만 `.keep`. 크게 늘어지는 천은 `drape` |
| 5 머리 | 머리카락, 그 위의 모자 | `b.H(앞, 왼쪽, 위)`에 붙인다 |
| 6 매단 것, 든 것 | 가방, 칼집, 도구 | 골반 `b.P`, 손 `b.hand` |

- **겹마다 .8–1도트씩 띄운다** (예제의 값). 바깥 겹이 덮지 않은 무릎이나 팔꿈치는 천을 뚫고 나온다.
- 윗옷은 가슴을 메워 느슨하게 한다. 근육 위에 얇게 씌우면 벗은 몸에 색만 칠한 것처럼 보인다.
- 밑단, 소매 끝, 띠는 **옷이 끝나는 자리**라서 한 톤 어두운 것이 붙거나 그늘이 져야 읽힌다. 겹이 있으면 엔진이 그늘을 놓는다.
- 주름은 당겨지는 곳에서 시작한다: 어깨, 띠, 무릎, 팔꿈치. 넓은 옷에도 큰 주름 두셋이면 된다. 고르게 새긴 줄은 골판지가 된다.
- 갑옷은 겹치는 판이다. 판과 판 사이로 안감(어두운 천)이 보여야 움직일 수 있는 옷이 된다.

## 2. 의상: 고르는 손잡이

옷 한 벌은 아래 몇 가지를 고른 결과다. 직업, 날씨, 하는 일에서 고르고, **고른 까닭을 말할 수 없는 장식은 뺀다.**

| 손잡이 | 값의 뜻 | 견줄 값 |
|---|---|---|
| 밑단 높이 | 바닥에서 잰 키의 몫 | 짧은 웃옷 .42, 보통 .36, 튜닉 .30, 긴 옷 .05 |
| 벌어짐 | 밑단이 몸에서 떨어지는 도트 | 작업복 0–1, 긴 옷 3 안팎 |
| 소매 | 팔의 어디까지, 끝의 넓이 | 걷은 소매는 살이 보여 팔이 읽힌다 |
| 덧옷 | 위와 아래 높이 | 앞치마 .68–.20 |
| 띠와 끈 | 허리 높이, 어깨를 가르는 방향 | 큰 천을 둘로 나눠 비율을 보여 준다 |
| 어깨와 골반의 폭 | 몸의 `girth`, `shoulders` | 가는 몸 .8 … 넓은 몸 1.3 |
| 머리 | 모자, 묶은 머리, 두건 | 윤곽을 가장 크게 바꾼다 |
| 뒤따르는 것 | 스카프 끝, 띠 끝, 묶은 머리, 끈 | 한 인물에 두셋. 정지 그림에서도 움직임의 방향이 보인다 |

얼마나 자세하게 나눌지는 키가 정한다.

| 키(도트) | 재질 | 조각 |
|---|---|---|
| 12–24 | 2–3 | 4–8 |
| 24–48 | 2–5 | 8–14 |
| 48–100 | 2–8 | 12–25 |
| 100 이상 | 3–8 | 25 이상 |

`things.js`의 대장장이(키 99)와 기사(93)는 왼쪽과 오른쪽을 따로 세어 31조각과 38조각이다. 이보다 잘게 나누면 두 점보다 작은 조각이 생긴다.

## 3. 의상: 만나는 조각의 밝기

**색을 고르기 전에 밝기를 엇갈려 놓는다.** 모자 → 머리카락 → 피부 → 윗옷 → 덧옷 → 바지 → 신발 순서로 훑으며, 맞닿는 둘의 중간색이 충분히 떨어지는지 본다.
색상만 다르고 밝기가 같으면 작은 크기에서 한 덩어리가 된다.

```python
from dotlib.color import hex_to_rgb, rgb_to_oklab
L = lambda c: rgb_to_oklab(hex_to_rgb(c))[0]                      # 밝기 0–1
print(round(abs(L('#cc3440') - L('#e3a373')), 2))                 # 붉은 모자와 피부: 0.2
```

| 맞닿는 두 조각 (`things.py`) | 밝기 차이 | 무엇으로 갈리나 |
|---|---|---|
| 셔츠 – 앞치마 | .32 | 밝기 |
| 모자 – 피부, 수염 – 셔츠 | .20, .22 | 밝기 |
| 피부 – 수염, 갑옷 – 푸른 천 | .16 | 밝기와 색상 |
| 앞치마 – 바지 | .05 | 갈색과 남색, 그리고 앞치마가 드리운 그늘 |

- 다섯 톤의 한 칸이 .1 안팎이다. **두 칸(.2 안팎)이면 어디서나 갈리고, 한 칸보다 가까우면** 색상을 멀리 떼거나 아래 조각에 `far=1`을 준다.
- 인물 전체와 바로 뒤 배경도 .1 이상 떨어뜨린다. 기준 그림의 대장장이는 평균 .58, 둘레는 .70이다.
- 화덕이나 등불 앞에 선 인물의 윗옷은 불빛과 반대쪽 색상(차가운 색, 무채색)으로 고르면 살이 묻히지 않는다.
- 큰 천은 조용한 색, 강한 색은 작은 조각(모자, 띠, 스카프) 하나에 몰아 준다.

## 4. 의상: 여러 벌, 여러 사람

**달라 보이게 하는 순서: 윤곽 → 길이와 폭 → 재질 → 색.** 색만 바꾼 두 사람은 같은 사람이다.

- 한 벌을 함수 하나와 표 한 줄로 짓는다 (5장). 몸과 자세는 그대로 두고 표만 늘린다.
- 군중은 모자, 가방, 키에서 먼저 갈라지게 한다. 자리마다 정해진 `rnd(i, 1)`로 고르면 다시 만들어도 같다.
- 같은 옷의 색 변형(팀 색, 등급)은 [`coloring.md`](coloring.md) 10번대로 `Mat`만 바꾼다.
- 한 벌의 색을 묶는 길은 `coloring.md` 11번이 정한다.

## 5. 의상 예제: 한 몸, 세 벌

몸과 자세는 하나이고 `OUTFITS`의 줄만 다르다. 배달꾼은 챙과 가방, 요리사는 두건 끝과 앞치마, 학자는 묶은 머리와 긴 밑단이 윤곽을 만든다.

`outfits.js`
```js
import { Solid, add, sub, mix, unit, dot, turn } from 'solid';
import { pose, hold, armForm, trunkForm, legForm, bootForm, headForm, neckForm, folds } from 'body';
import { group, place, flat } from 'scene';

const TALL = 80, OUTFITS = {                                             // 옷 한 벌 = 표의 한 줄. 높이는 바닥에서 잰 키의 몫
  courier: { hem: .42, flare: 0, sleeve: 1, end: 0, belt: true, hat: 'brim', bag: true },
  cook: { hem: .36, flare: .6, sleeve: .4, end: 0, over: [.68, .2], hat: 'scarf' },
  scholar: { hem: .08, flare: 3, sleeve: .95, end: 2.4, belt: true, hat: 'bun' },
};

/** 몸 b에 옷 o를 안쪽부터 한 겹씩 입힌다 */
function dress(b, { part }, o) {
  const { P, C, H, leg, hand, shoulder: sh } = b, both = ['R', 'L'], at = (k) => k*TALL, off = (p, J, ax) => dot(sub(p, J.at), J.T[ax]);
  const top = new Solid(6).over(trunkForm(b, .94), 1).egg(C(1.6, 0, 1), [8.6, 10, 9], C.T);          // 가슴을 메워 천이 살에 붙지 않게 한다
  for (const k of both) {                                                // 골반 아래는 다리를 덮으며 매달리고, 끝으로 갈수록 flare만큼 벌어진다
    const { hip, knee, ankle } = leg[k], t = (hip[2]-at(o.hem))/(hip[2]-ankle[2]);
    top.bone(P(0, 0, 0), mix(hip, ankle, Math.min(1, Math.max(.15, t))), 8.6, 8+o.flare);
    if (o.hem < .3) top.bone(P(0, 0, 0), knee, 8.6, 7.6).bone(knee, [knee[0], knee[1], at(o.hem)], 7.6, 7+o.flare);      // 긴 옷은 무릎에 걸렸다가 곧게 떨어진다
  }
  top.relief(folds([[P(3, 5, -8), [.2, 1, 0], 6.5, .7, 30]])).keep((x, y, u) => u-at(o.hem));
  part('top', 'TOP', top);
  for (const k of both) {                                                // 소매: 팔의 어디까지(sleeve), 끝이 얼마나 넓은가(end)
    const { el, wr } = hand[k], S = new Solid(1.6).egg(sh[k], 5.4), s = o.sleeve;
    if (s <= .5) S.bone(sh[k], mix(sh[k], el, s*2), 5.2, 5); else S.bone(sh[k], el, 5.2, 4.4).bone(el, mix(el, wr, s*2-1), 4.4, 3.4+o.end);
    part('sleeve'+k, 'TOP', S);
  }
  if (o.over) part('over', 'OVER', new Solid(1).over(top, .9).keep((x, y, u) => Math.min(off([x, y, u], P, 0)+3, 9.4-Math.abs(off([x, y, u], P, 1)), at(o.over[0])-u, u-at(o.over[1]))));
  if (o.belt) part('belt', 'BELT', new Solid(.4).over(top, .8).keep((x, y, u) => 1.4-Math.abs(u-at(.51))));
  if (o.bag) { part('strap', 'BELT', new Solid(.4).over(top, .9).keep((x, y, u) => 1.2-Math.abs(dot(sub([x, y, u], C.at), unit([0, .72, .7]))))); part('bag', 'BAG', new Solid(1).box(P(-5, -13, -5), turn(10), [6, 3, 5], 1.4).box(P(-5, -15, -2.6), turn(10), [6.2, 1.6, 2.8], 1)); }
  const hair = new Solid(1.4).egg(H(-1.2, 0, 2.6), [8.8, 8.2, 8.4], H.T).cut(new Solid(1.2).egg(H(7.4, 0, -2.6), [6.6, 9, 6.4], H.T).egg(H(2, 0, -7.6), [7, 9.6, 5.6], H.T), .8);
  if (o.hat === 'bun') hair.egg(H(-6.4, 0, 10), [4.2, 4.2, 3.8], H.T, .6);
  part('hair', 'HAIR', hair);
  if (o.hat === 'brim') part('hat', 'HAT', new Solid(.8).drum(H(-.6, 0, 6), H.T, 13.4, .7, .5).drum(H(-1, 0, 9), H.T, (h) => 8.4-h*.35, 3.6, 1.6));
  if (o.hat === 'scarf') part('hat', 'HAT', new Solid(1).egg(H(-1, 0, 3.4), [9.6, 9, 8.6], H.T).keep((x, y, u) => off([x, y, u], H, 2)-4-.3*off([x, y, u], H, 0)).path([H(-8, -4, 5), H(-12, -7, 3), H(-14, -8, -2)], 1.9, 1.2));
}

function person(name) {
  const b = pose({ pelvis: [[0, 0, 36], [8, 0, 3]], chest: [-14, 3, -5], bend: [1, -.6], feet: { R: [-7, -8, 0, -28, 0], L: [8, 7, 0, 10, 0] }, look: [-4, 4, 0] }), G = group(name), h = headForm(b);
  hold(b, 'R', { at: [3, -21, 40], axis: [1, 0, .2], wrist: [-.2, .1, 1], pole: [-.8, -.8, .1], r: 1.2 }); hold(b, 'L', { at: [23, 9, 52], axis: [.2, -.3, .9], wrist: [-.9, .1, -.1], pole: [-.2, .7, -.9], r: 1.2 });
  G.part('neck', 'SKIN', neckForm(b)); G.part('head', 'SKIN', h.S, { step: .4 }); Object.assign(G.marks, h.marks);
  for (const k of ['R', 'L']) { G.part('boot'+k, 'BOOT', bootForm(b, k)); G.part('legs'+k, 'LEGS', legForm(b, .9, k)); G.part('arm'+k, 'SKIN', armForm(b, k, .9)); G.part('hand'+k, 'SKIN', b.hand[k].S, { step: .35 }); G.marks['fingers'+k] = b.hand[k].gaps; }
  dress(b, G, OUTFITS[name]); return G;
}
export const views = Object.fromEntries(Object.keys(OUTFITS).map((k) => [k, () => ({ size: [64, 104], eye: flat(64, 104, { pitch: 12, on: [32, 93] }), groups: [place(person(k), [0, 0, 0], 50)] })]));
```

`outfits.py`
```python
from dotlib.lit import BASE, DAYS, INK, Frame, Mat
from dotlib.model import Reference

SKIN = {'SKIN': Mat('#e3a373', 'skin')}
CLOTHES = {   # 몸에서 만나는 순서대로 밝기를 엇갈리게: 모자 | 머리 | (피부) | 윗옷 | 띠 | 바지 | 신발
    'courier': {'HAT': Mat('#c9a05a'), 'HAIR': Mat('#6b3c26', 'hair'), 'TOP': Mat('#3f7f86'), 'BELT': Mat('#6b3c26'), 'BAG': Mat('#b0683a'), 'LEGS': Mat('#cdbfa4'), 'BOOT': Mat('#6f4634')},
    'cook': {'HAT': Mat('#cc3440'), 'HAIR': Mat('#5a3a34', 'hair'), 'TOP': Mat('#5f6fae'), 'OVER': Mat('#e6dccb'), 'LEGS': Mat('#5b5468'), 'BOOT': Mat('#8f5532')},
    'scholar': {'HAIR': Mat('#4a4258', 'hair'), 'TOP': Mat('#8a5aa0'), 'BELT': Mat('#dba136'), 'LEGS': Mat('#5b5468'), 'BOOT': Mat('#6f4634')},
}
CALM, FAR = dict(soft=2, fold=.4), dict(far=2)
LOOK = {'top': dict(soft=3, fold=.35, least=8), 'over': dict(soft=3, least=8, thick=3), 'belt': dict(line=False), 'strap': dict(line=False), 'head': dict(soft=1, fold=0), 'neck': dict(fold=0), 'handR': dict(fold=0), 'handL': dict(fold=0),
        'legsR': CALM, 'legsL': CALM, 'sleeveR': CALM, 'sleeveL': CALM, 'hair': dict(fold=.3)}

def draw(name=None):
    out = {}
    for k in ([name] if name else CLOTHES):
        v = Reference(__file__)[k]
        f, m = Frame(v.w, v.h, DAYS['day']), {**SKIN, **CLOTHES[k]}
        v.put(f, m, LOOK)
        for h in 'RL':
            v.fingers(f, f'{k}/fingers{h}', f'{k}/hand{h}')
        for x, y in v.at(f'{k}/eyes'):
            f.dots(x, y, ['k', 'k'], {'k': (m['HAIR'], INK)})
        out[k] = f
    return out
```

긴 옷은 무릎을 지나는 `bone`이 꼭 필요하다. 빼면 무릎이 천을 뚫고 나오고, 다리 모양을 그대로 덮으면(`over(legForm(…))`) 천이 다리에 감겨 바지처럼 보인다. 두 팔은 몸통 밖으로 나와 있어서 검은 그림자에서도 팔로 읽힌다.

---

## 6. 구도: 먼저 답할 질문

말로만 받은 부탁이면 아래를 **한 줄씩 정해서 적은 뒤** 모형을 시작한다.

1. **크기** — 꼭 읽혀야 하는 가장 작은 것은 무엇이고 몇 도트인가?
2. **층** — 먼 것부터 가까운 것까지 몇 겹이고, 사건은 어느 층에서 일어나는가?
3. **밝기** — 층마다 어디까지 어둡고 어디까지 밝은가? 화면에서 가장 어두운 것과 가장 밝은 것은 어디에 있는가?
4. **덩어리** — 가장 큰 것 6–20개. 자리와 크기를 화면의 몫으로 적는다. 사람도 키만 한 덩어리 하나로 센다.
5. **면** — 덩어리마다 우리를 보는가, 비스듬한가, 둥근가?
6. **재질** — 무엇의 반복인가(벽돌, 널빤지, 잎)? 한 칸이 얼마나 큰가?
7. **빛** — 어디서 오고, 무엇에 떨어지고, 무엇이 스스로 빛나는가?
8. **읽혀야 할 것** — 3–8가지. 마지막에 하나씩 확인한다.

다 적었으면 묻는다. **비슷한 다른 부탁에도 똑같이 쓸 수 있는 답인가?** 그렇다면 윤곽과 재질을 이 주제 쪽으로 더 민다.

크기 정하기:
- 짧은 변 ≥ 읽혀야 할 것의 도트 ÷ 화면에서 차지하는 몫. 무늬 한 칸은 3도트, 무엇을 하는지 보이는 사람은 14도트, 얼굴이 있는 사람은 24도트부터다.
- 이 스킬에서 옷과 손까지 보이려면 키 80도트 안팎이 든다. 그래서 인물이 주인공인 장면은 320×180에서도 가까이 잡은 화면이 된다.
- 물건의 크기는 사람 키에서 잰다: 문 1.3배, 잔 .08배. 따로따로 눈대중하면 인형 집이 된다.

## 7. 구도: 층과 넓이

| 층 | 화면에서 차지하는 몫 | 톤 | 하는 일 |
|---|---|---|---|
| 앞 (들보, 기둥, 풀, 등) | 10–20 %. 한두 구석에 모으고 한가운데는 5 % 아래 | 어두운 쪽 두세 톤 | 틀을 만든다. 사건을 가리지 않는다 |
| 활동 (사람, 만지는 물건, 바닥) | 하늘과 합쳐 85 % 아래 | 다섯 톤 모두 | 자세함과 대비가 모인다 |
| 뒤 (벽, 집, 나무) | 층마다 8 % 이상 | 밝은 톤을 뺀 두세 톤 (`top=BASE`, `far`) | 조용한 바탕. 창과 문 같은 어두운 자리는 남긴다 |
| 먼 곳 (산, 하늘) | 남는 만큼 | 한두 톤 | 윤곽만 |

- 뒤층이 8 %보다 좁으면 깊이가 아니라 띠로 보인다. 넓히거나 옆 층과 합친다.
- 앞층은 까만 판자 한 장이 아니다. 화면 폭의 5–10 %마다 끊기거나 튀어나오고, 안쪽에 한두 톤이 더 있어야 물건으로 보인다.
- 멀리 갈수록 새 색을 섞지 말고 같은 램프에서 밝은 톤을 뺀다 (`coloring.md` 5번).
- 기준 그림(대장간)은 앞 6 %, 활동 23 %(인물 5, 모루 2, 바닥 17), 벽과 화덕 68 %, 창밖 3 %다. 벽이 가까운 실내라서 먼 층이 좁고 뒤층이 넓다.
  확정된 그림이므로 표에 맞추려고 고치지 않는다.

**거리는 눈대중하지 말고 잰다.** `paint`에 `--planes`를 붙이면 모형의 가까움(`near`)으로 물건마다 층을 정해 표로 보여 주고, 층을 세 회색으로 칠한 그림(`이름_planes.png`)을 함께 저장한다. 그림의 색은 바꾸지 않는다.

```bash
python3 SKILL_DIR/scripts/dot.py paint SKILL_DIR/examples/forge.py draw day lift cel --planes --out out/
```

| 읽을 것 | 뜻 |
|---|---|
| 몫 (%) | 근경 10–20 %, 원경 8 % 이상과 견준다 |
| 명도 (5·50·95 %) | 층마다 가운데 값이 벌어져 있어야 한다. 원경은 폭이 좁고 중경이 가장 넓다 |
| `near\|mid`, `mid\|far` | 두 층이 맞닿은 자리의 색 차이. .10보다 작으면 한 덩어리로 붙어 보인다 |

- 중경은 인물이 서 있는 거리다. 근경은 인물보다 통째로 앞에 있는 것, 원경은 인물 뒤에서 가장 넓게 벌어진 틈의 뒤쪽이다. 바닥처럼 여러 거리에 걸친 것은 도트마다 나눈다.
- 단순하게 칠하기(`Cel`)에서는 `f.planes = depth.split(f, ('smith', 'anvil'))`를 적으면 층에 맞춰 톤을 고른다. 이름은 인물과 인물이 다루는 물건이다. 잘못 나뉜 것은 직접 정한다: `depth.split(f, 'smith', lantern=depth.FAR)`.
- 근경이 비어 있으면 층이 둘뿐이라 깊이가 얕다. 문틀, 들보, 구석의 통처럼 앞에 걸리는 것을 모형에 더한다 (`examples/forge.js`의 `front`).
- 벽은 인물과 색상으로도 벌린다. 견본 대장간은 붉은 모자·수염·갈색 앞치마의 보색인 옅은 녹회색 벽을 쓴다. 흰 셔츠보다 벽이 어두워야 셔츠가 보인다.

## 8. 구도: 눈이 갈 곳

- **볼 곳은 하나다.** 가장 센 명암 대비, 가장 또렷한 윤곽, 가장 자세한 묘사를 그 한곳에 모은다. 셋이 흩어지면 눈도 흩어진다.
- **밝은 틈에 겹쳐 짠다.** 먼 층은 틈(창, 하늘, 골목 끝) 안에, 활동 층은 틈의 가장자리에, 앞층은 틈 안으로 늘어지게 둔다. 인물의 윤곽은 밝은 곳 앞에 온다.
- 주인공을 한가운데 세우고 둘레를 비우지 않는다. 좌우가 똑같은 화면도 피한다. 큰 물건은 하나가 주인이고 많아야 셋이다.
- 70 %는 조용하게. 다만 조용한 곳이 텅 빈 곳은 아니다. 큰 면 두세 톤이나 먼 윤곽 하나는 있다.
- 활동 층 뒤에 짧은 변의 절반보다 긴 빈자리를 두지 않는다. 자로 그은 가로선이 화면 폭의 1/4을 넘으면 물건이나 풀로 끊는다.
- **같은 모양을 두 번 찍지 않는다.** 크기만 다른 것도 같은 도장이다. 종류(기운 것, 둘이 붙은 것, 하나 빠진 것)를 먼저 바꾸고, 색은 마지막이다.
- 매달린 것은 모아 걸고 사이를 비운다. 짧은 것이 많고 긴 것이 드물게.
- **서 있기만 하는 사람은 얼굴 달린 가구다.** 화면의 모든 인물에게 한 가지 일을 준다: 나르기, 부르기, 줄 당기기, 쓸기, 들여다보기. 팔이 몸 밖으로 나와야 읽힌다.

## 9. 구도 예제: 덩어리로 짠 초안

자세한 것을 만들기 전에 상자와 덩어리로 화면부터 짠다. 부분 이름의 **첫 낱말을 층 이름**으로 쓰면 층마다 톤 하나로 칠하고 넓이를 셀 수 있다.

`stall.js`
```js
import { Solid, boxes } from 'solid';
import { group, deep } from 'scene';

const UP = [[1, 0, 0], [0, 0, 1], [0, 1, 0]], box = (x, y, z, w, h, d) => ({ c: [x, y, z], h: [w/2, h/2, d/2] });       // 가운데와 크기
/** 구도 초안: 이름의 첫 낱말이 층이다 */
function plan() {
  const G = group(), { part } = G;
  part('far sky', 'X', boxes([box(0, 60, -300, 700, 400, 1)]));
  part('back roofs', 'X', boxes([box(-70, 34, -190, 60, 68, 20), box(-6, 26, -180, 50, 52, 20), box(66, 40, -200, 70, 80, 20)]));
  part('play ground', 'X', boxes([box(0, -1, -60, 420, 2, 300)]));
  part('play stall', 'X', boxes([box(38, 13, -6, 62, 26, 16), box(38, 66, -6, 74, 5, 26), box(10, 38, -14, 3, 56, 3), box(68, 38, -14, 3, 56, 3)]));
  part('play cook', 'X', new Solid(3).bone([36, 8, -24], [34, 42, -24], 8, 9).egg([31, 56, -23], 7));                  // 인물 자리: 키와 숙인 방향만
  part('play guest', 'X', new Solid(3).bone([-24, 5, 2], [-20, 38, 2], 6, 9).egg([-17, 52, 2], 7).bone([-16, 38, 4], [-1, 30, 2], 3, 2.4));
  part('near awning', 'X', boxes([box(-61, 40, 50, 12, 130, 8), box(-38, 73, 50, 60, 7, 8), ...[7, 12, 5, 9].map((l, i) => box(-46+i*11, 70-l/2, 50, 9, l, 2))]));      // 눈에 가까운 것은 원근으로 커지고 밖으로 밀린다
  part('near jars', 'X', new Solid(.5).drum([-56, -2, 46], UP, 11, 10, 3).drum([-36, -6, 50], UP, 8, 7, 3));
  return G;
}
export const views = { stall: () => ({ size: [160, 90], eye: deep(160, 90, { left: -80, bottom: -10, eye: 44, far: 260 }), groups: [plan()] }) };
```

`stall.py`
```python
from dotlib.lit import BASE, BRIGHT, DAYS, INK, LIGHT, SHADE, Frame, Mat
from dotlib.model import Reference

TONE = {'near': INK, 'play': SHADE, 'back': LIGHT, 'far': BRIGHT}        # 층마다 톤 하나: 가까울수록 어둡게

def draw():
    v = Reference(__file__)['stall']
    f, grey = Frame(v.w, v.h, DAYS['day']), Mat('#8a8896')
    for part, dots in v.px.items():
        for x, y in dots:
            f.dots(x, y, ['k'], {'k': (grey, TONE[part.split()[0]] + (part == 'play ground'))})
    for plane in TONE:
        n = sum(len(d) for p, d in v.px.items() if p.split()[0] == plane)
        print(f'{plane:5} {100 * n / (v.w * v.h):4.0f} %')
    return f
```

`paint`가 층마다 몇 %인지 알려 준다: 앞 14, 활동 45, 뒤 20, 먼 곳 22. 처음에는 기둥을 화면 가장자리에 맞춰 놓았더니 앞이 3 %뿐이었다. 원근 때문에 화면 밖으로
밀려난 것을 숫자가 알려 주었다.

초안에서 볼 것은 넷뿐이다: **덩어리의 자리, 층의 밝기 순서, 인물의 윤곽, 앞층의 틀.** 절반 크기로 줄여도 무슨 장면인지 보여야 한다.
**덩어리가 틀린 초안을 다듬지 않는다.** 맞으면 가장 큰 덩어리부터 진짜 형태로 바꾸고, 인물은 자리와 키를 그대로 두고 `pose`로 세운다.

## 10. 확인

의상
1. 검은 그림자만 보고 직업이나 하는 일을 말할 수 있는가? 여러 명이면 그림자만으로 누군지 갈리는가?
2. 아래 겹이 위 겹을 뚫고 나온 곳은 없는가? (무릎, 팔꿈치, 가슴)
3. 맞닿은 조각의 밝기가 한 칸 넘게 떨어지거나 색상이 확실히 다른가?
4. 손과 팔이 옷과 갈리는가? 옷 색과 배경 색이 겹치지 않는가?
5. 까닭 없는 장식이 있는가?

구도
1. 절반 크기에서 볼 곳이 하나로 보이는가?
2. 층마다의 넓이가 7장 표에서 크게 벗어났다면 까닭이 있는가?
3. 가장 센 대비가 주인공에게 있는가? 배경 물건이 더 세지 않은가?
4. 6장 8번에 적은 것이 하나씩 다 읽히는가?
5. 같은 도장이 두 번 찍힌 곳, 할 일 없이 서 있는 사람이 있는가?

## 11. 가져오지 않은 것

| Pixelcore의 규칙 | 여기서 쓰지 않는 까닭 |
|---|---|
| 머리를 키의 30 % 이상으로, 사람은 반측면으로, 눈은 1×2도트 | 이 화풍에는 정해 둔 비율·시점·얼굴이 없다 |
| 주인공 24–32도트, 장면 속 인물은 화면 높이의 11–18 % | 640×360 게임 화면의 값이다. 여기서는 옷과 손이 보이는 크기를 먼저 정한다 |
| 인물 둘레에 검은 윤곽선 한 줄 | 윤곽선은 닿은 재질의 어두운 두 톤이다 (`coloring.md` 7번) |
| 색에는 빛을 넣지 않고 엔진이 비춘다, 먼 층에 안개색을 섞는다 | 톤은 다섯 단계의 셀 명암이고, 먼 것은 같은 램프를 내려 쓴다 (`coloring.md` 5번) |
| 움직임, 겹쳐 흐르는 배경, 카메라 | 정지 그림에는 없다 |
