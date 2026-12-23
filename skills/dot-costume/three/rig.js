// The skeleton of a figure in 3D, and how a pose moves it.
//
// World units are dots. A place is written as a dot of the game picture plus a depth: [x, y, near], where near
// counts dots towards the viewer from the upright axis of the body. A pose is written the same way, as whole
// dots away from the drawing the game gives:
//   { pelvis: [dx, dy], head: [dx, dy], hand_l: [dx, dy, near], foot_r: [dx, dy, near], toe_l: 20, twist: 6, lean: 4,
//     chest: [dx, dy], drag: { skirt: [dx, dy], hair: [dx, dy], wing: [dx, dy] }, weapon: [dx, dy, near],
//     hold_l: 6, hold_r: 0, hang: -2 }      degrees a held or a hanging thing turns, + clockwise in the picture
// Whole dots matter: a part that only moves keeps every dot it had, so nothing shimmers between two frames.
import * as THREE from 'three';
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
const UP = V(0, 1, 0), rad = d => d * Math.PI / 180;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const SIDES = 'LR';

export function makeRig(spec, pose = {}) {
  const yaw = rad(spec.yaw), pitch = rad(spec.pitch), ca = Math.cos(yaw), sa = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
  const CAM = V(-sa * cp, sp, ca * cp), RIGHT = V(ca, 0, sa), SCREEN_UP = V(sa * sp, cp, -ca * sp);    // to the viewer, picture right, picture up
  const [ox, oy] = spec.origin;
  const place = (x, y, near = 0) => {
    const a = x - ox, v = oy - y, z = v * sp / cp + near;
    return V(a * ca + v * sa * sp - z * sa * cp, v * cp + z * sp - spec.ground, a * sa - v * ca * sp + z * ca * cp);
  };
  const dotOf = p => { const q = p.clone().add(V(0, spec.ground, 0)); return [ox + q.dot(RIGHT), oy - q.dot(SCREEN_UP)]; };
  const move = ([dx = 0, dy = 0, near = 0] = []) => V(0, 0, 0).addScaledVector(RIGHT, dx).addScaledVector(SCREEN_UP, -dy).addScaledVector(CAM, near);
  const rest = Object.fromEntries(Object.entries(spec.joints).map(([k, v]) => [k, place(...v)]));
  rest.pelvis ||= rest.hiL.clone().lerp(rest.hiR, 0.5);
  const J = Object.fromEntries(Object.entries(rest).map(([k, v]) => [k, v.clone()])), notes = [];
  const drag = pose.drag || {}, still = !Object.keys(pose).length;

  // ---- trunk: the whole column moves with the hips; lean and twist grow towards the neck
  const lean = rad(pose.lean || 0), twist = rad(pose.twist || 0), side = UP.clone().cross(RIGHT).normalize(), hips = move(pose.pelvis);
  const yp = rest.pelvis.y, yn = rest.neck.y;
  const turn = y => { const g = smooth(yp, yp + (yn - yp) * 0.8, y); return new THREE.Quaternion().setFromAxisAngle(side, lean * g).multiply(new THREE.Quaternion().setFromAxisAngle(UP, twist * g)); };
  const axis = y => rest.pelvis.clone().lerp(rest.neck, (y - yp) / (yn - yp));
  const chest = move(pose.chest), breath = y => chest.clone().multiplyScalar(smooth(yp, yp + (yn - yp) * 0.8, y));      // the chest rises, hips and legs stay
  const bent = p => (lean || twist) ? p.clone().sub(axis(p.y)).applyQuaternion(turn(p.y)).add(rest.pelvis.clone().add(axis(p.y).sub(rest.pelvis).applyQuaternion(turn(p.y)))).add(hips) : p.clone().add(hips);
  const bend = p => pose.chest ? bent(p).add(breath(p.y)) : bent(p);

  // ---- limbs: two bones each; the hand and the foot keep their own angle and always land where the pose says.
  // A limb that is too short for that is stretched, and `notes` tells by how much.
  const two = (root, end, l1, l2, hint, name) => {
    const d = end.clone().sub(root), far = l1 + l2 - 0.01; let L = d.length();
    if (L > far) { if (L - far > 0.75) notes.push(`${name}: ${(L - far).toFixed(1)} dots out of reach`); l1 *= L / far; l2 *= L / far; }
    if (L < Math.abs(l1 - l2) + 0.05) { d.setLength(Math.abs(l1 - l2) + 0.05); L = d.length(); }
    const u = d.clone().normalize(), k = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - k * k));
    const out = hint.clone().addScaledVector(u, -hint.dot(u)); if (out.lengthSq() < 1e-6) out.copy(RIGHT); out.normalize();
    return { mid: root.clone().addScaledVector(u, k).addScaledVector(out, h), end: root.clone().add(d) };
  };
  const front = {}, turnOf = (a, b) => new THREE.Quaternion().setFromUnitVectors(a.clone().normalize(), b.clone().normalize());
  for (const s of SIDES) {
    const o = s.toLowerCase(), sh = rest['sh' + s], el = rest['el' + s], wr = rest['wr' + s], hi = rest['hi' + s], kn = rest['kn' + s], an = rest['an' + s];
    front['arm' + s] = V(0, 0, 1); front['leg' + s] = V(0, 0, 1);
    if (still) continue;
    J['sh' + s] = bend(sh);
    const a = two(J['sh' + s], wr.clone().add(hips).add(move(pose['hand_' + o])), sh.distanceTo(el), el.distanceTo(wr), el.clone().sub(sh.clone().lerp(wr, 0.5)).add(move(pose['elbow_' + o])), 'hand_' + o);
    J['el' + s] = a.mid; J['wr' + s] = a.end; J['ha' + s] = a.end.clone().add(rest['ha' + s]).sub(wr);
    front['arm' + s].applyQuaternion(turnOf(wr.clone().sub(sh), a.end.clone().sub(J['sh' + s])));
    J['hi' + s] = hi.clone().add(hips);
    const stands = hips.distanceTo(move(pose['foot_' + o])) < 0.01;       // a leg that stands still keeps its drawn knee
    const l = two(J['hi' + s], an.clone().add(move(pose['foot_' + o])), hi.distanceTo(kn), kn.distanceTo(an), RIGHT.clone().multiplyScalar(stands ? 0 : 3).add(kn.clone().sub(hi.clone().lerp(an, 0.5))).add(move(pose['knee_' + o])), 'foot_' + o);
    J['kn' + s] = l.mid; J['an' + s] = l.end;
    front['leg' + s].applyQuaternion(turnOf(an.clone().sub(hi), l.end.clone().sub(J['hi' + s])));
  }
  J.pelvis = rest.pelvis.clone().add(hips); J.neck = bend(rest.neck);
  J.head = bend(rest.head).add(move(pose.head));
  if (lean || twist) {                      // the head lands on a whole dot, so its drawing stays the same
    const a = dotOf(J.head), b = dotOf(rest.head); J.head.add(move([Math.round(a[0] - b[0]) - (a[0] - b[0]), Math.round(a[1] - b[1]) - (a[1] - b[1])]));
  }

  // ---- cloth: a garment is cut on the standing body, then every point of it rides along
  const [hang, hem] = spec.skirt || [yp + 6, yp - 22], pull = move(drag.skirt), legs = SIDES.split('').map(s => J['kn' + s].clone().sub(J.pelvis).sub(rest['kn' + s].clone().sub(rest.pelvis)));
  const rides = {
    torso: bend,
    skirt: p => {
      const k = smooth(hang, hem, p.y), q = p.clone().add(hips).addScaledVector(pull, k * k);
      if (still) return p.clone();
      const u = V(p.x - rest.pelvis.x, 0, p.z - rest.pelvis.z).normalize();
      for (let i = 0; i < 2; i++) {         // a knee that goes forward pushes the hem on its own side ahead of it
        const l = V(legs[i].x, 0, legs[i].z), n = l.length(); if (n < 0.01) continue;
        const home = V(rest['kn' + SIDES[i]].x - rest.pelvis.x, 0, rest['kn' + SIDES[i]].z - rest.pelvis.z), w = Math.max(0, u.dot(l.clone().addScaledVector(home, 0.8).normalize()));
        q.addScaledVector(l, k * w * w * (spec.push ?? 0.45));
      }
      return q;
    },
  };
  const snapped = (p, q) => { const a = dotOf(q), b = dotOf(p); return p.clone().add(move([Math.round(a[0] - b[0]), Math.round(a[1] - b[1]), q.clone().sub(p).dot(CAM) + 3])); };    // a little nearer, so it never sinks into the cloth
  // ride('skirt', geometry) bends it point by point; whole: true and small things (a bow, a brooch) go along as one
  // piece and by whole dots, so that they keep their drawing in every frame
  const ride = (kind, thing, { whole = false } = {}) => {
    if (still) return thing;
    const f = rides[kind];
    if (whole) { thing.computeBoundingSphere(); const c = thing.boundingSphere.center, d = snapped(c, f(c)).sub(c); thing.translate(d.x, d.y, d.z); return thing; }
    if (thing.isBufferGeometry) {
      const a = thing.attributes.position, p = V(0, 0, 0);
      for (let i = 0; i < a.count; i++) { p.fromBufferAttribute(a, i); const q = f(p); a.setXYZ(i, q.x, q.y, q.z); }
      a.needsUpdate = true; return smoothSeam(thing);
    }
    thing.position.copy(snapped(thing.position, f(thing.position))); return thing;
  };
  const feet = Object.fromEntries(SIDES.split('').map(s => {      // from the standing foot to the posed one
    const a = rest['an' + s], d = V(...spec.toe[s]).normalize(), q = new THREE.Quaternion().setFromAxisAngle(V(d.z, 0, -d.x).normalize(), rad(pose['toe_' + s.toLowerCase()] || 0));
    const go = p => p.clone().sub(a).applyQuaternion(q).add(J['an' + s]);
    return [s, { at: a, dir: d, turned: !still, q, go: thing => {
      if (still) return thing;
      if (thing.isBufferGeometry) { const b = thing.attributes.position, p = V(0, 0, 0); for (let i = 0; i < b.count; i++) { p.fromBufferAttribute(b, i); const r = go(p); b.setXYZ(i, r.x, r.y, r.z); } b.needsUpdate = true; return smoothSeam(thing); }
      thing.position.copy(go(thing.position)); thing.quaternion.premultiply(q); return thing;
    } }];
  }));
  // things that stay stiff and turn around one point, modelled where they stand in the rest pose: hold(thing, 'L') turns
  // around the fist and goes with the hand, hang(thing, point) around the point it hangs from and goes with the chest
  const around = (thing, c, to, deg) => {
    const q = new THREE.Quaternion().setFromAxisAngle(CAM, -rad(deg || 0));
    thing.position.sub(c).applyQuaternion(q).add(to); thing.quaternion.premultiply(q); return thing;
  };
  const holdThing = (thing, s) => around(thing, rest['ha' + s], J['ha' + s], pose['hold_' + s.toLowerCase()]);
  const hangThing = (thing, point) => around(thing, point, still ? point.clone() : snapped(point, bend(point)).addScaledVector(CAM, -3), pose.hang);
  const headTurn = rad(spec.head.turn + (pose.look || 0)), local = d => move(d).applyAxisAngle(UP, -headTurn);
  return { spec, pose, still, J, rest, CAM, RIGHT, SCREEN_UP, place, dotOf, move, bend, ride, hold: holdThing, hang: hangThing, front, feet, notes, hips,
    head: { at: J.head, turn: headTurn, look: pose.look || 0 }, drag: { hair: local(drag.hair), wing: move(drag.wing) }, trunk: spec.trunk };
}

// after its points moved, a closed ring needs one normal along the seam again
function smoothSeam(g) {
  const { nu, nv, closed } = g.userData; g.computeVertexNormals();
  if (closed) {
    const n = g.attributes.normal;
    for (let j = 0; j <= nv; j++) {
      const a = j * (nu + 1), b = a + nu, s = V(n.getX(a) + n.getX(b), n.getY(a) + n.getY(b), n.getZ(a) + n.getZ(b)).normalize();
      n.setXYZ(a, s.x, s.y, s.z); n.setXYZ(b, s.x, s.y, s.z);
    }
  }
  return g;
}
