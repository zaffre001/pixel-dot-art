// People as block-outs in real proportions. A grown person is 100 high and 7.5 heads: chin 86.7, shoulders 81.5, elbow 63, waist 62, wrist 48.5, hip 52.5, knee 28.5, ankle 4; the foot is 15 long.
// Directions of a figure: [f, s, u] = forward, to its own left, up.
import { Solid, turn, frame, reach, sub, dot, unit, add, mix } from 'solid';
import { group } from 'scene';

/** a form given by its cross-sections: rows of [height, middle (forward), half depth, half width] in the frame J */
export function loft(J, rows, { melt = 1, relief, cap = 0 } = {}) {
  const S = new Solid(melt), T = J.T, top = rows[rows.length-1][0], low = rows[0][0], far = Math.max(...rows.map((r) => Math.hypot(Math.abs(r[1])+r[2], r[3])));
  const cut = (u) => { let i = 0; while (i < rows.length-2 && rows[i+1][0] < u) i++; const a = rows[i], b = rows[i+1], q = Math.min(1, Math.max(0, (u-a[0])/(b[0]-a[0]))), t = q*q*(3-2*q)*.5+q*.5; return [1, 2, 3].map((k) => a[k]+(b[k]-a[k])*t); };
  return S.own(J(0, 0, (top+low)/2), Math.hypot(far, (top-low)/2)+1, (x, y, z) => {
    const v = sub([x, y, z], J.at), f = dot(v, T[0]), s = dot(v, T[1]), u = dot(v, T[2]), [c, rf, rs] = cut(u); let r = 1; if (relief) r -= relief(Math.atan2(s/rs, (f-c)/rf), u);
    const d = (Math.hypot((f-c)/rf, s/rs)-r)*Math.min(rf, rs), e = Math.max(u-top, low-u); return .7*(e > -cap && d > -cap && cap ? Math.hypot(Math.max(0, e+cap), Math.max(0, d+cap))-cap : Math.max(d, e));
  }, melt);
}
const L1 = 18.6, L2 = 14.8, LEG = 24.4;
/** where the joints are. pelvis, chest, head: [turned to the left, bent forward, left side up]; arms: { R, L } = { hand, pole } or { hand, elbow }; legs: ankle and the way the knee points */
export function stand({ man = true, hip = [0, 0, 52.5], pelvis = [0, 0, 0], chest = [0, 0, 0], head = [0, 0, 0], arms = {}, legs = {} } = {}) {
  const w = man ? 9.7 : 8.3, P = frame(hip, turn(...pelvis)), C = frame(P(0, 0, 9.5), turn(...chest)), N = C(.7, 0, 25.6), D = frame(N, turn(...head)), b = { man, P, C, D, neck: C(-.7, 0, 20.5), arm: {}, leg: {} };
  for (const [k, s] of [['R', -1], ['L', 1]]) {
    const S = C(-.5, s*w, 19), a = arms[k] ?? { hand: add(S, [1, s*1.6, -32.6]), pole: [-1, 0, 0] }, E = a.elbow ?? reach(S, a.hand, L1, L2, a.pole ?? [-1, s*.2, -.4])[0]; b.arm[k] = { S, E, H: a.hand, dir: a.dir ?? unit(sub(a.hand, E)) };
    const Q = P(0, s*4.7, 0), g = legs[k] ?? { foot: [0, s*4.4, 4] }, [K, A] = reach(Q, g.foot, LEG, LEG, g.pole ?? [1, s*.1, 0]); b.leg[k] = { Q, K, A, toe: g.toe ?? [1, s*.12, 0] };
  }
  return b;
}
/** head and neck; everything in the frame of the head: u = 0 is the height of the chin's back, 11.4 the crown */
function headOf(G, b, { hair = 'HAIR', bun = false, beard = false, skin = 'SKIN' } = {}) {
  const D = b.D, T = D.T, S = new Solid(1.4).egg(D(.4, 0, 6.2), [5.7, 4.3, 5.2], T).egg(D(2.5, 0, 2.7), [3.5, 3.3, 4.2], T).bone(D(1.4, 0, .5), D(4.4, 0, -.5), 2.1, 1.5).bone(D(5.4, 0, 5), D(6.7, 0, 2.9), .7, .85, .7).egg(D(5.0, 0, 1.0), [1.0, 1.4, .8], T, .7);
  G.part('head', skin, S, { step: .45 }); G.part('neck', skin, new Solid(1).bone(b.neck, D(-.6, 0, 2.6), b.man ? 3.5 : 2.8, b.man ? 3.2 : 2.6), { step: .6 });
  const H = new Solid(1.2).egg(D(-.4, 0, 6.6), bun ? [6.2, 5, 5.5] : [5.9, 4.7, 5.4], T).keep((x, y, z) => { const v = sub([x, y, z], D.at), f = dot(v, T[0]), u = dot(v, T[2]); return Math.min(4.0-f+(u-7)*.25, u-2.2+Math.max(0, f-.2)*2.2); }); if (bun) H.egg(D(-6.4, 0, 6.2), [3.1, 3, 3.3], T, 1); else H.egg(D(-3.6, 0, 3.4), [2, 3.4, 2], T, 1.6); G.part('hair', hair, H, { step: .5 });
  if (beard) G.part('beard', hair, new Solid(1).egg(D(3.6, 0, -.4), [2.6, 3, 2.9], T).bone(D(0, 3.6, 3.6), D(2.2, 3, .4), 1.1).bone(D(0, -3.6, 3.6), D(2.2, -3, .4), 1.1), { step: .5 });
  Object.assign(G.marks, { eyes: [D(4.3, 2, 4.9), D(4.3, -2, 4.9)], nose: D(7.5, 0, 2.9), mouth: D(5.6, .6, 1), brows: [D(4.6, 2, 6.2)], crown: D(0, 0, 11.4) });
}
function hands(G, b, skin = 'SKIN') { for (const k of ['R', 'L']) { const { H, dir } = b.arm[k]; G.part('hand'+k, skin, new Solid(.8).bone(add(H, dir, -.6), add(H, dir, 2.2), 1.5, 1.9).bone(add(H, dir, 2.4), add(H, dir, 5.4), 1.7, 1.1), { step: .5, weight: 1.2 }); } }
function sleeves(G, b, m, r = [3.5, 2.8, 2.1], bare = 0) {
  for (const k of ['R', 'L']) { const { S, E, H } = b.arm[k], W = mix(H, E, .06), c = mix(E, W, .35); if (bare) { G.part('sleeve'+k, m, new Solid(1.2).egg(S, r[0]*1.12).bone(S, mix(S, E, .82), r[0], r[1]*1.1), { step: .6 }); G.part('fore'+k, 'SKIN', new Solid(1).bone(mix(S, E, .7), E, 2.5, 2.4).bone(E, c, 2.4, 2.5).bone(c, H, 2.5, 1.5), { step: .6 }); }
    else G.part('sleeve'+k, m, new Solid(1.2).egg(S, r[0]*1.12).bone(S, E, r[0], r[1]).bone(E, c, r[1], r[1]).bone(c, W, r[1], r[2]), { step: .6 }); }
}
function legs(G, b, m, boot, fat = 1) {
  for (const k of ['R', 'L']) {
    const { Q, K, A, toe } = b.leg[k], c = mix(K, A, .3), T = [unit(toe), 0, 0]; G.part('leg'+k, m, new Solid(1.6).bone(Q, mix(Q, K, .5), 5.6*fat, 4.7*fat).bone(mix(Q, K, .5), K, 4.7*fat, 3.6*fat).bone(K, c, 3.6*fat, 3.7*fat).bone(c, add(A, [0, 0, 1.5]), 3.7*fat, 2.9*fat), { step: .7 });
    const heel = add(add(A, T[0], -2.6), [0, 0, -2.2]), ball = add(add(A, T[0], 7.4), [0, 0, -2.5]); G.part('boot'+k, boot, new Solid(1.2).bone(add(A, [0, 0, 2]), add(A, [0, 0, -1]), 2.5, 2.4).bone(heel, ball, 1.9, 1.7).bone(ball, add(ball, T[0], 2.4), 1.7, 1.2), { step: .6 });
  }
}
const BUST = [[8.4, -.2, 5.3, 6.4], [11, 0, 5, 6], [16, .3, 5.9, 7.1], [21, 1, 7.1, 7.9], [25, .4, 6.6, 8.3], [28.5, -.5, 4.8, 8], [31, -.9, 3.3, 5], [33, -.7, 2.8, 3]].map(([u, ...r]) => [u-9.5, ...r]);
const CHEST = [[7, 0, 6.3, 7.8], [11, .1, 6.3, 7.9], [17, .3, 7, 9], [22, .5, 7.5, 9.8], [26, -.1, 6.9, 10.3], [29, -.8, 5.2, 9.9], [31.4, -1.1, 3.9, 6], [33, -.9, 3.3, 3.6]].map(([u, ...r]) => [u-9.5, ...r]);
export function parasol(G, foot, dir, long, r, m = 'PARASOL') {
  const d = unit(dir), a = unit([1-d[0]*d[0], -d[0]*d[1], -d[0]*d[2]]), T = [a, [d[1]*a[2]-d[2]*a[1], d[2]*a[0]-d[0]*a[2], d[0]*a[1]-d[1]*a[0]], d], tip = add(foot, d, long), c = add(tip, d, -r*.5), v = (x, y, z) => { const p = sub([x, y, z], c); return [Math.atan2(dot(p, T[1]), dot(p, T[0])), dot(p, d)]; };
  G.part('stick', 'WOOD', new Solid(.3).bone(add(foot, d, -7), add(tip, d, 3.4), .75), { step: .6, weight: 1.5 });
  G.part('canopy', m, new Solid(.3).egg(c, [r, r, r*.5], T).keep((x, y, z) => { const [q, h] = v(x, y, z); return h-r*.05*(1-Math.abs(Math.sin(q*4))); }).relief((x, y, z) => Math.max(0, 1-Math.abs(Math.sin(v(x, y, z)[0]*4))*5)*.6), { step: .7 });
}
/** hats sit in the frame of the head */
function topHat(G, b, m = 'COAT') { const J = frame(b.D(-.2, 0, 9.0), turn(0, -4, 0, b.D.T)); G.part('hat', m, loft(J, [[-.6, 0, 8.4, 6.9], [.5, 0, 8.2, 6.7]]).own(J(0, 0, 6), 9, loft(J, [[.4, 0, 5.9, 4.9], [4, 0, 5.5, 4.6], [11.4, 0, 6, 5]]).ops[0][0], .3), { step: .5 }); G.part('band', 'PLUM', loft(J, [[.8, 0, 6.15, 5.15], [2.4, 0, 6, 5.05]]), { step: .5 }); }
function boater(G, b, m = 'STRAW', ribbon = 'NIGHT', tip = -8) { const J = frame(b.D(-.4, 0, 8.6), turn(0, tip, 0, b.D.T)); G.part('hat', m, loft(J, [[-.4, 0, 9.2, 8], [.5, 0, 9.1, 7.9]]).own(J(0, 0, 2.4), 8, loft(J, [[.3, 0, 5.9, 5], [4.4, 0, 5.6, 4.7]]).ops[0][0], .2), { step: .5 }); G.part('band', ribbon, loft(J, [[.7, 0, 6.15, 5.25], [2.4, 0, 6.05, 5.15]]), { step: .5 }); }
function bonnet(G, b, m, ribbon) { const J = frame(b.D(-1, 0, 9.4), turn(0, 10, 0, b.D.T)); G.part('hat', m, loft(J, [[-.5, .4, 6.6, 5.8], [.5, .3, 6.3, 5.5]]).own(J(-.6, 0, 2.6), 7, loft(J, [[.2, -.4, 4.7, 4.2], [3.8, -.8, 3.9, 3.4], [5, -.9, 2.6, 2.4]]).ops[0][0], .4), { step: .5 }); G.part('band', ribbon, new Solid(.6).egg(J(-3.6, 0, 3.2), [1.7, 2.2, 2.6], J.T).bone(J(-3.8, .6, 4.4), J(-5.4, 1, 7.6), 1.1, .5), { step: .5 }); }
const folds = (n, deep, hem, top) => (q, u) => { const k = Math.max(0, (top-u)/(top-hem)); return deep*k*(.5+.5*Math.sin(q*n+Math.sin(q*3+1)*1.3)); };

