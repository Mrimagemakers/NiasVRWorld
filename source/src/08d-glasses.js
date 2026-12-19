// ═════════════════════════════════════════════════════════════════════════════
//  SMART GLASSES
//  • Display glasses (XREAL, VITURE, Rokid, RayNeo, Lenovo Legion Glasses…) plugged
//    into a phone, tablet, laptop or handheld: "Glasses mode" keeps everything inside
//    the sharp middle of the view and enlarges text and buttons; "See-through sky"
//    paints the sky black, so on see-through lenses the garden floats in your room
//    (black shows as clear on these glasses).
//  • WebXR glasses and headsets (Android XR glasses, Magic Leap 2, Snap Spectacles,
//    Apple Vision Pro, Meta Quest, Pico): the garden opens all around you; on
//    see-through glasses it is drawn without a sky so you still see your room.
//  Turn on with the 👓 button, or open the page with ?glasses=1 (?glasses=0 turns it off).
// ═════════════════════════════════════════════════════════════════════════════
const GLASSES = { on: false, clear: false, xrVR: false, xrAR: false, session: null, local: false, saved: null };
(function () {
  let q = null; try { q = new URLSearchParams(location.search).get('glasses'); } catch (e) {}
  let st = {}; try { st = JSON.parse(localStorage.getItem('nvw:glasses') || '{}') || {}; } catch (e) {}
  if (q === '1') st = { on: true, clear: st.clear ?? true }; if (q === '0') st = { on: false, clear: false };
  GLASSES.on = !!st.on; GLASSES.clear = !!st.clear;
})();
function glassesSave() { try { localStorage.setItem('nvw:glasses', JSON.stringify({ on: GLASSES.on, clear: GLASSES.clear })); } catch (e) {} }
function glassesSky(clear) {
  // black sky + black fog: on see-through display glasses black is transparent, so the room shows through
  if (clear) {
    if (!GLASSES.saved) GLASSES.saved = { bg: scene.background, fog: scene.fog ? scene.fog.color.clone() : null, near: scene.fog?.near, far: scene.fog?.far };
    sky.visible = false; scene.background = new THREE.Color(0x000000);
    if (scene.fog) { scene.fog.color.set(0x000000); scene.fog.near = 40; scene.fog.far = 130; }
  } else if (GLASSES.saved) {
    sky.visible = true; scene.background = GLASSES.saved.bg;
    if (scene.fog && GLASSES.saved.fog) { scene.fog.color.copy(GLASSES.saved.fog); scene.fog.near = GLASSES.saved.near; scene.fog.far = GLASSES.saved.far; }
    GLASSES.saved = null;
  }
}
function glassesApply() {
  document.body.classList.toggle('glasses', GLASSES.on);
  glassesSky(GLASSES.on && GLASSES.clear);
  const b = document.getElementById('glasses-hud'); if (b) b.classList.toggle('on', GLASSES.on);
  glassesRender();
}
window.setGlasses = (on, clear) => {
  if (on !== undefined) GLASSES.on = !!on; if (clear !== undefined) GLASSES.clear = !!clear;
  glassesSave(); glassesApply();
  try { showToast(GLASSES.on ? `👓 Glasses mode on${GLASSES.clear ? ' · see-through sky' : ''}. A Bluetooth game controller makes it easiest to play.` : '👓 Glasses mode off.'); } catch (e) {}
};

