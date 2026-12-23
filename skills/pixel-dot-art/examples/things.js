// Reference models of single subjects: a smith, a knight, a slime and items. `dot.py model things.js` builds them, things.py draws them.
// All numbers are dots of the finished picture, [f, s, u] = forward, to its own left, up; the floor is u = 0.
import { Solid, add, sub, mix, unit, perp, cross, dot, len, turn, out, frame, drape, boxes, rnd } from 'solid';
import { pose, hold, armForm, trunkForm, legForm, bootForm, headForm, neckForm, folds, ring, along } from 'body';
import { group, place, flat } from 'scene';

// ---- the smith -------------------------------------------------------------------------------------------------------------
const SMITH = {
  lift: { pelvis: [[-4, 0, 33.6], [-12, 3, 3]], chest: [-32, 0, -12], bend: [1.4, -1.4], feet: { R: [-16, -10, 0, -38, 0], L: [14, 8.5, 0, 8, 0] }, look: [-34, 10, 3], lift: { R: 1.8 }, wind: [-.10, 0, 0],
    R: { at: [-11, -22.5, 77], axis: [-.62, .34, .66], wrist: [.45, -.15, -.9], pole: [.25, -1, .1] }, L: { at: [23.5, 5.5, 41], pole: [-.4, .6, -.7] } },
  blow: { pelvis: [[2.5, 0, 31.6], [6, 13, -2]], chest: [14, 33, 9], bend: [8, 1], feet: { R: [-18, -9, 0, -14, 34], L: [15, 8.5, 0, 8, 0] }, look: [-20, 24, 0], wind: [-.16, 0, .03],
    R: { at: [26, -10.5, 44.8], axis: [.95, .27, .06], wrist: [-.5, -.45, .62], pole: [-.25, -1, .12] }, L: { at: [24, 8, 41], pole: [-.3, .8, -.5] } },
};
const WORK = [43.5, -2, 37.6];                                     // the hot iron on the anvil: both hands and the eyes are about this point

