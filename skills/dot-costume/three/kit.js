// Pattern pieces: every one is a surface around the body, so rims, belts and hems turn with it.
import * as THREE from 'three';
import { V } from 'dot3d/rig';
import { cloth, newId } from 'dot3d/look';
const PI = Math.PI;
export { V, cloth, newId };
export const rad = d => d * PI / 180, lerp = (a, b, t) => a + (b - a) * t, near = (p, q, t) => p.clone().lerp(q, t);
export const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const curveOf = pts => new THREE.CatmullRomCurve3(pts, false, 'centripetal');

// ---- surfaces
export function surface(fn, nu, nv, closed = false, flip = false) {
  const pos = [], idx = [], uv = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const p = fn(i / nu, j / nv); pos.push(p.x, p.y, p.z); uv.push(i / nu, j / nv);
  }
  const w = nu + 1;
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
    const a = j * w + i; if (flip) idx.push(a, a + 1, a + w, a + 1, a + w + 1, a + w); else idx.push(a, a + w, a + 1, a + 1, a + w, a + w + 1);
  }
  if (closed) {                               // a closed ring shows its outside, whichever way it was written
    let sum = 0; const n = pos.length / 3, m = [0, 0, 0], a = V(0, 0, 0), b = V(0, 0, 0), c = V(0, 0, 0);
    for (let i = 0; i < pos.length; i++) m[i % 3] += pos[i] / n;
    for (let i = 0; i < idx.length; i += 3) {
      a.fromArray(pos, idx[i] * 3); b.fromArray(pos, idx[i + 1] * 3); c.fromArray(pos, idx[i + 2] * 3);
      sum += b.clone().sub(a).cross(c.clone().sub(a)).dot(a.clone().sub(V(...m)));
    }
    if (sum < 0) for (let i = 0; i < idx.length; i += 3) [idx[i + 1], idx[i + 2]] = [idx[i + 2], idx[i + 1]];
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeVertexNormals(); g.userData = { nu, nv, closed };
  if (closed) {                               // one normal along the seam
    const n = g.attributes.normal;
    for (let j = 0; j <= nv; j++) {
      const a = j * w, b = a + nu, s = V(n.getX(a) + n.getX(b), n.getY(a) + n.getY(b), n.getZ(a) + n.getZ(b)).normalize();
      n.setXYZ(a, s.x, s.y, s.z); n.setXYZ(b, s.x, s.y, s.z);
    }
  }
  return g;
}
export const ease = t => t * t * (3 - 2 * t);
export function keyed(keys, t) {              // [[t, a, b, ...], ...] -> smooth values at t
  if (t <= keys[0][0]) return keys[0].slice(1);
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) {
    const u = (t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0]);
    const p0 = keys[Math.max(0, i - 2)], p1 = keys[i - 1], p2 = keys[i], p3 = keys[Math.min(keys.length - 1, i + 1)];
    return p1.slice(1).map((_, k) => {        // monotone enough Catmull-Rom
      const m1 = (p2[k + 1] - p0[k + 1]) / 2 * (p2[0] - p1[0]) / Math.max(1e-6, (p2[0] - p0[0]) / 2);
      const m2 = (p3[k + 1] - p1[k + 1]) / 2 * (p2[0] - p1[0]) / Math.max(1e-6, (p3[0] - p1[0]) / 2);
      const h = u * u, c = h * u;
      return (2 * c - 3 * h + 1) * p1[k + 1] + (c - 2 * h + u) * m1 + (-2 * c + 3 * h) * p2[k + 1] + (c - h) * m2;
    });
  }
  return keys[keys.length - 1].slice(1);
}
// a tube along points; radius(t, angle) -> number; angle 0 looks towards `front`
export function limb(points, radius, { t0 = 0, t1 = 1, nu = 28, nv = 40, front = V(0, 0, 1), capStart = false, capEnd = false } = {}) {
  const curve = new THREE.CatmullRomCurve3(points, false, 'centripetal');
  const at = (u, v) => {
    let t = lerp(t0, t1, v), k = 1;
    if (capStart && v < 0.12) k = Math.sqrt(1 - (1 - v / 0.12) ** 2);
    if (capEnd && v > 0.9) k = Math.sqrt(Math.max(0, 1 - ((v - 0.9) / 0.1) ** 2));
    const c = curve.getPoint(t), d = curve.getTangent(t), a = u * Math.PI * 2;
    const f = front.clone().addScaledVector(d, -front.dot(d)).normalize(), s = f.clone().cross(d);
    const r = radius(t, a) * k;
    return c.addScaledVector(f, Math.cos(a) * r).addScaledVector(s, Math.sin(a) * r);
  };
  return surface(at, nu, nv, true);
}
// cloth around the body: at(angle, y, out) -> point. rows [y, side, front, back, half gap in degrees, cx, cz]
export function shell(rows, { fold = () => 0, shift = () => [0, 0], lift = () => 0 } = {}) {
  const keys = rows.slice().sort((a, b) => a[0] - b[0]), low = keys[0][0], high = keys[keys.length - 1][0];
  const at = (a, y, out = 0) => {
    const [w, f, b, , cx, cz] = keyed(keys, y), [sx, sz] = shift(y), k = 1 + fold(a, y), c = Math.cos(a), s = Math.sin(a);
    return V(cx + sx + s * (w * k + out), y + lift(a, (high - y) / (high - low)), cz + sz + c * ((c > 0 ? f : b) * k + out));
  };
  const gap = y => keyed(keys, y)[3] * Math.PI / 180;
  // a piece of it: rows y0..y1, all around (minus the gap) or between two angles; inset narrows the gap in degrees
  const piece = (y0, y1, { nu = 160, nv = 44, out = 0, a0 = null, a1 = null, inset = 0 } = {}) => surface((u, v) => {
    const y = lerp(y0, y1, v), g = gap(y) - inset * Math.PI / 180;
    const f = x => typeof x === 'function' ? x(y, g) : x;
    return at(a0 === null ? lerp(g, Math.PI * 2 - g, u) : lerp(f(a0), f(a1), u), y, out);
  }, nu, nv, a0 === null && gap(y0) < 0.01, true);
  return { at, gap, piece };
}
export function ribbon(center, half, twist, t0, t1, n = 14, m = 5) {
  return surface((u, v) => {
    const t = lerp(t0, t1, u), c = center(t), e = 0.01;
    const d = center(Math.min(1, t + e)).sub(center(Math.max(0, t - e))).normalize();
    const up = V(0, 1, 0).applyAxisAngle(d, twist(t)), h = half(t);
    return c.addScaledVector(up, lerp(h, -h, v));
  }, n, m);
}