/** a lady of the 1880s: narrow waist, bustle, the skirt down to the grass */
export function lady(name, { dress = 'PLUM', skirt = dress, arms, sun, hat = 'STRAW', ribbon = 'RED', hair = 'HAIR', chest = [0, 1, 0], head = [0, 3, 0], extra } = {}) {
  const G = group(name), b = stand({ man: false, chest, head, arms }); headOf(G, b, { hair, bun: true });
  G.part('bodice', dress, loft(b.C, BUST).bone(b.C(-.5, -8, 19), b.C(-.5, 8, 19), 3, 3, 1.6), { step: .6 }); sleeves(G, b, dress, [3.2, 2.4, 1.8]); hands(G, b);
  G.part('skirt', skirt, loft(frame([0, 0, 0], turn()), [[.4, -4.6, 18.5, 14.6], [12, -3.6, 15.6, 13], [28, -3, 12.6, 11.2], [42, -3.6, 11.4, 10], [52, -4.4, 11, 9], [58, -2.6, 8.4, 7.5], [62.4, -.3, 5.4, 6.4]], { relief: folds(9, .13, 0, 56) }), { step: .7 });
  G.part('drape', dress, loft(frame([0, 0, 0], turn()), [[34, -5.8, 12.6, 11.4], [44, -5, 12, 10.6], [54, -4.4, 10.8, 9.2], [60, -1.4, 7, 7.2], [63, -.2, 5.5, 6.5]], { relief: (q, u) => .035*Math.sin(q*2+u*.9) }).keep((x, y, z) => z-38-(x*.5)-4), { step: .7 });
  G.part('collar', 'LINEN', loft(b.C, [[22.4, -.75, 3.2, 3.2], [24.2, -.6, 3, 3]]), { step: .5 }); bonnet(G, b, hat, ribbon); if (sun) parasol(G, ...sun); extra?.(G, b); return G;
}
/** a gentleman: frock coat to the knee, trousers, top hat, a cane */
export function gentleman(name, { cane = true, beard = true } = {}) {
  const G = group(name), R = { hand: [13, -10.5, 47], pole: [-1, -.3, -.2], dir: [.8, 0, -.6] }, b = stand({ chest: [0, -1, 0], head: [0, 2, 0], arms: { R, L: { hand: [2.4, 11, 49.6], pole: [-1, .2, 0] } }, legs: { R: { foot: [5.4, -4.4, 4] }, L: { foot: [-6, 4.4, 4.6] } } }); headOf(G, b, { beard });
  legs(G, b, 'GREY', 'BOOT', .92); G.part('coat', 'COAT', loft(b.C, CHEST).bone(b.C(-.6, -9, 18.8), b.C(-.6, 9, 18.8), 3.4, 3.4, 1.8), { step: .6 });
  G.part('skirt', 'COAT', loft(frame([0, 0, 0], turn()), [[31, -1.8, 9.4, 10.6], [40, -1.4, 8.8, 10.2], [52, -.6, 7.8, 9.4], [60, 0, 6.6, 8.1], [64, .1, 6.4, 7.9]], { relief: folds(5, .07, 30, 56) }), { step: .7 });
  sleeves(G, b, 'COAT', [3.8, 3, 2.4]); hands(G, b); G.part('collar', 'LINEN', loft(b.C, [[21.6, -.6, 3.8, 3.8], [24, -.3, 3.4, 3.4]]), { step: .5 }); topHat(G, b); if (cane) G.part('cane', 'WOOD', new Solid(.3).bone([15.4, -10.5, 48], [19, -10.8, .8], .8), { step: .6, weight: 1.5 }); return G;
}
/** she sits on the grass, her legs to one side under the dress */
export function sitter(name) {
  const G = group(name), arms = { R: { hand: [13.4, -8.4, 27], pole: [-.6, -.7, -.8], dir: [.3, .3, .9] }, L: { hand: [18, 3.4, 16.5], pole: [-.7, .8, -.5], dir: [.9, -.4, -.1] } }, b = stand({ man: false, hip: [0, 0, 7.6], pelvis: [0, -4, 0], chest: [0, 5, 0], head: [0, 9, 0], arms }); headOf(G, b, { hair: 'AUBURN', bun: true });
  G.part('bodice', 'ROBE', loft(b.C, BUST).bone(b.C(-.5, -8, 19), b.C(-.5, 8, 19), 3, 3, 1.6), { step: .6 }); sleeves(G, b, 'ROBE', [3.3, 2.5, 1.9]); hands(G, b);
  const S = new Solid(5).egg([-1, 0, 8.4], [10.5, 11, 9.4]).bone([4, -5, 8], [24, -5, 9], 7.2, 6).bone([4, 6, 7], [25, 7, 6.4], 7, 5.4).bone([25, -4, 7], [32, 8, 3.4], 5, 3.2).egg([10, 2, 2.6], [26, 18, 3.6]).keep((x, y, z) => z-.3).relief((x, y, z) => .55*Math.sin(Math.atan2(y-1, x-2)*11+z*.2)*Math.min(1, Math.max(0, (13-z)/8))); G.part('skirt', 'ROBE', S, { step: .7 });
  G.part('collar', 'LINEN', loft(b.C, [[22.4, -.75, 3.2, 3.2], [24.2, -.6, 3, 3]]), { step: .5 }); bonnet(G, b, 'STRAW', 'BLUE'); parasol(G, [13.9, -7.6, 29], [-.58, -.05, .82], 43, 21); G.part('book', 'LINEN', new Solid(.3).box([21.8, 1.6, 17.6], turn(20, -28, 0), [3.6, 4.6, .6], .3), { step: .5 }); return G;
}
/** he leans back on one straight arm, one knee up, the other hand on it */
export function rower(name) {
  const G = group(name), b = stand({ hip: [0, 0, 6.8], pelvis: [0, -34, 0], chest: [0, -33, 0], head: [0, -6, 0], arms: { L: { hand: [-29, 13, 2.2], pole: [-1, .3, .1], dir: [-.75, .3, -.5] }, R: { hand: [19, -6, 27.6], pole: [-.2, -.5, -1], dir: [.8, 0, -.5] } }, legs: { R: { foot: [27, -5, 4], pole: [0, 0, 1] }, L: { foot: [46, 6, 3.4], pole: [0, .2, 1], toe: [.45, .2, .87] } } });
  headOf(G, b, {}); legs(G, b, 'LINEN', 'BOOT', .95); G.part('hips', 'LINEN', loft(b.P, [[-5.4, 0, 6, 7.6], [0, 0, 6.8, 9], [6, 0, 6.4, 8.5], [10, 0, 6.2, 8]], { cap: 2 }), { step: .7 }); G.part('shirt', 'BLUE', loft(b.C, CHEST).bone(b.C(-.6, -9, 18.8), b.C(-.6, 9, 18.8), 3.4, 3.4, 1.8), { step: .6 }); G.part('belt', 'RED', loft(b.P, [[7.6, 0, 6.6, 8.3], [10.4, .1, 6.6, 8.3]]), { step: .5 });
  sleeves(G, b, 'BLUE', [3.8, 3, 2.3], 1); hands(G, b); boater(G, b, 'STRAW', 'NIGHT', 8); return G;
}
