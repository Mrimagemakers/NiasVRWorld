// ═════════════════════════════════════════════════════════════════════════════
//  GAME CONTROLLERS — Xbox, PlayStation, Switch Pro and other Bluetooth/USB pads
//  (browser Gamepad API, "standard" button layout). Works on computers, phones,
//  tablets, TVs and with display glasses (XREAL, VITURE, Rokid, RayNeo…).
//
//  In the garden:  left stick walk (push all the way to run) · right stick look
//                  A/✕ talk, play, use · X/□ world map · Y/△ journal
//                  LT/RT zoom out/in · D-pad walk · Start/Options: buttons menu
//  In menus:       D-pad or left stick moves the gold highlight · A/✕ presses
//                  B/○ goes back / closes
// ═════════════════════════════════════════════════════════════════════════════
const PAD = { idx: -1, kind: 'generic', prev: [], navAt: 0, menuMode: false, focus: null, seen: false, run: false, lastDir: null };
const PAD_LABELS = {
  xbox:    { a: 'A', b: 'B', x: 'X', y: 'Y', start: 'Menu ☰', lt: 'LT', rt: 'RT' },
  ps:      { a: '✕', b: '○', x: '□', y: '△', start: 'Options', lt: 'L2', rt: 'R2' },
  switch:  { a: 'B', b: 'A', x: 'Y', y: 'X', start: '+', lt: 'ZL', rt: 'ZR' },
  generic: { a: 'A', b: 'B', x: 'X', y: 'Y', start: 'Start', lt: 'LT', rt: 'RT' },
};
function padKind(id) {
  id = (id || '').toLowerCase();
  if (/045e|xbox|xinput|microsoft/.test(id)) return 'xbox';
  if (/054c|dualsense|dualshock|playstation|wireless controller/.test(id)) return 'ps';
  if (/057e|nintendo|pro controller|joy-con/.test(id)) return 'switch';
  return 'generic';
}
const padL = () => PAD_LABELS[PAD.kind] || PAD_LABELS.generic;
function padHelp() {
  const L = padL();
  return `🎮 Controller ready! Left stick: walk · Right stick: look · ${L.a}: talk & play · ${L.x}: map · ${L.y}: journal · ${L.b}: back · ${L.start}: menu buttons`;
}
addEventListener('gamepadconnected', (e) => {
  PAD.idx = e.gamepad.index; PAD.kind = padKind(e.gamepad.id); PAD.prev = [];
  document.body.classList.add('pad-on');
  try { showToast(padHelp()); } catch (err) {}
  if (!started) padFocus(padFirst(padScope()));
});
addEventListener('gamepaddisconnected', (e) => {
  if (e.gamepad.index !== PAD.idx) return; PAD.idx = -1; document.body.classList.remove('pad-on'); padFocus(null); PAD.menuMode = false;
  try { showToast('🎮 Controller disconnected.'); } catch (err) {}
});
function padGet() {
  let list = []; try { list = navigator.getGamepads ? [...navigator.getGamepads()] : []; } catch (e) { return null; }
  if (PAD.idx >= 0 && list[PAD.idx] && list[PAD.idx].connected) return list[PAD.idx];
  const g = list.find(p => p && p.connected && p.buttons.length >= 4);
  if (g) { PAD.idx = g.index; PAD.kind = padKind(g.id); document.body.classList.add('pad-on'); }
  return g || null;
}
// a little buzz on right / wrong answers (Xbox, DualSense and most Chrome/Edge pads)
function padRumble(strong = 0.5, weak = 0.3, ms = 120) {
  const g = padGet(); const a = g && g.vibrationActuator; if (!a || !a.playEffect) return;
  try { a.playEffect(a.type || 'dual-rumble', { duration: ms, strongMagnitude: strong, weakMagnitude: weak }); } catch (e) {}
}
{ const r0 = SFX.right, w0 = SFX.wrong, v0 = SFX.win;
  SFX.right = () => { r0(); padRumble(0.15, 0.6, 140); };
  SFX.wrong = () => { w0(); padRumble(0.7, 0.2, 220); };
  SFX.win = () => { v0(); padRumble(0.5, 0.8, 450); }; }

