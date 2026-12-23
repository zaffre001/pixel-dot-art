// The figure under the clothes. On a game body it only hides what is behind it; the game's own dots are what you see.
import * as THREE from 'three';
import { V, cloth, newId, rad, lerp, near, smooth, keyed, surface, shell, limb, decal, oval } from 'dot3d/kit';
const PI = Math.PI;
const faceR = y => Math.sqrt(Math.max(0, 1 - (y / (y > 0 ? 7.6 : 7.9)) ** 2)), jaw = y => y < 0 ? 1 - 0.24 * smooth(0, -7, y) : 1;
const onFace = (x, y, out = 0) => { const k = faceR(y) * jaw(y), s = Math.max(-0.97, Math.min(0.97, x / (6.1 * k))); return V(x * (1 + out * 0.1), y, Math.sqrt(1 - s * s) * 6.3 * k + 0.9 * smooth(0, -7, y) + out); };
export const LEG = [[0, 4.4], [0.3, 3.8], [0.5, 2.9], [0.7, 2.7], [1, 1.8]], ARM = [[0, 2.5], [0.4, 2.2], [0.6, 2], [1, 1.6]];
export const SOLE = 0.9;                    // height of the sole over the floor
// how thick the body itself is: girth(rig, 'armL')(t) is the radius at t (0 shoulder or hip, 0.5 elbow or knee, 1 wrist or ankle).
// Snug clothes are cut from it: limb(points, t => girth(rig, 'armL')(t) + 0.8)
export const girth = (rig, name) => { const keys = rig.spec.build?.[name] || (name.startsWith('arm') ? ARM : LEG); return t => keyed(keys, t)[0]; };
export const sizeOf = (rig, part) => { const k = rig.spec.build?.[part] ?? 1; return Array.isArray(k) ? k : [k, k, k]; };      // head, hand, foot: 1 is the mannequin's

// loose cloth lies over the thighs: what an apron, a skirt or the tail of a sash has inside a thigh is pushed out from the
// middle of the body until it clears the drawn leg by `gap` dots. Takes a point or a piece, cut on the standing body.
export function drape(rig, what, gap = 1.8, to = null) {
  const { rest } = rig, bones = ['L', 'R'].map(s => [rest['hi' + s], rest['kn' + s], girth(rig, 'leg' + s)]);
  const push = p => {
    const u = to ? to.clone() : V(p.x - rest.pelvis.x, 0, p.z - rest.pelvis.z); if (u.lengthSq() < 1e-6) u.set(0, 0, 1); u.normalize();
    for (let i = 0; i < 6; i++) for (const [a, b, thick] of bones) {
      const d = b.clone().sub(a), t = p.clone().sub(a).dot(d) / d.lengthSq(); if (t < -0.1 || t > 1) continue;
      const need = thick(Math.max(0, t) / 2) + gap, far = p.distanceTo(a.clone().addScaledVector(d, t));
      if (far < need) p.addScaledVector(u, need - far);
    }
    return p;
  };
  if (what.isVector3) return push(what.clone());
  const at = what.attributes.position, p = V(0, 0, 0);
  for (let i = 0; i < at.count; i++) { push(p.fromBufferAttribute(at, i)); at.setXYZ(i, p.x, p.y, p.z); }
  at.needsUpdate = true; what.computeVertexNormals(); return what;
}

// a foot (or a shoe `g` dots thicker; closed: its tips are round) on the standing leg; rig.feet[s].go takes it to the pose
export function foot(rig, s, g = 0, closed = false) {
  const { at: a, dir: d } = rig.feet[s], side = V(d.z, 0, -d.x), z = sizeOf(rig, 'foot')[0], keys = [[0, 0.2, 1.6], [0.07, 2, 4], [0.32, 2.4, 5.4], [0.58, 2.8, 3.6], [0.82, 2.9, 2.6], [0.95, 2, 1.9], [1, 0.3, 0.8]];
  return surface((u, v) => {
    const [w, h] = keyed(keys, v), t = u * PI * 2, y = Math.sin(t), c = V(a.x, SOLE, a.z).addScaledVector(d, lerp(-3 * z - g, 8 * z + g, v));
    const q = closed ? Math.sqrt(Math.max(0, 1 - Math.max(1 - v / 0.06, (v - 0.94) / 0.06, 0) ** 2)) : 1;
    return c.addScaledVector(side, Math.cos(t) * (w * z + g) * q).add(V(0, 0.5 + (y > 0 ? y * (h * z + g) * q : y * 0.5), 0));
  }, 22, 24, true);
}

