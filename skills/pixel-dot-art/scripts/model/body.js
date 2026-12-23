// A body for reference models: a skeleton that is posed, and the volumes that sit on it. Nothing here is a rule for how people look:
// every measure can be changed for a figure, and an animal or a machine is built from `Solid` in the same way.
import { Solid, add, sub, mix, unit, perp, cross, dot, len, turn, out, frame, reach } from 'solid';

/** measures in dots; pass your own to `pose` for another build (a child, a giant, a figure with a big head) */
export const SIZES = { thigh: 17.6, shin: 16.8, upper: 14.6, fore: 13.6, hips: 4.9, shoulders: 10.4, spine: 18.4, neck: 10.6, heel: 5, ankle: 5.4 };

/** The skeleton. Say where the weight is and what the hands and feet touch; knees and elbows follow.
 *  pelvis: [[f, s, u], [yaw, bow, tilt]]    chest: [yaw, bow, tilt] of the rib cage    bend: [f, s] how far the chest leans off the pelvis
 *  feet: { R: [f, s, u, yaw, heel up], L: ... } the ball of each foot    look: [yaw, bow, tilt] of the head    lift: { R, L } a raised shoulder
 *  hands: { R: { at, pole }, L: ... } is filled by `hold`: the arm is solved when its hand is known. */
export function pose(Q, sizes = {}) {
  const m = { ...SIZES, ...sizes }, P = frame(Q.pelvis[0], turn(...Q.pelvis[1])), bend = Q.bend ?? [0, 0];
  const C = frame(add(P.at, [bend[0], bend[1], m.spine]), turn(...Q.chest)), mid = frame(mix(P(1, 0, 5), C(1, 0, -7), .5), turn(...[0, 1, 2].map((i) => (Q.pelvis[1][i]+Q.chest[i])/2)));
  const neck = C(1.6, 0, 10.4), H = frame(add(neck, out(turn(Q.look[0]*.4, Q.look[1]*.5), [2, 0, m.neck])), turn(...Q.look)), b = { Q, m, P, C, mid, neck, H, shoulder: {}, leg: {}, hand: {} };
  for (const [k, s] of [['R', -1], ['L', 1]]) {
    b.shoulder[k] = add(C(-.2, s*m.shoulders, 6.6), [0, 0, Q.lift?.[k] ?? 0]);
    const F = Q.feet[k], hip = P(0, s*m.hips, -1), T0 = turn(F[3]), foot = frame(add([F[0], F[1], F[2]], out(T0, [3.6, 0, 0])), turn(F[3], F[4] ?? 0));
    const ankle = foot(-m.heel, 0, m.ankle), [knee] = reach(hip, ankle, m.thigh, m.shin, Q.knees?.[k] ?? out(T0, [1, 0, .12])), shin = unit(sub(knee, ankle));
    b.leg[k] = { hip, knee, ankle, foot, shin, back: perp(out(T0, [-1, 0, 0]), shin) };
  }
  return b;
}

/** A hand closed round a stick. at: middle of the stick inside the fist; axis: the way the stick runs (thumb end); wrist: the way from the hand to the wrist; r: how thick the stick is.
 *  Solves the arm as well: b.hand[k] = { S, el, wr, gaps, axis }. `gaps`: lines between the fingers, to be laid as marks. */