export function smith(name = 'lift') {
  const Q = SMITH[name], b = pose(Q), { P, C, mid, H, shoulder: sh, leg, hand } = b, G = group('smith'), { part, marks } = G, tong = unit(sub(WORK, Q.L.at));
  hold(b, 'R', { ...Q.R, r: 1.5 }); hold(b, 'L', { ...Q.L, axis: tong, wrist: [-.62, .1, .7], r: 1.1 });
  const trunk = trunkForm(b), both = ['R', 'L'];

  // legs
  for (const k of both) {
    const { foot: J, ankle, shin } = leg[k], st = J(-3.3, 0, 4.8);
    part('boot'+k, 'HIDE', bootForm(b, k)); part('cuff'+k, 'HIDE', new Solid(1).drum(add(ankle, shin, 7), along(shin, J.T[0]), 5.4, 1.4, .8));
    part('strap'+k, 'DARK', new Solid(.4).drum(st, along(add(shin, J.T[0], .9), J.T[1]), 3.95, .75, .4), { weight: 1.3 });
  }
  const pleats = folds(both.flatMap((k) => { const g = leg[k], th = unit(sub(g.hip, g.knee)); return [[mix(g.knee, g.ankle, .66), add(g.shin, [0, k === 'R' ? -1 : 1, 0], .35), 5.2, .75, 9], [g.knee, add(th, g.shin, .3), 6, .55, 8], [g.hip, add(th, [0, 1, 0], .5), 7, .5, 9]]; }));
  const legs = legForm(b).relief(pleats); for (const k of both) part('trousers'+k, 'DENIM', legForm(b, 1, k).relief(pleats));

  // arms and hands
  for (const k of ['L', 'R']) { part('arm'+k, 'SKIN', armForm(b, k)); part('hand'+k, 'SKIN', hand[k].S, { step: .32 }); marks['fingers'+k] = hand[k].gaps; }

  // shirt: folds run from the raised arm to the waist, and across the belly where he bends
  const pull = unit(sub(sh.R, P(3, 7, 3))), shirt = new Solid(1.2).over(trunk, .5), spine = unit(sub(C.at, P.at));
  shirt.relief(folds([[C(1, -7, -4), perp([0, .6, 1], pull), 7, .55, 13], [mid(-1, -6, -1), name === 'blow' ? spine : [.3, .5, 1], name === 'blow' ? 4.6 : 6, name === 'blow' ? .8 : .45, 11], [C(-5, 0, -2), [.3, 1, .4], 8, .5, 12]]));
  part('shirt', 'LINEN', shirt);
  for (const k of both) {
    const e = mix(sh[k], hand[k].el, .56), d = unit(sub(hand[k].el, sh[k])), side = perp([.3, .2, 1], d);
    part('sleeve'+k, 'LINEN', new Solid(1.5).egg(sh[k], 5.5).bone(sh[k], e, 5.5, 4.9).relief(folds([[mix(sh[k], e, .55), add(d, side, .5), 5, .6, 8]]))); part('roll'+k, 'LINEN', new Solid(.6).drum(e, along(d, side), 5.3, 1.5, .9));
  }

  // apron: a cloth that is really hung on him, tied at the straps and at the waist
  const body = new Solid(.5).over(trunk, .9).over(legs, .2);
  part('apron', 'HIDE', drape({ rows: 34, cols: 19, body, gap: .8, wind: Q.wind, steps: 380, held: (i, j) => (j === 0 && (i < 3 || i > 15)) || (j === 13 && (i < 2 || i > 16)),
    at: (q, t) => {
      const j = t*33, g = j/13; if (j > 13) { const v = (j-13)/20; return add(P(10.6-6.2*q*q*(1-v), q*(11.2+3.4*v), 3), [0, 0, 1], -21*v); }
      const T = g < .5 ? C.T : P.T; return add(add(mix(C(9.6, 0, 5.4), P(10.2, 0, 3), g), T[1], q*(5.2+6*Math.min(1, g*1.5))), T[0], -q*q*(1.6+4.6*g));
    } }), { two: true });
  for (const [k, s] of [['R', -1], ['L', 1]]) part('brace'+k, 'DARK', new Solid(.5).path([C(9.4, s*4.2, 5), C(8.6, s*4.4, 8), C(5, s*4, 11.6), C(.4, s*3.8, 12.4), C(-3.6, s*2.4, 11.4)], .85), { weight: 1.3 });
  part('tie', 'DARK', new Solid(.5).path([...Array(13)].map((_, i) => { const a = (-150+i*25)*Math.PI/180; return P(Math.cos(a)*(Math.cos(a) > 0 ? 10.6 : 7.8), Math.sin(a)*10.3, 3+Math.cos(a)*.4); }), .9));
  part('knot', 'DARK', new Solid(.6).egg(P(-7.6, -3, 3.2), 1.4).path([P(-7.8, -3, 3), P(-9.6, -4, -1), P(-9.8, -4.6, -5)], .9, .7).path([P(-7.8, -3, 3), P(-9.4, -1.6, -1), P(-9.2, -1, -4)], .9, .7));

  // head, beard, head scarf
  const h = headForm(b, { ears: false }), beard = new Solid(1.6), tash = new Solid(.7), brow = new Solid(.4); part('neck', 'SKIN', neckForm(b)); part('head', 'SKIN', h.S, { step: .4 }); Object.assign(marks, h.marks);
  for (const s of [-1, 1]) {
    beard.path([H(-.2, s*6.9, .4), H(1.2, s*6.6, -4), H(4.4, s*4.6, -8)], 1.3, 3); tash.path([H(9.3, s*.5, -4), H(8.6, s*2.8, -4.7), H(6.9, s*4.7, -6.8)], 1.5, .6); brow.bone(H(8.4, s*1.4, 2.1), H(6.9, s*5, 3.3), .95, .65);
  }
  beard.egg(H(5, 0, -8), [4.4, 5, 4.4], H.T); for (const [f, s, u, r] of [[6.6, 0, -16.6, 2.5], [6, 2.9, -15.4, 2.3], [6, -2.9, -15.4, 2.3], [4, 5.3, -13, 2.1], [4, -5.3, -13, 2.1], [1.4, 6.6, -9.4, 1.8], [1.4, -6.6, -9.4, 1.8]]) beard.bone(H(f*.72, s*.86, -8+Math.abs(s)*.35), H(f, s, u), r, .45, .8);
  part('brows', 'BEARD', brow, { step: .3, weight: 2.2 }); part('beard', 'BEARD', beard.egg(H(9.6, 0, -6), [1.3, 1.6, .8], H.T, .6, true), { step: .45 }); part('tash', 'BEARD', tash, { step: .35 });
  const cap = new Solid(1).egg(H(-.3, 0, 2.6), [9, 8, 8.2], H.T).keep((x, y, z) => { const v = sub([x, y, z], H.at); return dot(v, H.T[2])-4.1-.02*dot(v, H.T[0]); });
  cap.relief((x, y, z) => { const v = sub([x, y, z], H(-8.4, 0, 4)), a = Math.atan2(dot(v, H.T[1]), dot(v, H.T[2])), r = len(v); return r > 3 ? .42*Math.sin(a*9)*Math.max(0, 1-r/17) : 0; });      // creases run to the knot
  part('cap', 'RED', cap); part('rim', 'RED', new Solid(.5).path(ring((f, s, u) => H(f-.3, s, u), 8.9, 8, 4.5), 1.05));
  const w = Q.wind[0]*10, blown = (f, s, u, k) => add(H(f, s, u), [w*k, 0, 0]);
  part('scarf', 'RED', new Solid(.6).egg(H(-9.2, -1, 4.6), 1.9).path([H(-9.6, -1.2, 4.4), blown(-13, -2.6, 3, 1), blown(-16, -3, .4, 2)], 1.4, 1.2).path([H(-9.6, -1.4, 4), blown(-11.8, -3, .4, .7), blown(-13.4, -3.6, -3.6, 1.4)], 1.4, 1.1));

  // hammer and tongs follow the hands
  const a = hand.R.axis, tip = (k) => add(Q.R.at, a, k), face = Math.abs(a[2]) > .4 ? perp(cross([0, 1, 0], a), a) : perp([0, 0, -1], a), HT = [face, cross(a, face), a];
  part('haft', 'WOOD', new Solid(.5).bone(tip(-7), tip(23), 1.6, 1.25).bone(tip(-7), tip(-5), 1.9, 1.7), { weight: 1.3 });
  part('hammer', 'IRON', new Solid(.5).box(tip(21.5), HT, [6.4, 3.3, 3.3], .7).box(add(tip(21.5), face, 6), HT, [1.3, 3.8, 3.8], .8, .6).box(add(tip(21.5), face, -6.2), HT, [1.1, 3.6, 3.6], .8, .6), { step: .45 });
  const side = perp([0, 1, 0], tong), y = (k, o, up = 0) => add(add(add(Q.L.at, tong, k), side, o), [0, 0, 1], up), L = len(sub(WORK, Q.L.at)), T = new Solid(.4).egg(y(L-9, 0, .5), 1.4);
  for (const s of [-1, 1]) T.path([y(0, s*1.1), y(6, s*.9), y(L-9, -s*.1), y(L-5, -s*1.7), y(L+1, -s*.8)], .75, .8); part('tongs', 'STEEL', T, { step: .4, weight: 1.7 });
  return G;
}

