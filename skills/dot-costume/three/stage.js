// One figure, one costume, one camera: the same scene gives the big drawings and the one-dot layers.
import * as THREE from 'three';
import { makeRig, V } from 'dot3d/rig';
import { Painter, setRamps, rgb } from 'dot3d/look';
import { doll, DOLL } from 'dot3d/doll';
const KEY = '#00ff00', NONE = '#0000ff';
export function makeStage(canvas, { spec, looks, costume = null }) {
  const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-50, 50, 50, -50, 10, 400), painter = new Painter(canvas), first = Object.keys(looks)[0];
  scene.add(new THREE.AmbientLight(0xffffff, 1.18));
  const key = new THREE.DirectionalLight(0xffffff, 2.0); scene.add(key, key.target);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.002; key.shadow.normalBias = 0.5; key.shadow.radius = 1;
  Object.assign(key.shadow.camera, { left: -62, right: 62, top: 66, bottom: -62, near: 10, far: 320 });
  const s = { scene, cam, painter, looks, fig: {}, parts: {}, view: { theta: 0, phi: 0, dist: 200, x: 57, y: 92, height: 124 } };
  const dress = kind => {                   // colors of the figure under the clothes
    const r = looks[s.lookName], plain = r.body || ['#7b7a88', '#92919e', '#a9a8b4', '#bfbec8', '#d4d3da'];
    const face = { skin: r.skin || plain, ink: r.lash || r.velvet, iris: r.iris || r.rose, white: r.white || r.lace, brow: r.brow || r.hair, blush: r.blush || r.rose };
    const t = Object.fromEntries(DOLL.map(k => [k, kind === 'key' ? Array(5).fill(KEY) : kind === 'grey' ? plain : face[k] || plain]));
    if (kind === 'rough') for (const k of DOLL) t[k] = Array(5).fill((spec.rough || ROUGH)[k] || ROUGH.torso);
    setRamps(t);
  };
  s.look = name => { s.lookName = name || first; setRamps(looks[s.lookName]); dress('body'); };
  s.pose = pose => {
    for (const g of [...Object.values(s.fig), ...Object.values(s.parts)]) { scene.remove(g); g.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.userData.cel?.dispose(); o.userData.id?.dispose(); } }); }
    const rig = s.rig = makeRig(spec, pose || {}); s.fig = doll(rig); s.parts = costume ? costume(rig) : {};
    for (const [k, g] of Object.entries(s.parts)) if (!g.isObject3D) delete s.parts[k];
    for (const g of [...Object.values(s.fig), ...Object.values(s.parts)]) scene.add(g);
    scene.updateMatrixWorld(true);
    const tall = rig.rest.head.y; s.mid = Math.max(46, tall / 2);          // a tall body needs a higher middle and a wider lamp
    const r = Math.max(62, s.mid + 20); if (tall > 95) { Object.assign(key.shadow.camera, { left: -r, right: r, top: r, bottom: -r }); key.shadow.camera.updateProjectionMatrix(); }
    return rig;
  };
  // theta: turned around the figure from the game view, phi: above it (radians); x, y: the middle, in dots of the game picture
  s.render = (w, h, { dot = 0, ground = NONE, mask = false, lines = true } = {}) => {
    const v = s.view, { CAM, RIGHT, place } = s.rig, d = CAM.clone(), pivot = place(v.x, v.y, spec.depth || 0);
    d.applyAxisAngle(RIGHT, -v.phi).applyAxisAngle(V(0, 1, 0), v.theta);
    scene.traverse(o => { if (o.userData.at) o.visible = (o.userData.at === 'dot') === !!dot; });
    cam.position.copy(pivot).addScaledVector(d, v.dist); cam.up.set(0, 1, 0); cam.lookAt(pivot);
    const hh = dot ? Math.floor(h / dot) / 2 : v.height / 2, ww = dot ? Math.floor(w / dot) / 2 : hh * w / h;
    Object.assign(cam, { left: -ww, right: ww, top: hh, bottom: -hh }); cam.updateProjectionMatrix();
    key.target.position.copy(V(2, s.mid, 0)).add(s.rig.hips);                   // the light walks along with the body
    const right = RIGHT.clone().applyAxisAngle(V(0, 1, 0), v.theta);         // and always comes from the upper left of the picture
    key.position.copy(key.target.position).addScaledVector(right, -70).addScaledVector(d, 100).add(V(0, 95, 0));
    painter.paint(scene, cam, w, h, dot, h / v.height, rgb(ground), { mask, lines });
  };
  // a layer: which costume parts are drawn, and what the figure under them looks like (key, grey, body, rough, none)
  s.layer = ({ w, h, look, only = null, omit = [], doll: kind = 'key', hide = [], view = {}, dot = 1, ground = NONE, mask = false, lines = kind !== 'rough' }) => {
    Object.assign(s.view, { theta: 0, phi: 0 }, view); s.look(look); dress(kind);
    for (const [k, g] of Object.entries(s.parts)) g.visible = (!only || only.includes(k)) && !omit.includes(k);
    for (const [k, g] of Object.entries(s.fig)) g.visible = kind !== 'none' && !hide.includes(k);
    for (const g of Object.values(s.fig)) g.traverse(o => { if (o.userData.face) o.visible = kind === 'key'; });
    s.render(w, h, { dot, ground, mask, lines });
  };
  s.look(first); return s;
}
// the first pass of an animation: a few flat colors that only tell the limbs apart, no light, no outline
export const ROUGH = { skin: '#e8a37f', torso: '#e8a37f', leg_l: '#c67a5e', leg_r: '#9c5444', arm_l: '#c67a5e', arm_r: '#9c5444', foot_l: '#7a3f3a', foot_r: '#5e3034', ink: '#5e3034', iris: '#5e3034', white: '#e8a37f', brow: '#e8a37f', blush: '#e8a37f' };