export function doll(rig) {
  const { J } = rig, g = {}, mesh = (part, geo, mat, o) => { const m = cloth(geo, mat, o); (g[part] ||= new THREE.Group()).add(m); return m; };
  const put = (m, p, dir) => { m.position.copy(p); if (dir) m.quaternion.setFromUnitVectors(V(0, 1, 0), dir.clone().normalize()); return m; };
  const rows = rig.trunk;
  mesh('torso', rig.ride('torso', shell(rows).piece(rows[0][0], rows[rows.length - 1][0], { nu: 40 })), 'torso');
  for (const s of 'LR') {
    const o = s.toLowerCase();
    mesh('leg_' + o, limb([J['hi' + s], J['kn' + s], J['an' + s]], girth(rig, 'leg' + s), { capStart: true, nu: 20, front: rig.front['leg' + s] }), 'leg_' + o);
    mesh('arm_' + o, limb([J['sh' + s], J['el' + s], J['wr' + s]], girth(rig, 'arm' + s), { capStart: true, nu: 16, front: rig.front['arm' + s] }), 'arm_' + o);
    mesh('foot_' + o, rig.feet[s].go(foot(rig, s)), 'foot_' + o);
    const w = J['wr' + s], h = J['ha' + s], d = h.clone().sub(w).normalize(), id = newId(), z = sizeOf(rig, 'hand')[0], hand = (geo, p, dir) => { if (z !== 1) geo.scale(z, z, z); return put(mesh('hand_' + o, geo, 'skin', { id }), p, dir); };
    hand(new THREE.SphereGeometry(2.2, 14, 10), near(w, h, 0.45), d).scale.set(0.8, 1.15, 0.95);
    const f = V(0, 0, 1).addScaledVector(d, -d.z).normalize(), r = f.clone().cross(d), fist = (rig.spec.fist || 'L').includes(s);
    for (let i = 0; i < 4; i++) {           // a small fist or a lightly open hand
      if (fist) hand(new THREE.CapsuleGeometry(0.62, 1.7, 3, 8), near(w, h, 0.32 + i * 0.17).addScaledVector(f, 1.7 * z).addScaledVector(r, 0.3 * z), r);
      else hand(new THREE.CapsuleGeometry(0.62, 2.4, 3, 8), near(w, h, 0.95).addScaledVector(f, (i - 1.5) * 1.05 * z), d.clone().addScaledVector(f, (i - 1.5) * 0.12));
    }
    if (!fist) hand(new THREE.CapsuleGeometry(0.66, 1.8, 3, 8), near(w, h, 0.55).addScaledVector(f, 2.3 * z), d.clone().addScaledVector(f, 0.7));
  }
  mesh('head', limb([J.neck.clone().add(V(0, -2, 0)), J.neck.clone().add(V(0, 5, 0))], () => rig.spec.build?.neck ?? 2, { nu: 16 }), 'skin');
  const h = new THREE.Group(), id = newId(); h.position.copy(rig.head.at); h.rotation.y = rig.head.turn; h.scale.set(...sizeOf(rig, 'head')); g.head.add(h);
  const add = (geo, mat, o = {}) => { const m = cloth(geo, mat, { id, ...o }); h.add(m); return m; };
  add(surface((u, v) => { const a = u * PI * 2, y = lerp(-7.8, 7.5, v), k = faceR(y) * jaw(y), c = Math.cos(a); return V(Math.sin(a) * 6.1 * k, y, c * (c > 0 ? 6.3 : 6.6) * k + 0.9 * smooth(0, -7, y)); }, 40, 30, true), 'skin', { light: 0.16, shade: false });
  const flat = (pts, mat, tone, out) => { add(decal(pts, (x, y) => onFace(x, y, out)), mat, { tone, shadow: false }).userData.face = true; };
  for (const s of [-1, 1]) {                // big eyes, blush, a small smile
    const m = pts => s > 0 ? pts : pts.map(([x, y]) => [-x, y]).reverse(), c = 2.75;
    flat(m(oval(c + 1.35, -3.6, 1.05, 0.6)), 'blush', 4, 0.42);
    flat(m(oval(c, -1.3, 1.45, 1.75)), 'white', 3, 0.14);
    flat(m(oval(c - 0.1, -1.35, 1.16, 1.62)), 'ink', 1, 0.18);
    flat(m(oval(c - 0.1, -1.95, 0.9, 0.9)), 'iris', 2, 0.22);
    flat(m(oval(c - 0.1, -1.1, 0.5, 0.7, 12)), 'ink', 0, 0.25);
    flat(oval(s * (c - 0.1) - 0.45, -0.55, 0.42, 0.5, 10), 'white', 4, 0.3);
    flat(m([[c - 1.65, 0.1], [c - 1, 0.75], [c, 1], [c + 1, 0.7], [c + 1.75, -0.35], [c + 2.1, -0.1], [c + 1.35, 1.15], [c + 0.1, 1.5], [c - 1.1, 1.2]].reverse()), 'ink', 0, 0.28);
    flat(m([[c - 1, 2.6], [c, 3], [c + 1.2, 2.7], [c + 1.1, 3.05], [c, 3.4], [c - 1, 3]].reverse()), 'brow', 0, 0.2);
  }
  flat([[-0.9, -4.5], [-0.3, -4.95], [0.3, -4.95], [0.9, -4.5], [0.35, -5.4], [-0.35, -5.4]].reverse(), 'iris', 0, 0.16);
  if (rig.spec.head.ears === 'long') for (const s of [-1, 1]) { const e = add(new THREE.ConeGeometry(1.7, 8, 10), 'skin', { shade: false }); e.scale.z = 0.55; put(e, V(s * 7.8, -3, -3.2), V(s * 4.6, 0.4, -5.6)); }
  const nose = add(new THREE.ConeGeometry(0.38, 1, 4), 'skin', { light: 0.05 }); nose.position.copy(onFace(0, -2.9, 0.1)); nose.rotation.x = -0.4;
  return g;
}
export const DOLL = ['skin', 'torso', 'leg_l', 'leg_r', 'arm_l', 'arm_r', 'foot_l', 'foot_r', 'ink', 'iris', 'white', 'brow', 'blush'];