/** the anvil on its log, with the work lying on it */
export function anvil(at = [46, -3, 0]) {
  const G = group('anvil'), { part } = G, J = frame(at, turn(-14)), T = J.T, A = new Solid(1.5), log = new Solid(.6).drum(J(0, 0, 9.4), T, (h) => 11.2+Math.max(0, -h-5)*.28, 9.4, .5);
  log.relief((x, y, z) => { const v = sub([x, y, z], at), a = Math.atan2(dot(v, T[1]), dot(v, T[0])); return z > 18 || Math.hypot(v[0], v[1]) < 9 ? 0 : .45*Math.sin(a*13+Math.sin(z*.3+a*5)*1.2)+.3*Math.sin(a*29+z*.2); });
  part('log', 'WOOD', log); part('rings', 'PALE', new Solid(.4).drum(J(0, 0, 18.7), T, 10.3, .5, .3)); part('hoop', 'IRON', new Solid(.4).drum(J(0, 0, 13.4), T, 11.9, 1.3, .3));
  A.box(J(0, 0, 20.6), T, [7.4, 5.2, 1.6], .5).box(J(-5.4, 0, 20.4), T, [2.6, 6, 1.3], .5).box(J(5.4, 0, 20.4), T, [2.6, 6, 1.3], .5).drum(J(0, 0, 25), T, (h) => 3.4+h*h*.12, 4, .4, 2);
  A.box(J(-1.6, 0, 32.6), T, [9.4, 4.3, 3.4], .5, 1.6).box(J(-9.4, 0, 34), T, [4, 3.6, 2], .4, 2).bone(J(7, 0, 32.6), J(19.5, 0, 34.6), 3.6, .7, 1.2).box(J(8.4, 0, 33.2), T, [1.8, 3.6, 2], .4, .8); part('body', 'IRON', A, { step: .5 });
  part('iron', 'HOT', new Solid(.3).box(add(WORK, [0, 0, -.6]), turn(-26), [7.4, 1.4, 1], .4), { step: .4 });
  return G;
}

