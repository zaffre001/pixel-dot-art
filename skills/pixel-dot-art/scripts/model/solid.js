// Solid modelling for reference models: volumes that melt into one another, cloth that is really hung, blocks laid in courses.
// Every number is in dots of the finished picture. Directions of a figure: [f, s, u] = forward, to its own left, up.
import * as THREE from 'three';

// ---- vectors ----
export const add = (a, b, k = 1) => [a[0]+b[0]*k, a[1]+b[1]*k, a[2]+b[2]*k];
export const sub = (a, b) => [a[0]-b[0], a[1]-b[1], a[2]-b[2]];
export const dot = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
export const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
export const len = (a) => Math.hypot(a[0], a[1], a[2]);
export const unit = (a) => { const l = len(a) || 1; return [a[0]/l, a[1]/l, a[2]/l]; };
export const mix = (a, b, t) => add(a, sub(b, a), t);
export const perp = (v, axis) => unit(add(v, axis, -dot(v, axis)));       // the part of v across the axis
const R = Math.PI/180, clamp = (x, a, b) => x < a ? a : x > b ? b : x;

/** the axes [forward, left, up] of a block. yaw: turned to its left, bow: bent forward, tilt: left side up (degrees); base: on top of another block's axes */
export function turn(yaw = 0, bow = 0, tilt = 0, base) {
  const cy = Math.cos(yaw*R), sy = Math.sin(yaw*R), cb = Math.cos(bow*R), sb = Math.sin(bow*R), ct = Math.cos(tilt*R), st = Math.sin(tilt*R);
  let f = [cb*cy, cb*sy, -sb], s = [-sy, cy, 0], u = [sb*cy, sb*sy, cb];
  [s, u] = [add(s.map((c) => c*ct), u, st), add(u.map((c) => c*ct), s, -st)];
  if (base) [f, s, u] = [f, s, u].map((v) => out(base, v));
  return [f, s, u];
}
export const out = (T, v) => [0, 1, 2].map((i) => T[0][i]*v[0]+T[1][i]*v[1]+T[2][i]*v[2]);
/** a frame: at + axes; call it with local numbers to get a point */
export const frame = (at, T) => { const J = (f, s, u) => add(at, out(T, [f, s, u])); J.at = at; J.T = T; return J; };
/** two bones: the elbow or knee for a hand or foot at `goal`; pole: the way it points */
export function reach(root, goal, l1, l2, pole) {
  const L = Math.max(1e-6, len(sub(goal, root))), D = Math.min(L, (l1+l2)*.995), d = sub(goal, root).map((c) => c/L);
  const a = (l1*l1-l2*l2+D*D)/(2*D), h = Math.sqrt(Math.max(0, l1*l1-a*a));
  return [add(add(root, d, a), perp(pole, d), h), add(root, d, D)];
}

// ---- volumes ----
/** A form made of simple volumes. `melt`: how far (in dots) neighbours flow into one another; every call may bring its own as its last number.
 *  Meant to be chained: new Solid(2).bone(a, b, 4, 3).egg(c, [5, 4, 4], T).cut(other) */