// ─── Glasses window ─────────────────────────────────────────────────────────
function glassesRender() {
  const d = document.getElementById('glasses-dlg'); if (!d) return;
  d.querySelector('#gl-mode').checked = GLASSES.on; d.querySelector('#gl-clear').checked = GLASSES.clear;
  const xr = d.querySelector('#gl-xr'), note = d.querySelector('#gl-xr-note');
  xr.style.display = GLASSES.xrAR || GLASSES.xrVR ? 'inline-block' : 'none';
  xr.textContent = GLASSES.xrAR && !GLASSES.xrVR ? '👓 Step into the garden (glasses)' : '🥽 Step into the garden (VR)';
  note.textContent = GLASSES.xrAR || GLASSES.xrVR ? 'Your device supports WebXR. Pinch, tap or pull a trigger to talk, play and teleport; a controller\'s thumbsticks walk and turn.'
    : 'Open this page in your glasses\' own browser (Android XR, Magic Leap 2, Snap Spectacles, Vision Pro, Quest) to step inside. On display glasses, just use Glasses mode above.';
  const pad = d.querySelector('#gl-pad');
  pad.textContent = PAD.idx >= 0 ? `🎮 Controller connected (${PAD.kind === 'ps' ? 'PlayStation' : PAD.kind === 'xbox' ? 'Xbox' : PAD.kind === 'switch' ? 'Switch' : 'game controller'}).` : '🎮 No controller yet: pair an Xbox, PlayStation or Switch controller over Bluetooth (or plug it in) and press any button.';
}
window.openGlasses = () => { const d = document.getElementById('glasses-dlg'); if (!d) return; glassesRender(); try { d.showModal(); } catch (e) { d.setAttribute('open', ''); } setTimeout(() => { if (PAD.idx >= 0) padFocus(padFirst(d)); }, 60); };
window.closeGlasses = () => { const d = document.getElementById('glasses-dlg'); if (d) { try { d.close(); } catch (e) { d.removeAttribute('open'); } } };

// ─── WebXR: glasses that only do "immersive-ar" (see-through) get their own entry ─
async function glassesXR() {
  if (!navigator.xr) return;
  GLASSES.xrVR = await navigator.xr.isSessionSupported('immersive-vr').catch(() => false);
  GLASSES.xrAR = await navigator.xr.isSessionSupported('immersive-ar').catch(() => false);
  glassesRender();
}
window.enterGlassesXR = async () => {
  if (renderer.xr.isPresenting) return;
  if (!GLASSES.xrAR || GLASSES.xrVR) { const vb = document.getElementById('VRButton'); closeGlasses(); if (vb) vb.click(); else enterXR(); return; }
  if (!started) { try { window.__enterGarden(); } catch (e) {} }
  closeGlasses(); SFX.unlock();
  const opt = ['local-floor', 'bounded-floor', 'hand-tracking', 'layers'];
  let session = null, local = false;
  try { session = await navigator.xr.requestSession('immersive-ar', { requiredFeatures: ['local-floor'], optionalFeatures: opt }); }
  catch (e) { try { session = await navigator.xr.requestSession('immersive-ar', { optionalFeatures: opt }); local = true; } catch (e2) { try { showToast('👓 Your glasses didn\'t open the garden (' + (e2.message || e2.name) + ').'); } catch (e3) {} return; } }
  GLASSES.session = session; GLASSES.local = local;
  glassesSky(true);                                   // see-through: no sky dome over your room
  renderer.xr.setReferenceSpaceType(local ? 'local' : 'local-floor');
  try { await renderer.xr.setSession(session); } catch (e) { GLASSES.session = null; glassesSky(GLASSES.on && GLASSES.clear); try { showToast('👓 Could not start: ' + (e.message || e.name)); } catch (e2) {} return; }
  session.addEventListener('end', () => { GLASSES.session = null; renderer.xr.setReferenceSpaceType('local-floor'); glassesSky(GLASSES.on && GLASSES.clear); });
};
// with a "local" space the viewer starts at eye height instead of on the floor
function glassesFloorOffset() { return GLASSES.session && GLASSES.local ? -1.5 : 0; }

glassesApply();
setTimeout(glassesXR, 400);
// read-only state peek used by automated tests
window.__nvwState = () => ({ started, x: +controls.target.x.toFixed(2), z: +controls.target.z.toFixed(2), map: !!WMAP.open, sky: sky.visible, pad: PAD.idx, glasses: GLASSES.on });