export function hold(b, k, { at, axis, wrist, pole, r = 1.5, size = 1 }) {
  const right = k === 'R', a = unit(axis), w = perp(wrist, a), c = right ? cross(a, w) : cross(w, a), J = (x, y, z) => add(add(add(at, a, x*size), c, y*size), w, z*size), S = new Solid(.9), pad = r/size+1.1;
  S.box(J(-.2, pad+.9, .9), [a, c, w], [3.7*size, 1.35*size, 3*size], 1.1*size).bone(J(-2, pad-.2, 3.4), J(1.6, pad-.1, 3.4), 1.7*size);
  for (let i = 0; i < 4; i++) {
    const x = 2.7-i*1.85, l = [1, 1.08, 1.02, .86][i], q = (1.08-(i === 3 ? .12 : 0))*size, K = [[x, pad+.9, -2], [x, -.2, -pad-1.15*l], [x-.05, -pad-.25, -.9], [x-.1, -pad*.72, 1.7]].map((v) => J(...v));
    S.egg(K[0], 1.3*size, undefined, .7); for (let j = 0; j < 3; j++) S.bone(K[j], K[j+1], q, q*.94, .25);
  }
  S.path([J(1.8, pad+.3, 3.2), J(3.7, -.4, 2.9), J(4, -pad-.5, .7), J(3.2, -pad-.7, -1.3)], 1.75*size, 1.15*size, .7);            // the thumb lies over the fingers
  const gaps = [1.78, -.07, -1.92].map((x) => [J(x, pad+.6, -3.2), J(x, 0, -pad-2.1), J(x, -pad, -pad-.6), J(x, -pad-1.4, -.8), J(x, -pad-1, 1.4)]);
  return arm(b, k, { S, gaps, axis: a, wrist: J(-.3, pad+.1, 5), pole });
}
/** An open hand. at: middle of the palm; fingers: the way they point; back: the way the back of the hand looks; curl: 0 flat .. 1 half closed; spread in dots */
export function open(b, k, { at, fingers, back, pole, curl = .3, spread = .5, size = 1 }) {
  const w = unit(fingers), n = perp(back, w), a = k === 'R' ? cross(w, n) : cross(n, w), J = (x, y, z) => add(add(add(at, a, x*size), n, y*size), w, z*size), S = new Solid(.9), gaps = [];      // a: toward the thumb
  S.box(J(0, 0, -.4), [a, n, w], [3.5*size, 1.3*size, 3*size], 1.1*size);
  for (let i = 0; i < 4; i++) {
    const x = 2.7-i*1.8, l = [4.2, 4.8, 4.5, 3.6][i], z = x+(1.5-i)*spread*.6, q = [1.02, 1.02, 1, .88][i]*size, c = curl*1.2;
    S.path([J(x, .2, 1.8), J(mid(x, z, .5), .2-l*.2*c, 1.8+l*.55), J(z, .2-l*.75*c, 1.8+l*(1.05-.2*c)), J(z+(1.5-i)*spread*.3, .2-l*1.3*c, 1.8+l*(1.45-.55*c))], q, q*.82, .25);
    if (i) gaps.push([J(x+.9, 1, 1.2), J(mid(x, z, .5)+.9, 1-l*.2*c, 1.8+l*.5), J(z+.9, 1-l*.7*c, 1.8+l*(1-.2*c))]);
  }
  S.path([J(2.2, -.4, -2), J(4.4, -1, 0), J(5.2, -1.2, 2.4)], 1.5*size, .95*size, .8);
  return arm(b, k, { S, gaps, axis: w, wrist: J(0, 0, -4.6), pole });
}
const mid = (a, b, t) => a+(b-a)*t;
function arm(b, k, h) { [h.el, h.wr] = reach(b.shoulder[k], h.wrist, b.m.upper, b.m.fore, h.pole ?? [-.3, k === 'R' ? -.8 : .8, -.5]); return b.hand[k] = h; }

/** the muscles of an arm from the shoulder to the wrist; girth: 1 = strong */
export function armForm(b, k, girth = 1) {
  const sh = b.shoulder[k], { el, wr } = b.hand[k], inner = unit(add(mix(sh, wr, .5), el, -1)), T = (p, q) => { const x = unit(sub(q, p)), y = perp(inner, x); return [x, y, cross(x, y)]; };
  const U = T(sh, el), F = T(el, wr), S = new Solid(1.6), at = (p, q, t, i, h, X) => add(add(mix(p, q, t), X[1], i), X[2], h), g = girth;
  S.bone(sh, el, 3.5*g, 2.7*g).egg(at(sh, el, .54, 1.5, 0, U), [5.6, 2.9*g, 3.1*g], U).egg(at(sh, el, .46, -1.5, 0, U), [6, 2.7*g, 3*g], U);
  S.bone(el, wr, 2.7*g, 1.95*g).egg(at(el, wr, .3, .7, .9, F), [5.6, 2.9*g, 2.5*g], F).egg(at(el, wr, .34, -.7, -.7, F), [5.4, 2.5*g, 2.5*g], F);
  return S.egg(add(el, inner, -1.3), 2.1*g, undefined, 1.1);
}
/** rib cage, chest, back and belly; girth scales it sideways and in depth */
export function trunkForm(b, girth = 1) {
  const { C, P, mid: M, neck, shoulder: sh } = b, g = girth, S = new Solid(4);
  S.egg(C(-.3, 0, .4), [7*g, 9.9*g, 10], C.T); for (const s of [-1, 1]) S.egg(C(4*g, s*4.1*g, 3.2), [3.9*g, 4.7*g, 3.9], C.T, 2.5).egg(C(-3.9*g, s*4.6*g, 2.6), [3.6*g, 5*g, 6.4], C.T);
  S.egg(M(1.5*g, 0, 0), [7.9*g, 9*g, 8], M.T).egg(P(0, 0, .6), [6.7*g, 8.7*g, 6], P.T); for (const k of ['R', 'L']) S.bone(neck, sh[k], 3, 3.8*g).egg(sh[k], 4.6*g); return S;
}
/** both legs with the seat, wide enough for cloth; girth 1 = loose trousers. only: 'R' or 'L' for one leg, so that the far one can be painted darker */
export function legForm(b, girth = 1, only) {
  const S = new Solid(2.4), g = girth;
  for (const { hip, knee, ankle, back } of only ? [b.leg[only]] : Object.values(b.leg)) S.bone(hip, mix(hip, knee, .55), 6.5*g, 5.6*g).bone(mix(hip, knee, .5), knee, 5.7*g, 4.5*g).egg(add(knee, back, -.6), 4.5*g).bone(knee, mix(knee, ankle, .4), 4.4*g, 4.6*g)
    .egg(add(mix(knee, ankle, .3), back, 1.4), 4.1*g).bone(mix(knee, ankle, .4), mix(knee, ankle, .72), 4.6*g, 4.3*g);
  return S.egg(b.P(0, 0, 0), [6.9*g, 8.9*g, 6.3], b.P.T);
}
/** a boot with a sole, a heel and a shaft of `high` dots */
export function bootForm(b, k, high = 6.4) {
  const { foot: J, ankle, shin } = b.leg[k], S = new Solid(1.4);
  S.box(J(-1.9, 0, .9), J.T, [6.6, 3.1, .9], .7).egg(J(1.8, 0, 2.5), [4, 3.3, 2.8], J.T).bone(J(-3.6, 0, 4.6), J(1.4, 0, 3), 3.4, 2.7).egg(J(-5.8, 0, 3), [2.9, 2.9, 3.2], J.T).bone(ankle, add(ankle, shin, high), 3.7, 4.7);
  return S.cut(new Solid().box(J(-3.6, 0, -.2), J.T, [1.3, 4, .8], .2), .4);
}
/** A head: skull, cheek bones, brow, jaw, nose, ears, with hollows for the eyes. Bring your own numbers for another face.
 *  Returns { S, marks: eyes, nose, brows, mouth, crown } so that the face can be laid by hand on the right dots. */
