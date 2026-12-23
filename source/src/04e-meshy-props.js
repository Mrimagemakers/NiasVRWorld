// ═════════════════════════════════════════════════════════════════════════════
//  REALISTIC PROPS (Meshy AI models) — garden shade trees, rose bushes, rocks,
//  plaza benches and lamp posts. The procedural shapes above appear instantly;
//  once each model downloads it takes over the same spots (same instances, same
//  culling), so nothing else in the game changes. If a model can't load, the
//  procedural shape simply stays. Phones and headsets load lighter copies.
// ═════════════════════════════════════════════════════════════════════════════
(async () => {
  const LITE = isMobile || Q.headset;
  const DIR = `./assets/props/${LITE ? 'lite' : 'hd'}/`;
  let GLTFLoader;
  try { ({ GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js')); } catch (e) { return; }
  const loader = new GLTFLoader();
  const load = (name) => new Promise((res) => loader.load(DIR + name + '.glb', (g) => res(g.scene), undefined, () => res(null)));
  // one mesh → geometry standing on y = 0, centred, scaled to `h` metres tall
  function proto(root, h) {
    if (!root) return null;
    root.updateMatrixWorld(true); let mesh = null;
    root.traverse((o) => { if (o.isMesh && !mesh) mesh = o; });
    if (!mesh) return null;
    const g = mesh.geometry.clone(); g.applyMatrix4(mesh.matrixWorld); g.computeBoundingBox();
    const bb = g.boundingBox, s = h / Math.max(1e-4, bb.max.y - bb.min.y);
    g.translate(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2); g.scale(s, s, s);
    g.computeBoundingSphere(); g.computeBoundingBox();
    const m = mesh.material; m.envMapIntensity = 1.0;
    if (m.map) m.map.anisotropy = LITE ? 2 : 8;
    return { g, m };
  }
  const WHITE = new THREE.Color(1, 1, 1);
  function swapInstanced(im, P) {
    if (!im || !P) return;
    im.geometry = P.g; im.material = P.m; im.boundingSphere = null; im.boundingBox = null;
    if (im.instanceColor) { for (let i = 0; i < im.count; i++) im.setColorAt(i, WHITE); im.instanceColor.needsUpdate = true; }
  }

  // trees first: they are the biggest change on screen
  const [oak, blossom] = await Promise.all([load('tree-oak'), load('tree-blossom')]);
  const T = { oak: proto(oak, 6.6), blossom: proto(blossom, 6.2) };
  for (const { pi, tr, lf } of PROPS.trees) {
    if (pi > 2) continue;                       // the far Whisperwood ring stays light (fog hides it)
    const P = pi === 2 ? (T.blossom || T.oak) : (T.oak || T.blossom); if (!P) continue;
    swapInstanced(tr, P); lf.count = 0;
  }
  const [bush, rock] = await Promise.all([load('bush-roses'), load('rock-mossy')]);
  const B = proto(bush, 1.25), R = proto(rock, 0.9);
  if (B) PROPS.bushes.forEach((im) => swapInstanced(im, B));
  if (R && PROPS.rocks) swapInstanced(PROPS.rocks, R);

  const [bench, lamp] = await Promise.all([load('bench'), load('lamp-post')]);
  const BE = proto(bench, 1.1), LA = proto(lamp, 4.0);
  if (BE) for (const b of PROPS.benches) {
    b.children.forEach((c) => { c.visible = false; });
    const m = new THREE.Mesh(BE.g, BE.m); m.castShadow = m.receiveShadow = true; m.position.z = -0.05; b.add(m);
  }
  if (LA) for (const { g, lan } of PROPS.lamps) {
    g.children.forEach((c) => { if (c !== lan) c.visible = false; });
    const m = new THREE.Mesh(LA.g, LA.m); m.castShadow = true; m.receiveShadow = true; g.add(m);
    lan.scale.setScalar(0.62); lan.position.y = 3.55;          // warm glow inside the new lantern
  }
  window.__propsReady = true;
})();