// ---- the knight --------------------------------------------------------------------------------------------------------------
/** He goes forward behind his sword, weight on the front foot; the shield covers his side and the cape is left behind. */
export function knight() {
  const Q = { pelvis: [[1, 0, 33], [14, 6, -2]], chest: [30, 9, 6], bend: [4.5, -.5], feet: { R: [15, -7, 0, -4, 0], L: [-15, 8, 0, 34, 26] }, look: [16, 6, -2], lift: { R: 1 } };
  const b = pose(Q, { shoulders: 9.6 }), { P, C, mid, H, neck, shoulder: sh, leg, hand } = b, G = group('knight'), { part, marks } = G, both = ['R', 'L'];
  const grip = [23, -13, 53], blade = unit([.52, -.16, .84]), cover = unit([.34, .94, .05]), arm2 = [9, 19, 44];
  hold(b, 'R', { at: grip, axis: blade, wrist: [-.85, .05, -.5], pole: [-.3, -.6, -.75], r: 1.3 }); hold(b, 'L', { at: arm2, axis: perp([.5, 0, .86], cover), wrist: [-.7, -.2, -.6], pole: [-.7, .5, -.5], r: 1.2 });
  const trunk = trunkForm(b, .92), axis = unit(sub(C.at, P.at));

  // legs in plate: thigh, knee, shin and foot are separate pieces that overlap downward
  for (const k of both) {
    const { hip, knee, ankle, foot: J, shin, back } = leg[k], th = unit(sub(hip, knee)), front = unit(add(th, shin).map((v, i) => v*0-back[i])), wing = k === 'R' ? [0, -1, 0] : [0, 1, 0];
    part('hose'+k, 'DARK', new Solid(1.5).bone(hip, knee, 5, 3.9).bone(knee, ankle, 3.7, 3)); part('thigh'+k, 'STEEL', new Solid(1).bone(mix(hip, knee, .2), mix(hip, knee, .84), 5.7, 4.7));
    part('shin'+k, 'STEEL', new Solid(1).bone(mix(knee, ankle, .2), mix(knee, ankle, .95), 3.7, 2.9).egg(add(mix(knee, ankle, .34), back, 1.1), [3.9, 3.7, 5.2], along(shin, J.T[0])));
    part('knee'+k, 'STEEL', new Solid(.8).egg(add(knee, front, 1), [4.4, 4.4, 4.2]).egg(add(knee, wing, 3.6), [3.2, 1.4, 3.6]).bone(add(knee, front, 3), add(knee, front, 5.8), 2.4, .8, 1.4));
    const S = new Solid(.7); for (let i = 0; i < 4; i++) S.egg(J(4.4-i*2.3, 0, 1.5+i*.42), [2.7, 3.1+(i === 1 ? .3 : 0), 2.3+i*.36], J.T, .3); part('foot'+k, 'STEEL', S.egg(J(-5, 0, 2.8), [3, 2.9, 3], J.T).bone(ankle, add(ankle, shin, 3), 3.3, 3.5).keep((x, y, z) => dot(sub([x, y, z], J.at), J.T[2])));
  }
  // the skirt of his tunic is pulled wide by the stride
  const skirt = new Solid(8); for (const k of both) { const g = leg[k]; skirt.bone(P(0, 0, 1), mix(g.hip, g.knee, .5), 8.2, 7.8); }
  const hem = (x, y, z) => z-(P.at[2]-10+1.1*Math.sin(x*.45+y*.3)); skirt.keep(hem).relief((x, y, z) => { const v = sub([x, y, z], P(0, 0, 14)), a = Math.atan2(v[1], v[0]), r = Math.hypot(v[0], v[1], v[2]); return Math.sin(a*11+Math.sin(a*3)*1.3)*Math.max(0, r-13)*.07; });
  part('skirt', 'BLUE', skirt);

  // breastplate, its lower rings, belt
  part('plate', 'STEEL', new Solid(1.5).over(trunk, .7).relief((x, y, z) => { const v = sub([x, y, z], C.at), q = Math.abs(dot(v, C.T[1])); return dot(v, C.T[0]) > 2 ? -.5*Math.max(0, 1-q/2.4) : 0; }).keep((x, y, z) => dot(sub([x, y, z], P(0, 0, 6.5)), axis)));
  const hoops = (n, r) => new Solid(.4).drum(P(.6, 0, 6.2-n*2.5), P.T, (h) => r-h*.35, 1.5, .5); part('hoop1', 'STEEL', hoops(0, 8.9)); part('hoop2', 'STEEL', hoops(1, 9.7)); part('belt', 'HIDE', new Solid(.4).drum(P(.6, 0, 1.2), P.T, 9.9, 1.2, .5)); marks.buckle = P(10.6, 1, 1.2);

  // arms: sleeve, elbow, forearm, glove
  for (const [k, s] of [['R', -1], ['L', 1]]) {
    const { el, wr } = hand[k], up = unit(sub(sh[k], el)), fore = unit(sub(wr, el));
    part('sleeve'+k, 'BLUE', new Solid(1).bone(sh[k], el, 4.3, 3.5)); part('fore'+k, 'STEEL', new Solid(.8).bone(mix(el, wr, .16), wr, 3.7, 2.7)); part('elbow'+k, 'STEEL', new Solid(.8).egg(el, 3.9).egg(add(el, [0, s, 0], 1.8), [2.6, 1.6, 2.6]));
    part('cuff'+k, 'HIDE', new Solid(.5).drum(mix(el, wr, .9), along(fore), (h) => 3.7+h*-.25, 1.9, .5)); part('hand'+k, 'HIDE', hand[k].S, { step: .32 }); marks['fingers'+k] = hand[k].gaps;
    const T = along(up, [1, 0, 0]), c = add(sh[k], up, .8), S = (r, o, z) => new Solid(.5).egg(add(add(c, up, z), [0, s, 0], .5), [r+.4, r, r*.86], T).keep((x, y, q) => dot(sub([x, y, q], add(c, up, o)), up));
    part('pauldronC'+k, 'STEEL', S(5.7, -7.4, -3.4)); part('pauldronB'+k, 'STEEL', S(6.4, -4.4, -1.4)); part('pauldronA'+k, 'STEEL', S(7, -1, .4));
  }
  // cape
  const load = new Solid(.5).over(trunk, 1.4).egg(sh.R, 6.6).egg(sh.L, 6.6).over(skirt, .4);
  const gust = (p) => { const k = Math.min(1, Math.max(0, (C.at[2]+10-p[2])/18)); return [-1.02-.42*Math.sin(p[2]*.21+p[1]*.16)*k, .10+.30*Math.sin(p[2]*.17+1)*k, .26*Math.sin(p[1]*.5+p[2]*.1)*k]; };
  part('cape', 'RED', drape({ rows: 38, cols: 27, body: load, gap: .9, weight: .042, wind: gust, steps: 520, held: (i, j) => j === 0, at: (q, t) => add(add(C(-5.4+Math.abs(q)*3.2-1.1*Math.cos(q*15)*Math.min(1, t*6), q*8.6, 10.4-Math.abs(q)*1.2), C.T[1], q*9*t), unit([-.6, .1, -.8]), 56*t) }), { two: true });
  part('scarf', 'RED', new Solid(1).path(ring(frame(add(neck, [-.4, 0, -.2]), turn(20, 14)), 6.4, 6.4, 0), 2.5).relief((x, y, z) => .4*Math.sin((x+y*.7+z*1.6)*1.1)));

  // head and hair: locks start at the crown and are blown back
  const h = headForm(b, { jaw: [5, 4.7, 5.6], cheeks: 2, brow: 1.2, nose: 1.05 }); part('neck', 'SKIN', neckForm(b, 3.7)); part('head', 'SKIN', h.S, { step: .4 }); Object.assign(marks, h.marks);
  const hair = new Solid(1.2).egg(H(-1.1, 0, 2.8), [9.2, 8.8, 9], H.T).cut(new Solid(1.2).egg(H(7, 0, -2.8), [6.4, 9.4, 6.6], H.T).egg(H(2.4, 0, -7.4), [7, 9.8, 6], H.T), .8);
  const at = (az, el, r = 1) => { const a = az*Math.PI/180, e = el*Math.PI/180; return H(-1.1+9.2*r*Math.cos(e)*Math.cos(a), 8.8*r*Math.cos(e)*Math.sin(a), 2.8+9*r*Math.sin(e)); };
  for (const [a0, e0, a1, e1, a2, e2, r, o] of [
    [30, 74, 34, 46, 46, 10, 2.5, 1.12], [4, 74, 12, 46, 26, 6, 2.6, 1.14], [-14, 72, -10, 44, 4, 8, 2.5, 1.12], [-40, 70, -36, 42, -30, 4, 2.4, 1.1], [68, 66, 70, 36, 70, -8, 2.4, 1.08], [-70, 64, -66, 36, -62, -8, 2.4, 1.08],     // over the forehead and temples
    [100, 60, 104, 26, 98, -16, 2.6, 1.1], [-100, 60, -104, 26, -98, -16, 2.6, 1.1], [128, 56, 134, 18, 138, -26, 2.8, 1.24], [-128, 56, -134, 18, -138, -26, 2.8, 1.24], [156, 52, 160, 12, 164, -34, 2.8, 1.34], [-156, 52, -160, 12, -164, -34, 2.8, 1.34], [180, 46, 180, 4, 178, -44, 2.8, 1.3],
    [140, 74, 148, 40, 154, 8, 2.8, 1.5], [-140, 74, -148, 40, -154, 8, 2.8, 1.5], [178, 80, 180, 48, 176, 26, 2.8, 1.56], [50, 84, 116, 70, 150, 44, 2.6, 1.34], [-50, 84, -116, 70, -150, 44, 2.6, 1.34]]) hair.path([at(a0, e0), at(a1, e1, 1.06), at(a2, e2, o)], r, .5, .5);
  part('hair', 'HAIR', hair, { step: .4 });

  // sword: grip, guard and a blade with a ridge
  const flatWay = unit(cross(blade, [.64, .77, .1])), BT = [flatWay, cross(blade, flatWay), blade], tip = (k) => add(grip, blade, k), B = new Solid(.1);
  B.own(tip(27), 23, (x, y, z) => { const v = sub([x, y, z], tip(5)), t = dot(v, blade), p = Math.abs(dot(v, BT[0])), q = Math.abs(dot(v, BT[1])), w = Math.min(2.9-t*.018, (44-t)*.55); return Math.max((p/Math.max(.2, w)+q/.95-1)*.85, -t, t-44); });
  part('blade', 'STEEL', B, { step: .24, weight: 1.3 }); part('grip', 'HIDE', new Solid(.3).bone(tip(-5), tip(4), 1.2)); part('guard', 'GOLD', new Solid(.5).bone(add(tip(4.6), flatWay, -6.4), add(tip(4.6), flatWay, 6.4), 1.15).egg(add(tip(4.6), flatWay, -6.6), 1.6).egg(add(tip(4.6), flatWay, 6.6), 1.6).egg(tip(-6), 2), { weight: 1.4 });
  marks.ridge = [tip(6), tip(26), tip(46)];

  // a round shield on the forearm
  const c = add(arm2, cover, 5), W = [perp([1, 0, 0], cover), null, cover]; W[1] = cross(cover, W[0]); const bowl = (r, up, h) => new Solid(.4).own(c, r+2, (x, y, z) => { const v = sub([x, y, z], add(c, cover, up-26)), t = dot(v, cover), q = len(v); return Math.max(Math.abs(q-26)-h, Math.hypot(dot(v, W[0]), dot(v, W[1]))-r, -t); });
  const shield = bowl(11.6, 0, .8), rim = new Solid(.4).hoop(add(c, cover, -2.6), W, 11.9, 1.25);
  part('shield', 'WINE', shield); part('rim', 'STEEL', rim, { weight: 1.3 }); part('boss', 'GOLD', new Solid(.5).egg(add(c, cover, .4), [2.9, 2.9, 2.2], W)); marks.shield = c; marks.studs = [...Array(8)].map((_, i) => { const a = (i+.5)*Math.PI/4; return add(add(add(c, cover, -.9), W[0], Math.cos(a)*8.6), W[1], Math.sin(a)*8.6); });
  return G;
}

