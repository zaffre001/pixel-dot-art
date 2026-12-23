// The start of a new costume: a tight shirt and trousers cut from the thickness of the drawn body, so they fit every body that has a 3D figure.
// Copy the folder, change "body" in costume.json, then add the loose parts: hat, hair, skirt, the thing in the hand.
import * as THREE from 'three';
import { V, cloth, decal, keyed, lerp, limb, newId, rad, shell, surface } from 'dot3d/kit';
import { drape, girth, sizeOf } from 'dot3d/doll';

export default function costume(rig) {
  const { J, RIGHT, trunk } = rig, P = {}, part = p => P[p] ||= new THREE.Group();
  const add = (p, geo, mat, o = {}) => { const m = cloth(geo, mat, o); m.userData.at = o.at; part(p).add(m); return m; };
  const torso = (p, geo, mat, o) => add(p, rig.ride('torso', geo, o), mat, o);

  // ==== places as the picture has them, with columns and rows as `costume.py grid` shows them
  const [ox, oy] = rig.spec.origin, flat = Math.cos(rad(rig.spec.pitch)), eye = -rad(rig.spec.yaw);
  const tall = row => (oy - row) / flat - rig.spec.ground;                 // height of a row
  const on = (sh, x, row, out = 0) => {                                    // the point of a shell that lands on dot (x, row)
    let y = tall(row), a = eye;
    for (let k = 0; k < 6; k++) {
      let lo = eye - 1.5, hi = eye + 1.5;
      for (let i = 0; i < 22; i++) { a = (lo + hi) / 2; if (rig.dotOf(sh.at(a, y, out))[0] < x) lo = a; else hi = a; }
      y += (rig.dotOf(sh.at(a, y, out))[1] - row) / flat;
    }
    return sh.at(a, y, out);
  };

  // cloth from the outline you want: rows of [row, left column, right column, depth]; piece(first row, last row) is what add() takes
  const FRONT = V(-RIGHT.z, 0, RIGHT.x);
  const wrap = (rows, fold = () => 0) => {
    const keys = rows.map(([r, l, q, d]) => [tall(r), (l + q) / 2 - ox, (q - l) / 2, d]).sort((a, b) => a[0] - b[0]);
    const at = (a, y, out = 0) => {
      const [c, w, d] = keyed(keys, y), k = 1 + fold(a, y), s = V(Math.sin(a), 0, Math.cos(a));
      return V(0, y, 0).addScaledVector(RIGHT, c + s.dot(RIGHT) * (w * k + out)).addScaledVector(FRONT, s.dot(FRONT) * (d * k + out));
    };
    return { at, piece: (r0, r1, out = 0) => surface((u, v) => at(u * 2 * Math.PI, lerp(tall(r1), tall(r0), v), out), 200, 24, true) };
  };
  // a group on the head, as large as this head: put hair and hats into it
  const head = p => { const g = new THREE.Group(); g.position.copy(rig.head.at); g.rotation.y = rig.head.turn; g.scale.set(...sizeOf(rig, 'head')); part(p).add(g); return g; };

  // ==== snug parts: the body's own thickness and 0.8 of a dot
  const grown = trunk.map(r => [r[0], r[1] + 0.8, r[2] + 0.8, r[3] + 0.8, ...r.slice(4)]), body = shell(grown), id = newId();
  const low = grown[0][0], top = grown[grown.length - 1][0], waist = low + (top - low) * 0.3;
  torso('coat', body.piece(waist, top, { nu: 60 }), 'main', { id, back: 'main' });
  const near = s => J['hi' + s].z - J['hi' + s].x, front = near('L') > near('R') ? 'L' : 'R', seat = newId();      // the thigh in front hides part of the other
  torso('pants', body.piece(low, waist, { nu: 60 }), 'second', { id: seat, back: 'second', shadow: false });
  for (const s of 'LR') {
    add('coat', limb([J['sh' + s], J['el' + s], J['wr' + s]], t => girth(rig, 'arm' + s)(t) + 0.8, { t1: 0.9, capStart: true, front: rig.front['arm' + s] }), 'main', { id, back: 'main' });
    add('pants', limb([J['hi' + s], J['kn' + s], J['an' + s]], t => girth(rig, 'leg' + s)(t) + 0.8, { t1: 0.95, capStart: true, front: rig.front['leg' + s] }), 'second', { id: s === front ? seat : newId(), back: 'second' });      // a line only where the far thigh begins
  }

  // ==== a small thing set on dots of the picture: three by three dots, left of the middle of the chest
  const [cx, cy] = rig.dotOf(body.at(eye, waist + (top - waist) * 0.62)).map(Math.round);
  torso('badge', decal([[0, 0], [3, 0], [3, 3], [0, 3]], (u, v) => on(body, cx - 4 + u, cy + 3 - v, 1)), 'accent', { tone: 3, shadow: false });
  return P;
}