// ---- small things
// a flat shape laid on a surface: on(x, y) -> point
export function decal(points, on) {
  const s = points.map(p => new THREE.Vector2(...p)), tri = THREE.ShapeUtils.triangulateShape(s, []);
  const g = new THREE.BufferGeometry(), pos = s.flatMap(p => on(p.x, p.y).toArray());
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(tri.flat()); g.computeVertexNormals(); return g;
}
export const oval = (cx, cy, rx, ry, n = 20) => Array.from({ length: n }, (_, i) => [cx + Math.cos(i / n * 2 * PI) * rx, cy + Math.sin(i / n * 2 * PI) * ry]);
export const moon = (r, cut = 0.62, n = 16) => {        // a crescent open to the upper right
  const out = [], turn = -0.7, a = 2.25, c = [Math.cos(turn + PI) * -r * cut * 0.75, Math.sin(turn + PI) * -r * cut * 0.75];
  const tip = [Math.cos(turn + PI - a) * r, Math.sin(turn + PI - a) * r], q = Math.hypot(tip[0] - c[0], tip[1] - c[1]);
  for (let i = 0; i <= n; i++) { const t = turn + PI + lerp(-a, a, i / n); out.push([Math.cos(t) * r, Math.sin(t) * r]); }
  const b0 = Math.atan2(out[n][1] - c[1], out[n][0] - c[0]); let b1 = Math.atan2(out[0][1] - c[1], out[0][0] - c[0]); while (b1 > b0) b1 -= 2 * PI;
  for (let i = 1; i < n; i++) { const t = lerp(b0, b1, i / n); out.push([c[0] + Math.cos(t) * q, c[1] + Math.sin(t) * q]); }
  return out;
};
export const slab = (points, depth) => { const g = new THREE.ExtrudeGeometry(new THREE.Shape(points.map(p => new THREE.Vector2(...p))), { depth, bevelEnabled: true, bevelSize: 0.35, bevelThickness: 0.35, bevelSegments: 2 }); g.translate(0, 0, -depth / 2); return g; };

// a tied bow facing +z: two puffed loops, a knot, two tails
export function bow(size, mat, { knot = mat, tails = 1, back = null, light = 0 } = {}) {
  const g = new THREE.Group(), id = newId(), add = (geo, m, o) => { const x = cloth(geo, m, { id, light, ...o }); g.add(x); return x; };
  for (const s of [-1, 1]) for (const f of [1, -1]) add(surface((u, v) => {
    const w = lerp(0.22, 0.62, Math.sin(Math.min(1, u * 1.15) * PI * 0.62)) * size * (u > 0.94 ? 0.94 : 1), k = 2 * v - 1;
    const bulge = Math.sqrt(Math.max(0, 1 - k * k)) * 0.34 * size * Math.sin(PI * Math.min(1, 0.12 + u * 0.86)) * (1 - 0.35 * Math.cos(k * 7) * (1 - u));
    return V(s * u * size, k * w + 0.12 * size * u, f * bulge);
  }, 14, 12), mat, { back });
  if (tails) for (const s of [-1, 1]) add(surface((u, v) => {
    const t = v, w = lerp(0.14, 0.32, t) * size, x = lerp(-1, 1, u);
    return V(s * (0.12 + 0.5 * t) * size + x * w, -t * size * 1.25 * tails - (v > 0.95 ? (1 - Math.abs(x)) * -0.22 * size : 0), 0.12 * size * Math.sin(t * 4 + x));
  }, 8, 14), mat, { back });
  const k = add(new THREE.SphereGeometry(0.24 * size, 12, 10), knot, { id: newId() }); k.scale.set(1, 1.15, 0.9); k.position.z = 0.1 * size;
  return g;
}
export const rose = (r, mat) => {
  const g = new THREE.Group(), id = newId();
  for (const [n, d, y, s] of [[5, 0.72, 0, 0.62], [4, 0.42, 0.35, 0.52], [1, 0, 0.62, 0.5]]) for (let i = 0; i < n; i++) {
    const a = i / n * 2 * PI + d, m = cloth(new THREE.SphereGeometry(r * s, 10, 8), mat, { id: n === 1 ? newId() : id, light: y * 0.12 }); m.scale.set(1, 0.72, 1); m.position.set(Math.cos(a) * r * d, r * y, Math.sin(a) * r * d); g.add(m);
  }
  return g;
};