// ─── Menus: which window is on top, and moving the highlight around it ───────
const PAD_SEL = 'button, a[href], [role="button"], input:not([type=hidden]), select, textarea, .wm-item, [tabindex]:not([tabindex="-1"])';
const shownEl = (el) => { if (!el) return false; const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return false; const r = el.getBoundingClientRect(); return r.width > 2 && r.height > 2; };
function padScope() {
  const dlg = [...document.querySelectorAll('dialog[open]')].pop(); if (dlg) return dlg;
  for (const id of ['worldmap', 'game-panel', 'journal', 'events-panel']) { const el = document.getElementById(id); if (el && shownEl(el)) return el; }
  if (AR.active) { const h = document.getElementById('ar-hud'); if (h && shownEl(h)) return h; }
  const ts = document.getElementById('title-screen'); if (ts && shownEl(ts)) return ts;
  if (PAD.menuMode) return document.getElementById('hud-bar');
  return null;
}
const padItems = (sc) => sc ? [...sc.querySelectorAll(PAD_SEL)].filter(e => !e.disabled && e.tagName !== 'CANVAS' && shownEl(e) && e.closest('[aria-hidden="true"]') == null) : [];
function padFirst(sc) {
  const it = padItems(sc); if (!it.length) return null;
  return it.find(e => e.id === 'start-btn') || it.find(e => /primary|gold|g-opt|answer/.test(e.className)) || it.find(e => !/close|✕|^x$/i.test((e.className + ' ' + e.textContent).trim())) || it[0];
}
function padFocus(el) {
  if (PAD.focus) PAD.focus.classList.remove('pad-focus');
  PAD.focus = el || null; if (!el) return;
  el.classList.add('pad-focus'); try { el.focus({ preventScroll: true }); } catch (e) {}
  try { el.scrollIntoView({ block: 'nearest', inline: 'nearest' }); } catch (e) {}
}
function padMove(dir) {           // spatial navigation: nearest item in that direction
  const sc = padScope(); const items = padItems(sc); if (!items.length) return;
  const cur = PAD.focus && items.includes(PAD.focus) ? PAD.focus : null;
  if (!cur) { padFocus(padFirst(sc)); return; }
  const a = cur.getBoundingClientRect(), ax = a.left + a.width / 2, ay = a.top + a.height / 2;
  let best = null, bs = Infinity;
  for (const e of items) {
    if (e === cur) continue; const b = e.getBoundingClientRect(), bx = b.left + b.width / 2, by = b.top + b.height / 2, dx = bx - ax, dy = by - ay;
    const along = dir === 'left' ? -dx : dir === 'right' ? dx : dir === 'up' ? -dy : dy, across = dir === 'left' || dir === 'right' ? Math.abs(dy) : Math.abs(dx);
    if (along <= 4) continue; const s = along + across * 2.2; if (s < bs) { bs = s; best = e; }
  }
  if (best) { padFocus(best); SFX.tap(); }
}
function padPress() {
  const sc = padScope(); if (!sc) return false;
  const el = PAD.focus && sc.contains(PAD.focus) && shownEl(PAD.focus) ? PAD.focus : null;
  if (!el) { padFocus(padFirst(sc)); return true; }
  if (/INPUT|TEXTAREA|SELECT/.test(el.tagName) && !/button|checkbox|radio|submit/.test(el.type || '')) { el.focus(); return true; }
  el.click(); SFX.unlock();
  setTimeout(() => { const s2 = padScope(); if (s2 && (!PAD.focus || !s2.contains(PAD.focus) || !shownEl(PAD.focus))) padFocus(padFirst(s2)); else if (!s2) padFocus(null); }, 120);
  return true;
}
function padBack() {
  const dlg = [...document.querySelectorAll('dialog[open]')].pop(); if (dlg) { dlg.close(); return; }
  if (WMAP.open) return closeWorldMap();
  if (GAME.open) return closeGame();
  for (const id of ['journal', 'events-panel']) {
    const p = document.getElementById(id); if (p && shownEl(p)) { const x = p.querySelector('.close, .x, [onclick*="close"]'); if (x) x.click(); else p.style.display = 'none'; return; }
  }
  if (AR.active) return closeAR();
  if (PAD.menuMode) { PAD.menuMode = false; padFocus(null); }
}

