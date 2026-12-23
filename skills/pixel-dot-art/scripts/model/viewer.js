// A page in which a model can be turned by hand: `dot.py model FILE.js --viewer`.
import * as THREE from 'three';
import { OrbitControls } from 'orbit';
import { meshes, studio, clay } from 'scene';

export function open(views) {
  const el = (id) => document.getElementById(id), R = new THREE.WebGLRenderer({ antialias: true, canvas: el('c') }), S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, 1, 5, 4000), ctl = new OrbitControls(cam, el('c'));
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; S.background = new THREE.Color(0xd8e2e8); ctl.enableDamping = true;
  const made = {}, show = (name) => {
    if (!made[name]) { const V = views[name](), root = meshes(V.groups); root.children.forEach((m) => { m.material = clay(m.userData.two); }); made[name] = { root, eye: V.eye, h: V.size[1] }; S.add(root); }
    for (const k in made) made[k].root.visible = k === name; document.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.textContent === name)));
    const box = new THREE.Box3().setFromObject(made[name].root), t = box.getCenter(new THREE.Vector3()), d = new THREE.Vector3(0, 0, 1).applyQuaternion(made[name].eye.quaternion);
    if (made[name].eye.isPerspectiveCamera) { cam.position.copy(made[name].eye.position); t.set(cam.position.x, made[name].h*.4, 0); } else cam.position.copy(t).addScaledVector(d, box.getSize(new THREE.Vector3()).length()*1.8);
    ctl.target.copy(t); S.children.filter((o) => o.isLight).forEach((o) => S.remove(o)); cam.lookAt(t); cam.updateMatrixWorld(); studio(S, cam, t, box.getSize(new THREE.Vector3()).length()*.6+10);
  };
  const names = Object.keys(views); if (names.length > 1) for (const n of names) { const b = document.createElement('button'); b.textContent = n; b.onclick = () => show(n); el('nav').append(b); }
  const fit = () => { R.setPixelRatio(Math.min(2, devicePixelRatio)); R.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth/innerHeight; cam.fov = cam.aspect < 1.6 ? Math.min(60, 24*1.6/cam.aspect) : 24; cam.updateProjectionMatrix(); }; addEventListener('resize', fit); fit();
  setTimeout(() => { show(names[0]); el('wait').remove(); window.ready = true; R.setAnimationLoop(() => { ctl.update(); R.render(S, cam); }); }, 60);
}