// ---- a creature and items ------------------------------------------------------------------------------------------------------
/** a slime that has just landed: heavy below, spread at the foot, its tip still swinging back */
export function slime() {
  const G = group('slime'), { part, marks } = G, S = new Solid(5), J = frame([0, 0, 9], turn(0, 5, 5));
  S.egg(J(0, 0, 0), [15, 16.6, 9.6], J.T).egg(J(-.6, 0, 7), [11.4, 12.4, 10.6], J.T, 7).path([J(-1.6, 0, 16), J(-3, -2, 20), J(-4, -5.6, 21.6)], 4, 1.5, 4.5);
  for (const [a, r, w] of [[8, 14.5, 5], [52, 15.5, 6.2], [100, 17, 5], [150, 14, 6], [205, 14, 6], [255, 16.4, 5], [300, 17, 6.4], [338, 15, 4.4]]) S.egg([Math.cos(a*Math.PI/180)*r, Math.sin(a*Math.PI/180)*r, 1.7], [w, w, 2.6], undefined, 4);
  part('body', 'JELLY', S.keep((x, y, z) => z), { step: .6 }); marks.eyes = [-1, 1].map((s) => J(13, s*5.8, 5.2)); marks.mouth = J(15, 0, .6); marks.shine = J(5, -8.4, 13); return G;
}
export function apple() {
  const G = group('apple'), { part, marks } = G, J = frame([0, 0, 11.4], turn(20, 6, -9)), S = new Solid(4);
  S.egg(J(0, 0, 1.2), [11.8, 11.8, 10], J.T).egg(J(0, 0, -5), [8.6, 8.6, 6.4], J.T).cut(new Solid().egg(J(0, 0, 13), [5.4, 5.4, 6.2], J.T), 5);
  S.relief((x, y, z) => { const v = sub([x, y, z], J.at), a = Math.atan2(dot(v, J.T[1]), dot(v, J.T[0])), u = dot(v, J.T[2]); return .4*Math.cos(a*5)*Math.max(0, -u/9)+.3*Math.cos(a*5+.6)*Math.max(0, (u-3)/8); });
  part('fruit', 'RED', S); part('stem', 'WOOD', new Solid(.4).path([J(0, 0, 6), J(.4, .4, 11), J(-.6, 1.8, 15.4)], .9, 1.3), { weight: 1.4 });
  const L = frame(J(0, 1, 12), turn(82, -20, 26, J.T)), leaf = new Solid(.3).own(L(7, 0, 0), 10, (x, y, z) => { const v = sub([x, y, z], L.at), t = dot(v, L.T[0]), p = dot(v, L.T[1]), w = 4.3*Math.sin(Math.PI*Math.min(1, Math.max(0, t/14)))**.8, bend = .05*(t-6)**2*.5+Math.abs(p)*-.34; return Math.max(Math.abs(p)-w, Math.abs(dot(v, L.T[2])+bend)-.5, -t, t-14)*.8; });
  part('leaf', 'LEAF', leaf, { step: .35, weight: 1.3 }); marks.vein = [L(1, 0, .2), L(7, 0, 0), L(12.6, 0, -.9)]; marks.shine = J(6, -8, 5.6); return G;
}
/** a round flask that leans; what is in it stays level */
export function potion() {
  const G = group('potion'), { part, marks } = G, J = frame([0, 0, 12.4], turn(0, 0, 13)), T = J.T;
  part('flask', 'GLASS', new Solid(2.6).egg(J(0, 0, 0), 12.4).drum(J(0, 0, 14.6), T, (h) => 3.6+Math.max(0, h-2.2)*.5, 4.6, .4)); part('lip', 'GLASS', new Solid(.3).drum(J(0, 0, 19), T, 5.4, 1, .8)); part('cork', 'WOOD', new Solid(.3).drum(J(0, 0, 22.2), T, (h) => 3.4+h*.16, 2.8, .7));
  part('string', 'RED', new Solid(.4).path(ring(frame(J(0, 0, 13), T), 4.4, 4.4, 0), .9).path([J(4.4, -1.6, 13), J(6.2, -2.6, 9.6), J(7.4, -4, 7)], .8).path([J(4.4, -1.6, 13), J(7, -1, 10), J(9, -.4, 8.4)], .8), { weight: 1.4 });
  marks.level = [0, 0, 14.6]; marks.middle = J.at; marks.shine = J(8, -7, 5.4); return G;
}
export function mushroom() {
  const G = group('mushroom'), { part, marks } = G, grow = (tag, at, k, T) => {
    const J = frame(at, T), q = (f, s, u) => J(f*k, s*k, u*k), cap = new Solid(2*k).egg(q(0, 0, 15), [15*k, 15*k, 11.6*k], T).cut(new Solid().egg(q(0, 0, 6.6), [15.6*k, 15.6*k, 8*k], T), 1.6*k);
    part('stem'+tag, 'LINEN', new Solid(1.6).path([q(0, 0, 13), q(.4, .3, 7), q(0, 0, 1.6)], 3.5*k, 4.8*k).egg(q(0, 0, 1.6), [5.8*k, 5.8*k, 2.2*k], T)); part('ruff'+tag, 'LINEN', new Solid(.5).drum(q(0, 0, 10.4), T, (h) => 4.6*k-h*.9, 1.1*k, .4));
    const under = new Solid(.4).egg(q(0, 0, 14), [13.6*k, 13.6*k, 6*k], T).keep((x, y, z) => -dot(sub([x, y, z], q(0, 0, 13.6)), T[2])); under.relief((x, y, z) => { const v = sub([x, y, z], J.at), a = Math.atan2(dot(v, T[1]), dot(v, T[0])); return .5*Math.cos(a*26); }); part('gills'+tag, 'PALE', under, { step: .4 }); part('cap'+tag, 'RED', cap);
    const spots = [[25, 62, 3.4], [-52, 40, 3], [64, 34, 2.8], [8, 20, 2.4], [-14, 84, 2.2], [120, 50, 3], [-110, 46, 2.8], [-86, 16, 2], [40, 6, 1.6], [-26, 6, 1.7]].map(([a, e, r]) => { a *= Math.PI/180; e *= Math.PI/180; return [q(15*Math.cos(e)*Math.cos(a), 15*Math.cos(e)*Math.sin(a), 15+11.6*Math.sin(e)), r*k]; });
    part('spots'+tag, 'WHITE', new Solid(.1).over(cap, .55).keep((x, y, z) => Math.max(...spots.map(([c, r]) => r-Math.hypot(x-c[0], y-c[1], z-c[2])))), { step: .4 });
  };
  grow('', [0, 0, 0], 1, turn(0, 5, 7)); grow('2', [9, -20, 0], .5, turn(30, 4, -12)); marks.shine = [8, -7, 23]; return G;
}
/** an open chest, seen from a corner so that its depth shows */
export function chest() {
  const G = group('chest'), { part, marks } = G, D = 11, Wd = 17, Hh = 14, up = turn(), gold = new Solid(.15), planks = [], bands = [], lid = [];
  for (let j = 0; j < 3; j++) { const u = 2.5+j*4.7, h = 1.92; planks.push({ c: [D-1, 0, u], h: [1, Wd, h] }, { c: [-D+1, 0, u], h: [1, Wd, h] }, { c: [0, Wd-1, u], h: [D-.2, 1, h] }, { c: [0, -Wd+1, u], h: [D-.2, 1, h] }); }
  part('planks', 'WOOD', boxes(planks)); part('dark', 'SOOT', boxes([{ c: [0, 0, 6.8], h: [D-1.3, Wd-1.3, 6] }]), { weight: 1.9 });
  for (const s of [-1, 1]) for (const [c, h] of [[[D-.6, s*(Wd-2.6), 7], [1.2, 2.4, 7.4]], [[D-2.4, s*(Wd-.6), 7], [2.4, 1.2, 7.4]], [[-D+2.4, s*(Wd-.6), 7], [2.4, 1.2, 7.4]]]) bands.push({ c, h });
  bands.push({ c: [D-.8, 0, 13.6], h: [1.3, Wd+.4, 1.1] }, { c: [0, Wd-.8, 13.6], h: [D+.4, 1.3, 1.1] }, { c: [0, -Wd+.8, 13.6], h: [D+.4, 1.3, 1.1] }); part('bands', 'IRON', boxes(bands));
  // the lid: half a barrel, turned back on its hinge
  const LJ = frame([-D+.4, 0, Hh+.6], turn(0, -104)), arc = (r, i, n) => { const a = Math.PI*(i+.5)/n; return [D-.4-Math.cos(a)*r, Math.sin(a)*r*.82, a]; }, stave = (r, n, i, s, w, t) => { const [f, u] = arc(r, i, n), a = Math.PI*(i+.5)/n, T = turn(0, 90-a*180/Math.PI, 0, LJ.T); return [LJ(f, s, u), T, [t, w, r*Math.PI/n/2*.95]]; };
  const wood = new Solid(.1), iron = new Solid(.1), lining = new Solid(.1); for (let i = 0; i < 7; i++) { wood.box(...stave(10.6, 7, i, 0, Wd-.4, .8), .2); for (const s of [-1, 1]) iron.box(...stave(10.9, 7, i, s*(Wd-2.4), 2.3, 1.2), .2); }
  for (const s of [-1, 1]) lining.own(LJ(D-.4, s*(Wd-1.4), 5), 13, (x, y, z) => { const v = sub([x, y, z], LJ(D-.4, s*(Wd-1.4), 0)), f = dot(v, LJ.T[0]), u = dot(v, LJ.T[2]); return Math.max(Math.hypot(f, u/.82)-10.4, -u, Math.abs(dot(v, LJ.T[1]))-.9); });
  part('inside', 'SOOT', new Solid(.1).own(LJ(D-.4, 0, 5), 22, (x, y, z) => { const v = sub([x, y, z], LJ(D-.4, 0, 0)), r = Math.hypot(dot(v, LJ.T[0]), dot(v, LJ.T[2])/.82); const a = Math.atan2(dot(v, LJ.T[2])/.82, dot(v, LJ.T[0]))/Math.PI*5, seam = Math.max(0, 1-Math.abs(a-Math.round(a))*9); return Math.max(Math.abs(r-9-.35*seam)-.7, -dot(v, LJ.T[2]), Math.abs(dot(v, LJ.T[1]))-Wd+1); }), { step: .5 }); part('lid', 'WOOD', wood, { step: .5 }); part('ends', 'WOOD', lining, { step: .5 }); part('lidbands', 'IRON', iron, { step: .5 });
  // a heap of coins; the topmost lie at all angles
  const heap = new Solid(3).egg([0, -1, 12.4], [D-1.4, Wd-2, 6.4]).egg([-2, -4, 15], [6.4, 8.4, 5.2]); part('heap', 'GOLD', heap);
  const tops = marks.coins = []; for (let i = 0; i < 34; i++) { const a = rnd(i, 1)*6.283, r = Math.sqrt(rnd(i, 2)), f = Math.cos(a)*r*(D-3), s = -1+Math.sin(a)*r*(Wd-4); let u = 24; while (u > 13 && heap.at(f, s, u) > 0) u -= .25; if (u <= 13) continue; const n = heap.slope(f, s, u); if (tops.every((q) => len(sub(q, [f, s, u])) > 4.8) && n[0] > -.3) tops.push([f, s, u+1]); gold.drum([f, s, u+.5], along(add(n, [rnd(i, 3)-.5, rnd(i, 4)-.5, 0], .9)), 2.5, .55, .25); }
  part('coins', 'GOLD', gold, { step: .35 }); const g = frame([5.6, 8.4, 18.2], turn(20, 24, 12)); part('gem', 'GEM', new Solid(.1).own(g.at, 4.5, (x, y, z) => { const v = sub([x, y, z], g.at), a = Math.abs(dot(v, g.T[0])), c = Math.abs(dot(v, g.T[1])), u = dot(v, g.T[2]); return Math.max((a+c)*.72+Math.abs(u)*.62-2.9, Math.max(a, c)-3, u-1.9); }), { step: .35 });
  part('lock', 'GOLD', new Solid(.3).box([D+.6, 0, 11.4], up, [1.2, 3.4, 3.8], .6)); marks.key = [D+2, 0, 10.6]; marks.nails = [-1, 1].flatMap((s) => [4, 10].map((u) => [D+.8, s*(Wd-2.6), u])); marks.gem = g.at; return G;
}

// ---- views: every subject alone, on its own small picture -------------------------------------------------------------------------
const alone = (w, h, on, make, yaw, pitch = 12) => () => ({ size: [w, h], eye: flat(w, h, { pitch, on }), groups: [].concat(make()).map((G) => place(G, [0, 0, 0], yaw)) });
export const views = {
  smith: alone(124, 116, [47, 100], () => [smith('lift'), anvil()], 40, 15),
  knight: alone(128, 110, [58, 101], knight, 140),
  slime: alone(56, 46, [28, 37], slime, 66, 16),
  apple: alone(34, 34, [16, 29], apple, 70, 14),
  potion: alone(34, 44, [18, 38], potion, 90, 10),
  mushroom: alone(50, 38, [25, 33], mushroom, 74, 8),
  chest: alone(60, 62, [30, 47], chest, 120, 24),
};