export class Solid {
  constructor(melt = 1) { this.melt = melt; this.ops = []; this.lo = [1e9, 1e9, 1e9]; this.hi = [-1e9, -1e9, -1e9]; this.skin = null; this.keeps = []; }
  grow(p, r) { for (let i = 0; i < 3; i++) { this.lo[i] = Math.min(this.lo[i], p[i]-r); this.hi[i] = Math.max(this.hi[i], p[i]+r); } }
  op(fn, k, cut) { this.ops.push([fn, k ?? this.melt, cut]); return this; }
  /** a form of your own: fn(x, y, z) = distance to its surface (< 0 inside), all of it within r of c */
  own(c, r, fn, k, cut) { if (!cut) this.grow(c, r); return this.op(fn, k, cut); }
  /** an ellipsoid: middle, radius or [f, s, u] radii, axes */
  egg(c, r, T = turn(), k, cut) {
    if (!Array.isArray(r)) r = [r, r, r];
    const m = Math.min(...r); if (!cut) this.grow(c, Math.max(...r));
    return this.op((x, y, z) => {
      const a = x-c[0], b = y-c[1], e = z-c[2];
      const p = (a*T[0][0]+b*T[0][1]+e*T[0][2])/r[0], q = (a*T[1][0]+b*T[1][1]+e*T[1][2])/r[1], w = (a*T[2][0]+b*T[2][1]+e*T[2][2])/r[2];
      const k0 = Math.hypot(p, q, w), k1 = Math.hypot(p/r[0], q/r[1], w/r[2]);
      return k1 < 1e-9 ? -m : k0*(k0-1)/k1;
    }, k, cut);
  }
  /** a round stick from a to b that may taper */
  bone(a, b, ra, rb = ra, k, cut) {
    const d = sub(b, a), l2 = dot(d, d) || 1e-9; if (!cut) { this.grow(a, ra); this.grow(b, rb); }
    return this.op((x, y, z) => {
      const p = x-a[0], q = y-a[1], w = z-a[2], t = clamp((p*d[0]+q*d[1]+w*d[2])/l2, 0, 1);
      return Math.hypot(p-d[0]*t, q-d[1]*t, w-d[2]*t)-(ra+(rb-ra)*t);
    }, k, cut);
  }
  /** sticks through many points, tapering from ra to rb */
  path(pts, ra, rb = ra, k) { pts.slice(1).forEach((p, i) => { const n = pts.length-1; this.bone(pts[i], p, ra+(rb-ra)*i/n, ra+(rb-ra)*(i+1)/n, k); }); return this; }
  /** a block with rounded edges: middle, axes, half sizes */
  box(c, T, h, round = .4, k, cut) {
    if (!cut) this.grow(c, Math.hypot(...h)+round); const g = h.map((v) => v-round);
    return this.op((x, y, z) => {
      const a = x-c[0], b = y-c[1], e = z-c[2];
      const p = Math.abs(a*T[0][0]+b*T[0][1]+e*T[0][2])-g[0], q = Math.abs(a*T[1][0]+b*T[1][1]+e*T[1][2])-g[1], w = Math.abs(a*T[2][0]+b*T[2][1]+e*T[2][2])-g[2];
      return Math.hypot(Math.max(p, 0), Math.max(q, 0), Math.max(w, 0))+Math.min(Math.max(p, q, w), 0)-round;
    }, k, cut);
  }
  /** a round column along T[2]; r may be fn(height) */
  drum(c, T, r, h, round = .3, k, cut) {
    const rm = typeof r === 'function' ? Math.max(r(-h), r(0), r(h)) : r; if (!cut) this.grow(c, Math.hypot(rm, h)+round);
    return this.op((x, y, z) => {
      const a = x-c[0], b = y-c[1], e = z-c[2], v = a*T[2][0]+b*T[2][1]+e*T[2][2];
      const p = Math.hypot(a*T[0][0]+b*T[0][1]+e*T[0][2], a*T[1][0]+b*T[1][1]+e*T[1][2])-(typeof r === 'function' ? r(clamp(v, -h, h)) : r)+round, q = Math.abs(v)-h+round;
      return Math.hypot(Math.max(p, 0), Math.max(q, 0))+Math.min(Math.max(p, q), 0)-round;
    }, k, cut);
  }
  /** everything another solid is, a little larger: clothes over a body */
  over(o, by = 0, k) { this.grow(o.lo, 0); this.grow(o.hi, 0); for (let i = 0; i < 3; i++) { this.lo[i] -= by; this.hi[i] += by; } return this.op((x, y, z) => o.at(x, y, z)-by, k ?? .01); }
  /** a smooth hoop: middle, axes, radius, thickness */
  hoop(c, T, r, t, k) { return this.own(c, r+t, (x, y, z) => { const v = sub([x, y, z], c); return Math.hypot(Math.hypot(dot(v, T[0]), dot(v, T[1]))-r, dot(v, T[2]))-t; }, k); }
  cut(o, k = .3) { return this.op((x, y, z) => o.at(x, y, z), k, true); }
  /** keep only where fn > 0 (a plane, usually) */
  keep(fn) { this.keeps.push(fn); return this; }
  /** relief: added to the distance (folds, dents); + goes in */
  relief(fn) { this.skin = fn; return this; }
  at(x, y, z) {
    let d = 1e9;
    for (const [fn, k, cut] of this.ops) {
      const e = cut ? -fn(x, y, z) : fn(x, y, z), g = cut ? -d : d;
      if (cut) { const h = Math.max(k-Math.abs(d-e), 0)/k; d = Math.max(d, e)+h*h*k*.25; }
      else { const h = Math.max(k-Math.abs(g-e), 0)/k; d = Math.min(d, e)-h*h*k*.25; }
    }
    for (const fn of this.keeps) d = Math.max(d, -fn(x, y, z));
    return this.skin ? d+this.skin(x, y, z) : d;
  }
  slope(x, y, z, e = .12) { return unit([this.at(x+e, y, z)-this.at(x-e, y, z), this.at(x, y+e, z)-this.at(x, y-e, z), this.at(x, y, z+e)-this.at(x, y, z-e)]); }
  /** surface nets, looking closely only where the surface can be */
  mesh(step = .6) {
    if (this.lo[0] > this.hi[0]) throw new Error('an empty Solid cannot become a part');
    const pad = step*2.5+(this.skin ? 1.2 : 0), lo = this.lo.map((v) => v-pad), n = [0, 1, 2].map((i) => Math.ceil((this.hi[i]-this.lo[i]+2*pad)/step)+1), [X, Y, Z] = n;
    const F = new Float32Array(X*Y*Z).fill(9), B = 4, id = (i, j, k) => (k*Y+j)*X+i;
    for (let k = 0; k < Z; k += B) for (let j = 0; j < Y; j += B) for (let i = 0; i < X; i += B) {
      const d = this.at(lo[0]+(i+1.5)*step, lo[1]+(j+1.5)*step, lo[2]+(k+1.5)*step), near = Math.abs(d) < step*(B*1.35)+1.6;
      for (let c = k; c < Math.min(k+B, Z); c++) for (let b = j; b < Math.min(j+B, Y); b++) for (let a = i; a < Math.min(i+B, X); a++)
        F[id(a, b, c)] = near ? this.at(lo[0]+a*step, lo[1]+b*step, lo[2]+c*step) : Math.sign(d)*9;
    }
    const V = new Int32Array(X*Y*Z).fill(-1), pos = [], nor = [], ix = [];
    for (let k = 0; k < Z-1; k++) for (let j = 0; j < Y-1; j++) for (let i = 0; i < X-1; i++) {
      let s = 0, c = 0, p = [0, 0, 0]; const v = [];
      for (let q = 0; q < 8; q++) { v[q] = F[id(i+(q&1), j+(q>>1&1), k+(q>>2&1))]; if (v[q] < 0) s++; }
      if (!s || s === 8) continue;
      for (let q = 0; q < 8; q++) for (let ax = 0; ax < 3; ax++) if (!(q>>ax&1)) {
        const w = q|1<<ax; if (v[q] < 0 === v[w] < 0) continue;
        const t = v[q]/(v[q]-v[w]); c++; for (let m = 0; m < 3; m++) p[m] += (q>>m&1)+(m === ax ? t : 0);
      }
      p = p.map((e, m) => lo[m]+([i, j, k][m]+e/c)*step);
      V[id(i, j, k)] = pos.length/3; pos.push(...p); nor.push(...this.slope(...p));
    }
    const S = [1, X, X*Y];
    for (let k = 1; k < Z-1; k++) for (let j = 1; j < Y-1; j++) for (let i = 1; i < X-1; i++) {
      const o = id(i, j, k), a = F[o] < 0;
      for (let ax = 0; ax < 3; ax++) {
        if (a === F[o+S[ax]] < 0) continue;
        const u = S[(ax+1)%3], w = S[(ax+2)%3], q = [V[o-u-w], V[o-w], V[o], V[o-u]]; if (Math.min(...q) < 0) continue;
        ix.push(...(a ? [q[0], q[1], q[2], q[0], q[2], q[3]] : [q[0], q[2], q[1], q[0], q[3], q[2]]));
      }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(ix);
    return g;
  }
}

// ---- cloth ----
/** Cloth: a grid of points pulled down by its weight, held where it is tied, resting on a body. Returns a mesh; give it to a part as `geo` with two: true.
 *  at(q, t): where a point starts, q = -1..1 across, t = 0..1 down.   held(col, row): is it tied?   body: a Solid it may not enter.   wind: a push per axis, or fn(point) -> push for gusts that make it billow. */
export function drape({ rows, cols, at, held, body, gap = .7, weight = .05, steps = 420, wind = [0, 0, 0], floor = 0 }) {
  const n = rows*cols, P = [], Q = [], hold = []; for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const p = at(i/(cols-1)*2-1, j/(rows-1)); P.push(p); Q.push([...p]); hold.push(held(i, j) ? [...p] : null); }
  const L = []; const tie = (a, b, k) => L.push([a, b, len(sub(P[a], P[b])), k]);
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const o = j*cols+i;
    if (i+1 < cols) tie(o, o+1, 1); if (j+1 < rows) tie(o, o+cols, 1); if (i+1 < cols && j+1 < rows) { tie(o, o+cols+1, .5); tie(o+1, o+cols, .5); }
    if (i+2 < cols) tie(o, o+2, .22); if (j+2 < rows) tie(o, o+2*cols, .22); }
  const push = typeof wind === 'function' ? wind : () => wind;
  for (let t = 0; t < steps; t++) {
    for (let o = 0; o < n; o++) { if (hold[o]) continue; const p = P[o], q = Q[o], air = push(p); for (let m = 0; m < 3; m++) { const v = (p[m]-q[m])*.93; q[m] = p[m]; p[m] += v+air[m]*.05-(m === 2 ? weight : 0); } }
    for (let r = 0; r < 5; r++) for (const [a, b, l, k] of L) { const d = sub(P[b], P[a]), e = len(d) || 1e-6, c = (e-l)/e*.5*k, ha = hold[a], hb = hold[b];
      for (let m = 0; m < 3; m++) { if (!ha) P[a][m] += d[m]*c*(hb ? 2 : 1); if (!hb) P[b][m] -= d[m]*c*(ha ? 2 : 1); } }
    for (let o = 0; o < n; o++) { if (hold[o]) { P[o] = [...hold[o]]; continue; } const d = body.at(...P[o]); if (d < gap) { const s = body.slope(...P[o], .3); for (let m = 0; m < 3; m++) { P[o][m] += s[m]*(gap-d); Q[o][m] += (P[o][m]-Q[o][m])*.5; } } if (P[o][2] < floor+.4) P[o][2] = floor+.4; }
  }
  const pos = [], ix = [], uv = []; P.forEach((p, o) => { pos.push(...p); uv.push((o%cols)/(cols-1), Math.floor(o/cols)/(rows-1)); });
  for (let j = 0; j+1 < rows; j++) for (let i = 0; i+1 < cols; i++) { const o = j*cols+i; ix.push(o, o+1, o+cols, o+1, o+cols+1, o+cols); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals();
  return g;
}

