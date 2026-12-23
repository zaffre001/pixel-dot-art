// From parts to a picture: groups of parts, their place in the world, and the eye that looks at them.
// The world: x to the right, y up, z toward the viewer; the floor is y = 0.
import * as THREE from 'three';
import { Solid } from 'solid';

const FSU = new THREE.Matrix4().set(1, 0, 0, 0,  0, 0, 1, 0,  0, -1, 0, 0,  0, 0, 0, 1);          // [f, s, u] -> x, y, z
/** A group of parts and marks. p.part(name, mat, Solid or mesh, options) adds a part and gives it back.
 *  options: step = size of the net (smaller = finer), two = both sides show (cloth), weight = how strongly it claims a dot it only partly fills (thin things 1.3-2). */
export function group(name = '') {
  const G = { name, parts: [], marks: {}, spot: null };
  G.part = (part, mat, S, o = {}) => { G.parts.push({ name: part, mat, S, ...o }); return S; };
  return G;
}
/** stand a figure (built in [f, s, u]) in the world. yaw: 0 = it looks to the right, 90 = at us, 180 = to the left (degrees) */
export function place(G, at = [0, 0, 0], yaw = 40, scale = 1) {
  const spot = new THREE.Matrix4().makeTranslation(...at).multiply(new THREE.Matrix4().makeRotationY(-yaw*Math.PI/180)).multiply(new THREE.Matrix4().makeScale(scale, scale, scale)).multiply(FSU);
  return { ...G, spot };
}
/** an eye without perspective, for single figures and things. pitch: how far it looks down.   at: a point of the world that lands on the dot `on` of a w x h picture */
export function flat(w, h, { pitch = 15, yaw = 0, at = [0, 0, 0], on = [w/2, h-4] } = {}) {
  const c = new THREE.OrthographicCamera(-on[0], w-on[0], on[1], on[1]-h, 1, 1400), a = yaw*Math.PI/180, p = pitch*Math.PI/180, t = new THREE.Vector3(...at);
  c.position.set(t.x+Math.sin(a)*Math.cos(p)*600, t.y+Math.sin(p)*600, t.z+Math.cos(a)*Math.cos(p)*600); c.lookAt(t); c.updateMatrixWorld(); return c;
}
/** an eye with perspective, for places. The picture is a window that stands at z = 0, its lower left corner at (left, bottom); one unit there is one dot.
 *  The eye is `far` in front of it at the height `eye` (the horizon). Uprights stay upright. */
export function deep(w, h, { left = -w/2, bottom = -24, eye = 122, far = 460, x = left+w/2 } = {}) {
  const c = new THREE.PerspectiveCamera(), n = 50, k = n/far; c.position.set(x, eye, far);
  c.projectionMatrix.makePerspective((left-x)*k, (left+w-x)*k, (bottom+h-eye)*k, (bottom-eye)*k, n, 1400); c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); c.updateMatrixWorld(); return c;
}
const nets = new Map();
/** parts -> meshes; a Solid is netted once, however many pictures show it */
export function meshes(groups) {
  const root = new THREE.Group();
  for (const G of groups) for (const p of G.parts) {
    if (!nets.has(p.S)) nets.set(p.S, p.S instanceof Solid ? p.S.mesh(p.step ?? .6) : p.S);
    const m = new THREE.Mesh(nets.get(p.S)); m.matrixAutoUpdate = false; if (G.spot) m.matrix.copy(G.spot);
    m.userData = { name: G.name ? G.name+'/'+p.name : p.name, mat: p.mat, weight: p.weight ?? 1, two: !!p.two, figure: !!G.spot }; m.castShadow = m.receiveShadow = true; root.add(m);
  }
  root.updateMatrixWorld(true); return root;
}
const CLAY = 0xb9b4ae;
/** the light of a sculptor's studio */
export function studio(S, cam, target, size) {
  S.add(new THREE.HemisphereLight(0xcfe0ff, 0x8a7060, 1.5)); const sun = new THREE.DirectionalLight(0xfff0dc, 2.6), k = new THREE.Vector3(-.58, .66, .48).applyQuaternion(cam.quaternion);
  sun.position.copy(target).addScaledVector(k, size*1.6); sun.target.position.copy(target); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.normalBias = .6;
  Object.assign(sun.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: 1, far: size*4 }); S.add(sun, sun.target);
}
export const clay = (two) => new THREE.MeshStandardMaterial({ color: CLAY, roughness: .9, side: two ? THREE.DoubleSide : THREE.FrontSide });