// ─── Per-frame: read the pad ─────────────────────────────────────────────────
const PAD_DZ = 0.2, padDz = (v) => Math.abs(v) < PAD_DZ ? 0 : (v - Math.sign(v) * PAD_DZ) / (1 - PAD_DZ);
PAD.move = { x: 0, y: 0 };
function padPoll(dt) {
  if (renderer.xr.isPresenting) return;               // headsets use their own controllers
  const g = padGet(); if (!g) return;
  const B = (i) => !!(g.buttons[i] && (g.buttons[i].pressed || g.buttons[i].value > 0.5)), val = (i) => (g.buttons[i] ? g.buttons[i].value : 0);
  const now = performance.now(), pressed = (i) => B(i) && !PAD.prev[i];
  const lx = padDz(g.axes[0] || 0), ly = padDz(g.axes[1] || 0), rx = padDz(g.axes[2] || 0), ry = padDz(g.axes[3] || 0);
  const dU = B(12), dD = B(13), dL = B(14), dR = B(15);
  if (!PAD.seen && g.buttons.some(b => b.pressed)) { PAD.seen = true; SFX.unlock(); }
  const sc = padScope();
  if (sc) {
    // menus: D-pad / left stick move the highlight (repeats while held), A presses, B goes back
    const dir = dU || ly < -0.6 ? 'up' : dD || ly > 0.6 ? 'down' : dL || lx < -0.6 ? 'left' : dR || lx > 0.6 ? 'right' : null;
    const fresh = (dU && !PAD.prev[12]) || (dD && !PAD.prev[13]) || (dL && !PAD.prev[14]) || (dR && !PAD.prev[15]) || (dir && !PAD.lastDir);
    if (dir && (fresh || now - PAD.navAt > 230)) { padMove(dir); PAD.navAt = now + (fresh ? 170 : 0); }
    PAD.lastDir = dir;
    if (AR.active && pressed(0) && !PAD.focus) padCatch();
    else if (pressed(0)) padPress();
    if (pressed(1)) padBack();
    if (pressed(9) && PAD.menuMode && sc.id === 'hud-bar') { PAD.menuMode = false; padFocus(null); }
    if (sc.id === 'worldmap' && pressed(2)) closeWorldMap();
    PAD.move.x = PAD.move.y = 0;
  } else {
    if (PAD.focus) padFocus(null);
    PAD.lastDir = null;
    // garden: walk with the left stick or D-pad, look with the right stick
    PAD.move.x = lx + (dR ? 1 : 0) - (dL ? 1 : 0); PAD.move.y = ly + (dD ? 1 : 0) - (dU ? 1 : 0);
    if (pressed(10)) PAD.run = !PAD.run;
    if (started && !AR.active && (rx || ry)) orbitBy(-rx * dt * 2.6, -ry * dt * 1.8);
    const zoom = val(7) - val(6);            // RT zooms in, LT zooms out
    if (started && Math.abs(zoom) > 0.08) { const off = camera.position.clone().sub(controls.target), L0 = off.length(), L1 = Math.min(controls.maxDistance, Math.max(controls.minDistance || 2, L0 * (1 - zoom * dt * 1.6))); camera.position.copy(controls.target).addScaledVector(off.normalize(), L1); }
    const db = document.getElementById('dialog-box'), talking = db && shownEl(db), play = document.getElementById('dialog-play');
    if (talking && pressed(1)) closeDialog();
    if (pressed(0)) {
      if (talking && play && shownEl(play)) { SFX.unlock(); play.click(); }
      else if (nearThing && !GAME.open) { SFX.unlock(); nearThing.act(); }
      else { const c = CHARS.filter(ch => ch.visible !== false).map(ch => [ch, ch.getWorldPosition(new THREE.Vector3()).distanceTo(controls.target)]).sort((a, b) => a[1] - b[1])[0]; if (c && c[1] < 6) talkTo(c[0]); }
    }
    if (pressed(2) && started) toggleWorldMap();
    if (pressed(3) && started) { try { openJournal(); } catch (e) {} }
    if (pressed(9) && started) { PAD.menuMode = true; padFocus(padFirst(document.getElementById('hud-bar'))); try { showToast(`🎮 Menu: D-pad picks a button, ${padL().a} presses it, ${padL().b} goes back to the garden.`); } catch (e) {} }
  }
  PAD.prev = g.buttons.map(b => b.pressed || b.value > 0.5);
}
// AR stage / camera game: A catches the butterfly nearest the middle of the screen
function padCatch() {
  if (!AR.active || !AR.flies || !AR.flies.length) return;
  const cam = AR.xr ? camera : AR.camera, v = new THREE.Vector3(); let best = null, bd = 0.6;
  for (const f of AR.flies) { f.getWorldPosition(v); v.project(cam); if (v.z > 1) continue; const d = Math.hypot(v.x, v.y); if (d < bd) { bd = d; best = f; } }
  if (best) arCatch(best);
}
// walking: called from the main loop alongside the keyboard and touch stick
function handlePad(dt) {
  if (GAME.open || AR.active || LIFTS.t >= 0 || WMAP.open || padScope()) return false;
  const mx = PAD.move.x, my = PAD.move.y, mag = Math.min(1.4, Math.hypot(mx, my)); if (mag < 0.05) return false;
  camera.getWorldDirection(_f); _f.y = 0; _f.normalize(); _r.crossVectors(_f, camera.up).normalize();
  const run = PAD.run || mag > 0.97, spd = (run ? 11 : 6.5) * dt * Math.min(1, mag);
  const nx = mx / Math.max(1, mag), ny = -my / Math.max(1, mag);
  moveFocus((_f.x * ny + _r.x * nx) * spd, (_f.z * ny + _r.z * nx) * spd); return true;
}