// ---- blocks ----
/** a steady number 0..1 for a place, so that a model comes out the same every time */
export const rnd = (a, b = 0, c = 0) => { const s = Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453; return s-Math.floor(s); };
/** many blocks in one mesh: { c: middle, h: half sizes, r: [rx, ry, rz] in radians } */
export function boxes(list) {
  const pos = [], nor = [], ix = [], m = new THREE.Matrix4(), e = new THREE.Euler(), n3 = new THREE.Matrix3(), v = new THREE.Vector3(), u = new THREE.BoxGeometry(2, 2, 2);
  for (const b of list) {
    const o = pos.length/3; m.makeRotationFromEuler(e.set(...(b.r ?? [0, 0, 0]))); m.scale(v.set(...b.h)); m.setPosition(...b.c); n3.getNormalMatrix(m);
    for (let i = 0; i < 24; i++) { v.fromBufferAttribute(u.attributes.position, i).applyMatrix4(m); pos.push(v.x, v.y, v.z); v.fromBufferAttribute(u.attributes.normal, i).applyMatrix3(n3).normalize(); nor.push(v.x, v.y, v.z); }
    for (const i of u.index.array) ix.push(o+i);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(ix); return g;
}
/** Bricks or stones in rows on a wall that looks at us at depth z, from x0 to x1 and y0 to y1, each about w long and h high.
 *  gap: half the joint.   jut: how unevenly they stand out.   keep(x, y, halfW, halfH) leaves openings.   Put something darker behind them for the joints. */
export function courses(x0, x1, y0, y1, z, w, h, { gap = .58, jut = .5, seed = 1, keep = () => true, vary = .35 } = {}) {
  const L = []; let y = y0;
  for (let j = 0; y < y1-.1; j++) {
    const H = Math.min(y1-y, h*(1+(rnd(j, seed)-.5)*vary)); let x = x0-(j%2 ? w*.5 : 0)-rnd(j, seed, 3)*w*.3;
    for (let i = 0; x < x1; i++) {
      const W = w*(1+(rnd(i, j, seed)-.5)*vary*1.6), a = Math.max(x, x0), b = Math.min(x+W, x1), q = rnd(i, j, seed+5)*jut;
      if (b-a > 1.6 && keep((a+b)/2, y+H/2, (b-a)/2, H/2)) L.push({ c: [(a+b)/2, y+H/2, z-2+q], h: [(b-a)/2-gap, H/2-gap, 2], r: [(rnd(i, j, 7)-.5)*.10*jut, (rnd(i, j, 8)-.5)*.14*jut, 0] });
      x += W;
    }
    y += H;
  }
  return L;
}