export function headForm(b, { skull = [8.3, 7.3, 8], jaw = [5.6, 5.5, 6.2], cheeks = 2.3, brow = 1.5, nose = 1.35, ears = true, eyes = 3.1 } = {}) {
  const { H } = b, S = new Solid(2), T = H.T;
  S.egg(H(-.2, 0, 1.8), skull, T).egg(H(3, 0, -3.8), jaw, T).bone(H(6.6, -3.2, 2.5), H(6.6, 3.2, 2.5), brow, brow, 1.4);
  for (const s of [-1, 1]) S.egg(H(5.3, s*4, -1.6), cheeks, T, 1.5).egg(H(9.2, s*eyes, .3), [2.2, 1.9, 1.35], T, 1, true).egg(H(6.3, s*eyes, .3), 1.6, T, .1);
  S.bone(H(7.5, 0, 1.6), H(9.9, 0, -2), nose*.6, nose, 1); for (const s of [-1, 1]) { S.egg(H(8.9, s*nose*.92, -2.4), nose*.74, T, .7); if (ears) S.egg(H(-.8, s*(skull[1]-.1), -.6), [1.7, .9, 2.5], T, .5); }
  return { S, marks: { eyes: [-1, 1].map((s) => H(8.2, s*eyes-.2, .3)), nose: H(10.8, 0, -1.9), brows: [-1, 1].map((s) => [H(8.6, s*1.5, 2.1), H(7.2, s*5, 3.6)]), mouth: H(9, 0, -5.9), crown: H(0, 0, skull[2]+1.8) } };
}
export const neckForm = (b, r = 4.2) => new Solid(2).bone(b.C(-.4, 0, 9), b.H(-1.4, 0, -5), r, r-.2);

/** Relief for cloth over a body: soft waves around the places where it is pulled. Each: [middle, direction across the folds, distance between them, depth, how far they reach] */
export const folds = (list) => (x, y, z) => { let d = 0; for (const [c, dir, w, a, far] of list) { const v = [x-c[0], y-c[1], z-c[2]], e = len(v)/far; if (e < 1) d += a*Math.sin(dot(v, unit(dir))/w*6.283)*(1-e*e); } return d; };
/** a closed ring of points round a body part: J = frame, radii forward and sideways, at height u */
export const ring = (J, rf, rs, u, n = 24) => [...Array(n+1)].map((_, i) => { const a = i/n*2*Math.PI; return J(Math.cos(a)*rf, Math.sin(a)*rs, u); });
/** axes [across, across, along] for a drum that sits on a limb running along `dir` */
export const along = (dir, side = [1, 0, 0]) => { const d = unit(dir), a = perp(Math.abs(dot(unit(side), d)) > .95 ? [0, 0, 1] : side, d); return [a, cross(d, a), d]; };
