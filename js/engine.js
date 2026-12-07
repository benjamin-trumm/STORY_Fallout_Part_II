// Die Drahtlande: Engine. Die Geschichte steht komplett in data/drahtlande_story.json.
async function start() {
let S;
try { S = await (await fetch('data/drahtlande_story.json')).json(); }
catch (e) { document.getElementById('scene').innerHTML = '<h2>Die Geschichte konnte nicht geladen werden</h2><p>Die Seite muss über einen Webserver laufen (z. B. VS Code „Live Server“), nicht per Doppelklick als Datei. Siehe README.md.</p>'; return; }
const V = S.variables, SC = S.scenes;
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const fresh = () => ({trust: Object.fromEntries(Object.entries(V.trust).map(([k, v]) => [k, v.start])), flags: {},
  haltung: Object.fromEntries(Object.keys(V.haltung).map(k => [k, 0])), spur: {...V.spur},
  counters: Object.fromEntries(Object.entries(V.counters).map(([k, v]) => [k, v.start])), scene: S.meta.start, fb: null, intro: true});
let st, hist = [];
const get = v => { const [a, b] = v.split('.'); return b !== undefined && ['trust','flags','haltung','spur'].includes(a) ? (st[a][b] ?? null) : (st.counters[v] ?? 0); };
const test = c => { if (!c) return true; if (c.all) return c.all.every(test); if (c.any) return c.any.some(test); if (c.not) return !test(c.not);
  const a = get(c.var), b = 'ref' in c ? get(c.ref) : c.value;
  switch (c.op) { case '==': return a === b; case '!=': return a !== b; }
  if (a === null || b === null) return false;
  return {'>=': a >= b, '<=': a <= b, '>': a > b, '<': a < b}[c.op]; };
const apply = (e, d) => { if (!test(e.if)) return; const [a, b] = e.var.split('.');
  let box = st.counters, key = e.var; if (b !== undefined && ['trust','flags','haltung','spur'].includes(a)) { box = st[a]; key = b; }
  const old = box[key] ?? 0; box[key] = e.op === 'set' ? e.value : (box[key] ?? 0) + e.value;
  if (a === 'trust') { const t = V.trust[key]; box[key] = Math.max(t.min, Math.min(t.max, box[key])); if (d) d[key] = (d[key] || 0) + box[key] - old; } };
const level = n => V.relationship_levels.find(l => n >= l.min && n <= l.max).label;
const save = () => { try { localStorage.setItem('drahtlande', JSON.stringify({st, hist})); } catch (e) { } };
const pref = (k, d) => { try { const v = localStorage.getItem('drahtlande_' + k); return v === null ? d : v === '1'; } catch (e) { return d; } };
const setPref = (k, v) => { try { localStorage.setItem('drahtlande_' + k, v ? '1' : '0'); } catch (e) { } };

// ---------- Himmel im Kopf ----------
function sky(off) {
  const s = $('sky');
  let h = `<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--sky1)"/><stop offset="1" style="stop-color:var(--sky2)"/></linearGradient>
  <radialGradient id="glow"><stop offset="0" style="stop-color:var(--neon);stop-opacity:.55"/><stop offset="1" style="stop-color:var(--neon);stop-opacity:0"/></radialGradient></defs>
  <rect width="860" height="220" fill="url(#g)"/>`;
  const bx = 700, by = 96;
  let star = ''; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, r = i % 2 ? 9 : 17; star += `M${bx} ${by} L${(bx + Math.cos(a) * r).toFixed(1)} ${(by + Math.sin(a) * r).toFixed(1)} `; }
  h += `<g class="beacon"><circle cx="${bx}" cy="${by}" r="46" fill="url(#glow)"/><path d="${star}" stroke="var(--neon)" stroke-width="1.6"/><circle cx="${bx}" cy="${by}" r="3" fill="var(--neon)"/>
    <path d="M${bx - 16} ${by + 34} h32 M${bx - 10} ${by + 44} h20" stroke="var(--neon)" stroke-width="2" opacity=".8"/></g>
    <path d="M${bx - 3} ${by + 22} L${bx - 7} 200 H${bx + 7} L${bx + 3} ${by + 22} Z" fill="var(--mesa)"/><ellipse cx="${bx}" cy="${by + 34}" rx="20" ry="4" fill="var(--mesa)"/>`;
  h += `<path d="M0 170 L40 150 H120 L140 138 H210 L232 160 L300 166 L360 146 H430 L450 162 L540 168 L600 150 H650 L672 170 L760 160 L800 140 H860 V220 H0 Z" fill="var(--mesa)" opacity=".85"/>
    <path d="M0 200 Q 200 186 430 196 T 860 192 V220 H0 Z" fill="var(--bg)"/>`;
  for (let i = 0; i < 6; i++) { const x = 30 + i * 112, y = 92 + (i % 2) * 6;
    h += `<path d="M${x} 214 L${x + 14} ${y} L${x + 28} 214 M${x + 4} ${y + 44} H${x + 24} M${x - 6} ${y + 12} H${x + 34}" stroke="#0a0805" stroke-width="3" fill="none"/>`;
    h += `<circle class="lamp" cx="${x + 14}" cy="${y - 6}" r="3.5"/>`; }
  h += `<path d="M0 106` + Array.from({length: 6}, (_, i) => ` Q ${-12 + i * 112} ${118 + (i % 2) * 6} ${30 + i * 112 - 6} ${104 + (i % 2) * 6}`).join('') + ` Q 650 122 700 ${by + 34}" stroke="var(--acc)" stroke-opacity=".45" fill="none"/>`;
  s.innerHTML = h; s.classList.toggle('off', off);
}

// ---------- Klang: alles mit Web Audio erzeugt, keine Original-Assets ----------
const AU = {ctx: null, master: null, hum: null, muted: pref('muted', false), lastHover: 0, noise: null};
Object.defineProperty(AU, 'fx', {get: () => !AU.muted});    // Effekte und Rauschen laufen, solange nicht stumm
Object.defineProperty(AU, 'humOn', {get: () => !AU.muted});
function ac() {
  if (!AU.ctx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null;
    AU.ctx = new C(); AU.master = AU.ctx.createGain(); AU.master.gain.value = volGain(); AU.master.connect(AU.ctx.destination);
    const n = AU.ctx.createBuffer(1, AU.ctx.sampleRate * .25, AU.ctx.sampleRate), d = n.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; AU.noise = n; }
  if (AU.ctx.state === 'suspended') AU.ctx.resume();
  return AU.ctx;
}
function blip(t, {type = 'sine', f0, f1 = f0, dur, vol, filt = null, q = 1, ftype = 'lowpass'}) {
  const c = AU.ctx, o = c.createOscillator(), g = c.createGain(); o.type = type;
  o.frequency.setValueAtTime(f0, t); if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + dur);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .003); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  let last = o; if (filt) { const f = c.createBiquadFilter(); f.type = ftype; f.frequency.value = filt; f.Q.value = q; o.connect(f); last = f; }
  last.connect(g).connect(AU.master); o.start(t); o.stop(t + dur + .02);
}
function crackle(t, {dur, vol, freq, q = 1, type = 'bandpass'}) {
  const c = AU.ctx, s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); if (vol <= 0) return;
  s.buffer = AU.noise; f.type = type; f.frequency.value = freq; f.Q.value = q;
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  s.connect(f).connect(g).connect(AU.master); s.start(t, Math.random() * .2); s.stop(t + dur + .02);
}
// Hover: ein winziges, trockenes Ticken wie das Rasten eines Drehrads am Armband-Terminal
function sndHover() {
  if (!AU.fx || !AU.ctx || AU.ctx.state !== 'running') return;
  const now = performance.now(); if (now - AU.lastHover < 45) return; AU.lastHover = now;
  const t = AU.ctx.currentTime;
  crackle(t, {dur: .009, vol: .02, freq: 3500, q: .7, type: 'highpass'});
  blip(t, {f0: 2600, f1: 2300, dur: .014, vol: .007});
}
// Klick: festes, kurzes Klacken eines Kippschalters, mit kleinem Körper und ohne Nachhall
function sndClick() {
  if (!AU.fx || !ac()) return;
  const t = AU.ctx.currentTime;
  crackle(t, {dur: .012, vol: .04, freq: 2200, q: .7, type: 'highpass'});
  crackle(t, {dur: .03, vol: .025, freq: 900, q: .5, type: 'lowpass'});
  blip(t, {f0: 1250, f1: 1050, dur: .026, vol: .012});
  blip(t, {f0: 210, f1: 140, dur: .035, vol: .03});
  crackle(t + .045, {dur: .007, vol: .015, freq: 3000, q: .7, type: 'highpass'});
}
// Rauschen: elektrisches Knistern wie am Kartenbildschirm eines Armband-Terminals.
// Ein summender Netzbrumm wie von einer Leuchtstoffröhre, darüber ein zischelndes, zerhacktes Bildschirmrauschen
// und vereinzelte Funkenknackser. Kein An- und Abschwellen, damit es nicht nach Wind oder Wasser klingt.
function hum(on) {
  if (on) { if (AU.hum || !ac()) return; const c = AU.ctx, t = c.currentTime, out = c.createGain();
    out.gain.setValueAtTime(0, t); out.gain.linearRampToValueAtTime(.12, t + .4); out.connect(AU.master); // bewusst leise, damit es beim Lesen nicht stört
    // Brummen: 60 Hz mit Obertönen, durch ein Band gefiltert, damit es schnarrt statt dröhnt
    const o1 = c.createOscillator(), o2 = c.createOscillator(), bp = c.createBiquadFilter(), bg = c.createGain();
    o1.type = 'sawtooth'; o1.frequency.value = 120; o2.type = 'square'; o2.frequency.value = 60;
    bp.type = 'bandpass'; bp.frequency.value = 520; bp.Q.value = 1.1; bg.gain.value = .009;
    const g2 = c.createGain(); g2.gain.value = .5; o1.connect(bp); o2.connect(g2).connect(bp); bp.connect(bg).connect(out);
    // Zischeln: weißes Rauschen, in kurze, unregelmäßige Fetzen zerhackt und grob gerastert
    const len = c.sampleRate * 2, buf = c.createBuffer(1, len, c.sampleRate), d = buf.getChannelData(0);
    let lvl = .5, left = 0, hold = 0, k = 0;
    for (let i = 0; i < len; i++) {
      if (left-- <= 0) { left = c.sampleRate * (.004 + Math.random() * .035); lvl = Math.random() < .2 ? 1 : .25 + Math.random() * .45; }
      if (k-- <= 0) { k = 2 + (Math.random() * 3 | 0); hold = Math.random() * 2 - 1; } // grobe Abtastung für digitalen Biss
      d[i] = hold * lvl; }
    const src = c.createBufferSource(); src.buffer = buf; src.loop = true;
    const hp = c.createBiquadFilter(), lp = c.createBiquadFilter(), ng = c.createGain();
    hp.type = 'highpass'; hp.frequency.value = 1800; lp.type = 'lowpass'; lp.frequency.value = 9000; ng.gain.value = .022;
    src.connect(hp).connect(lp).connect(ng).connect(out);
    // feines Pfeifen eines Röhrenbildschirms, kaum hörbar
    const wh = c.createOscillator(), wg = c.createGain(); wh.frequency.value = 7800; wg.gain.value = .0012; wh.connect(wg).connect(out);
    [o1, o2, src, wh].forEach(o => o.start());
    let alive = true; const pop = () => { if (!alive) return; const n = AU.ctx.currentTime;
      crackle(n, {dur: .0015 + Math.random() * .004, vol: .002 + Math.random() * .004, freq: 2500 + Math.random() * 3000, q: .7, type: 'highpass'});
      if (Math.random() < .12) for (let j = 1; j < 4; j++) crackle(n + j * .012, {dur: .002, vol: .003, freq: 3000, q: .7, type: 'highpass'});
      setTimeout(pop, 25 + Math.random() * (Math.random() < .2 ? 400 : 110)); };
    pop();
    AU.hum = {g: [out], osc: [o1, o2, src, wh], off: () => { alive = false; }};
  } else if (AU.hum) { const {g, osc, off} = AU.hum, t = AU.ctx.currentTime; off();
    g.forEach(x => { x.gain.cancelScheduledValues(t); x.gain.setValueAtTime(x.gain.value, t); x.gain.linearRampToValueAtTime(0, t + .3); });
    osc.forEach(o => o.stop(t + .4)); AU.hum = null; }
}
const dark = () => !st.intro && ['a1_prolog', 'h_dunkelheit', 's_schacht', 's_hebel'].includes(st.scene);
function syncSound() {
  $('mute').setAttribute('aria-pressed', !AU.muted); $('mute').title = AU.muted ? 'Ton wieder einschalten' : 'Ton stumm schalten';
  $('mute').closest('.vol').classList.toggle('muted', AU.muted);
  if (AU.ctx) hum(AU.humOn);
}
// Lautstärkeregler: steuert Rauschen und Effekte gemeinsam, wird gespeichert
const volGain = () => { const v = +$('vol').value / 100; return v * v * 1.3; };
try { const sv = localStorage.getItem('drahtlande_vol'); if (sv !== null) $('vol').value = sv; } catch (e) { }
const showVol = () => { $('volv').textContent = $('vol').value; $('vol').style.setProperty('--p', $('vol').value + '%'); };
showVol();
$('vol').addEventListener('input', () => { showVol(); try { localStorage.setItem('drahtlande_vol', $('vol').value); } catch (e) { }
  if (AU.master) AU.master.gain.setTargetAtTime(volGain(), AU.ctx.currentTime, .03); });
$('vol').addEventListener('change', () => { ac(); AU.master.gain.setTargetAtTime(volGain(), AU.ctx.currentTime, .03); sndClick(); });
// Klick auf „Lautstärke“: stumm schalten, erneuter Klick schaltet wieder ein
$('mute').addEventListener('click', () => { AU.muted = !AU.muted; setPref('muted', AU.muted); ac(); syncSound(); });
// Wer bei Stumm den Regler bewegt, will wieder Ton hören
$('vol').addEventListener('input', () => { if (AU.muted) { AU.muted = false; setPref('muted', false); syncSound(); } });
const SOUNDED = 'button,.map .pl';
document.addEventListener('pointerover', e => { if (e.pointerType !== 'mouse') return; const b = e.target.closest && e.target.closest(SOUNDED);
  if (b && !b.disabled && !(e.relatedTarget && b.contains(e.relatedTarget))) sndHover(); });
document.addEventListener('focusin', e => { if (e.target.matches && e.target.matches(':focus-visible') && e.target.closest(SOUNDED)) sndHover(); });
document.addEventListener('pointerdown', e => { const b = e.target.closest && e.target.closest(SOUNDED); if (b && !b.disabled) sndClick(); else ac(); }, true);
document.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.closest && e.target.closest(SOUNDED)) sndClick(); }, true);

// ---------- Uhr bis zur Wahl ----------
function dayOf() {
  if (st.intro) return 1; const s = SC[st.scene];
  if (s.ending) return 6; if (s.day) return s.day;
  return Math.min(4, 2 + (st.counters.spuren || 0));
}
function clock() {
  const d = dayOf(), late = d >= 4 && d <= 5;
  $('clock').innerHTML = Array.from({length: 5}, (_, i) => `<i class="${i < d ? 'on' : ''}${i === d - 1 ? ' now' : ''}"></i>`).join('');
  $('clock').classList.toggle('late', late); $('day').parentNode.classList.toggle('late', late);
  $('day').textContent = d === 6 ? 'Nach der Wahl' : d === 5 ? 'Tag 5 · Wahltag' : d === 4 ? 'Tag 4 · Vorabend der Wahl' : `Tag ${d} · noch ${5 - d} Tage bis zur Wahl`;
}

// ---------- Vertrauen ----------
const FC = {ncr: '#C8B07A', gen: '#FFB642', asche: '#C2452D'};
const track = (n, c) => `<div class="track" style="--c:${c}">${Array.from({length: 10}, (_, j) => `<i class="${j < n ? 'on' : ''}"></i>`).join('')}</div>`;
function meters(delta) {
  $('trust').innerHTML = Object.entries(V.trust).map(([k, t]) => { const n = st.trust[k], d = delta && delta[k];
    return `<div class="meter${d ? ' flash' : ''}"><b>${esc(t.short)}${d ? `<span class="delta ${d > 0 ? 'up' : 'down'}">${d > 0 ? '+' : '−'}${Math.abs(d)}</span>` : ''}</b><span>${esc(level(n))} · ${n}/10</span>${track(n, FC[k] || t.color)}</div>`; }).join('');
}

// ---------- Karte der Drahtlande ----------
const W = 860, H = 620;
const PLACES = {
  damm: {x: 742, y: 146, ic: 'damm', name: 'Damm', sub: 'Hauptschalter', lx: 712, ly: 152, a: 'end'},
  hemlock: {x: 626, y: 252, ic: 'stadt', name: 'Hemlock', sub: 'Umspannwerk · Hof · Spule', lx: 626, ly: 292, a: 'middle'},
  fort: {x: 560, y: 414, ic: 'fort', name: 'Fort Ostrander', sub: 'NCR · Mast 12', lx: 560, ly: 454, a: 'middle'},
  eldorado: {x: 404, y: 296, ic: 'salz', name: 'Eldorado-Senke', sub: 'Salzsee · Mast 60–180', lx: 404, ly: 362, a: 'middle'},
  mast247: {x: 262, y: 430, ic: 'mast', name: 'Mast 247', sub: 'Abschnitt 7', lx: 262, ly: 472, a: 'middle'},
  ivanpah: {x: 126, y: 552, ic: 'siedlung', name: 'Ivanpah-Ebene', sub: 'Grenzsiedlungen', lx: 146, ly: 559, a: 'start'},
  schlacke: {x: 806, y: 436, ic: 'schlacke', name: 'Schlackenhalde', sub: 'Ostufer', lx: 846, ly: 404, a: 'end'},
  west: {x: 46, y: 236, ic: 'west', name: 'Kalifornien', sub: 'nach Sacramento', lx: 20, ly: 276, a: 'start'}
};
const INFO = {
  damm: {f: ['ncr'], t: 'Die alte Staumauer am Colorado. Tief darunter liegt der Hauptschalter, an dem sich entscheidet, wohin der Strom fließt.'},
  hemlock: {f: ['ncr', 'gen'], t: 'Die Stadt am Umspannwerk. Im Hellen Viertel und im Hof regiert die NCR, im Schatten die Lichtgenossenschaft. Hier wohnt Tess.'},
  fort: {f: ['ncr'], t: 'Stützpunkt der NCR bei Mast 12. Depot, Funkraum und Kantine der Leitungssicherung, alles hinter doppeltem Stacheldraht.'},
  eldorado: {f: ['ncr'], t: 'Ein ausgetrockneter Salzsee. Zwischen Mast 60 und 180 stehen die Masten wie Skelette im weißen Staub.'},
  mast247: {f: ['ncr'], t: 'Tess’ Abschnitt, dreißig Meter über der Wüste. Hier hat jemand die Leitung durchtrennt.'},
  ivanpah: {f: ['ncr', 'asche'], t: 'Grenzsiedlungen zwischen Josuabäumen. Umkämpftes Land: Die NCR will es schützen, Trupps der Asche kommen über die Ebene.'},
  schlacke: {f: ['asche'], t: 'Schwarze Schlackenberge am Ostufer, jenseits des Colorado. Heimat der Asche, ohne einen Funken Strom aus der Leitung.'},
  west: {f: ['ncr'], t: 'Hier verlässt die Leitung die Mojave. Der Strom fließt nach Kalifornien, bis nach Sacramento.'}
};
const placeOf = id => {
  if (!id || id === 'a1_prolog') return 'mast247';
  if (id === 'ncr_1') return 'eldorado';
  if (id.startsWith('ncr_')) return 'fort';
  if (id.startsWith('asche_') || id === 'e_ost') return 'schlacke';
  if (id === 'h_mordax') return 'ivanpah';
  if (id === 'e_west') return 'west';
  if (id === 's_hebel') return 'damm';
  return 'hemlock';
};
const GOAL = {ncr_1: 'eldorado', gen_1: 'hemlock', asche_1: 'schlacke'};
const ICON = { // selbst gezeichnete Ortssymbole, Feld etwa -12 bis 12
  damm: '<path class="gl" d="M-10 -9 h5 M-2 -9 h5 M6 -9 h4"/><path class="gf" d="M-12 -5 Q0 3 12 -5 L9 9 Q0 12 -9 9 Z"/>',
  stadt: '<path class="gf" d="M-11 10 V1 h5 V-4 h5 V-9 h4 V-3 h4 V2 h4 V10 Z"/><path class="gl" d="M3 -12 l-2 4 h3 l-2 4"/>',
  fort: '<path class="gf" d="M-8 11 V-1 H8 V11 Z M-8 -1 V-5 H-4.5 V-1 Z M-1.5 -1 V-5 H1.5 V-1 Z M4.5 -1 V-5 H8 V-1 Z M0 -13 L8 -10.5 L0 -8 Z"/><path class="gl" d="M0 -13 V-5"/>',
  salz: '<ellipse class="gl" rx="11.5" ry="6.5"/><path class="gl" d="M-7 -1 L-3 1.5 L1 -2 L6 1 M-3 1.5 L-2 5 M1 -2 L2 -5"/>',
  mast: '<path class="gl" d="M-6 12 L0 -11 L6 12 M-4 5 H4 M-2.6 -1 H2.6 M-11 -5 H11 M-5 12 L3 5 M5 12 L-3 5 M-3 5 L2 -1 M3 5 L-2 -1"/><circle class="gf" cx="-11" cy="-3" r="1.8"/><circle class="gf" cx="11" cy="-3" r="1.8"/>',
  siedlung: '<path class="gf" d="M-11 11 V2 L-5 -4 L1 2 V11 Z"/><path class="gl" d="M7 11 V-3 M7 2 L4 -2 V-7 M7 0 L10 -4 V-9"/>',
  schlacke: '<path class="gf" d="M-12 10 L-5 -1 L-1 4 L4 -5 L12 10 Z"/><path class="gl" d="M3 -8 q2.5 -2 0 -4 q-2.5 -2 0 -4"/>',
  west: '<path class="gl" d="M2 12 V-11"/><path class="gf" d="M11 -10 H-4 L-10 -5.5 L-4 -1 H11 Z"/>'
};
// Glatte Linie durch Punkte (Catmull-Rom als Bézier)
const smooth = pts => { let d = `M${pts[0][0]} ${pts[0][1]}`;
  for (let i = 0; i < pts.length - 1; i++) { const p0 = pts[i - 1] || pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] || p2;
    d += ` C${(p1[0] + (p2[0] - p0[0]) / 6).toFixed(1)} ${(p1[1] + (p2[1] - p0[1]) / 6).toFixed(1)} ${(p2[0] - (p3[0] - p1[0]) / 6).toFixed(1)} ${(p2[1] - (p3[1] - p1[1]) / 6).toFixed(1)} ${p2[0]} ${p2[1]}`; }
  return d; };
const P = PLACES, xy = k => [P[k].x, P[k].y];
// Kartenrahmen wie auf einem Messblatt: Skalenstriche am Rand, Eckwinkel, Fadenkreuze in der Mitte der Seiten
function frame() {
  let t = '';
  for (let x = 10; x < W; x += 10) { const l = x % 100 === 30 ? 12 : x % 50 === 30 ? 8 : 4; t += `M${x} 0v${l}M${x} ${H}v${-l}`; }
  for (let y = 10; y < H; y += 10) { const l = y % 100 === 10 ? 12 : y % 50 === 10 ? 8 : 4; t += `M0 ${y}h${l}M${W} ${y}h${-l}`; }
  const c = 34, e = 10;
  const br = `M${e} ${e + c}V${e}H${e + c}M${W - e - c} ${e}H${W - e}V${e + c}M${W - e} ${H - e - c}V${H - e}H${W - e - c}M${e + c} ${H - e}H${e}V${H - e - c}`;
  const cross = (x, y) => `<circle cx="${x}" cy="${y}" r="11"/><path d="M${x - 19} ${y}h38M${x} ${y - 19}v38"/>`;
  return `<g class="frm" pointer-events="none"><rect x=".5" y=".5" width="${W - 1}" height="${H - 1}"/><path class="tk" d="${t}"/><path class="br" d="${br}"/>${cross(30, H / 2)}${cross(W - 30, H / 2)}${cross(W / 2, 30)}${cross(W / 2, H - 30)}</g>`;
}
function mapSVG() {
  let seed = 11; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  let h = `<svg class="map" id="map" viewBox="0 0 ${W} ${H}" role="group" aria-label="Karte der Drahtlande">
  <defs><filter id="relief" filterUnits="userSpaceOnUse" x="0" y="0" width="${W}" height="${H}" color-interpolation-filters="sRGB">
      <feGaussianBlur in="SourceAlpha" stdDeviation="11" result="m"/>
      <feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="6" seed="11" result="n"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1 0 0 0 0" result="na"/>
      <feComposite in="m" in2="na" operator="arithmetic" k1=".75" k2=".62" k3="0" k4="0" result="hm"/>
      <feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="3" seed="5" result="f"/>
      <feColorMatrix in="f" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  .5 0 0 0 0" result="fa"/>
      <feComposite in="hm" in2="na" operator="arithmetic" k1="0" k2="1" k3=".1" k4="0" result="hm2"/>
      <feComposite in="hm2" in2="fa" operator="arithmetic" k1="0" k2="1" k3=".06" k4="0" result="hgt"/>
      <feDiffuseLighting in="hgt" surfaceScale="30" diffuseConstant="1.1" lighting-color="#ffffff" result="lit"><feDistantLight azimuth="225" elevation="42"/></feDiffuseLighting>
      <feColorMatrix in="lit" type="matrix" values=".33 0 0 0 .01  0 .27 0 0 .008  0 0 .19 0 .004  0 0 0 0 1"/>
    </filter><filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14"/></filter><pattern id="g20" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#d9b878" stroke-opacity=".09" stroke-width="1"/></pattern><pattern id="g100" width="100" height="100" patternUnits="userSpaceOnUse" x="30" y="10"><path d="M100 0H0V100" fill="none" stroke="#d9b878" stroke-opacity=".13" stroke-width="1"/></pattern><radialGradient id="mv"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></radialGradient></defs>
  <rect width="${W}" height="${H}" fill="#2a2016"/>`;
  // Relief nach dem Vorbild der echten Landschaft südlich von Las Vegas (Nord oben):
  // Spring Mountains im Nordwesten, River Mountains nördlich von Hemlock, Black Canyon mit Eldorado und Black Mountains am Colorado,
  // McCullough-Kette zwischen Eldorado-Becken und Ivanpah-Tal, Highland- und New-York-Berge im Süden. Dazwischen weite, flache Becken.
  // Jeder Zug: breiter, flacher Schuttfächer (Bajada) und ein schmaler, hoher Kamm.
  const R = [
    {p: [[40,40],[110,70],[170,120],[210,170]], w: 70, o: .85},            // Spring Mountains, Hauptmassiv
    {p: [[20,150],[70,190],[110,215]], w: 30, o: .45},                       // Ausläufer nach Süden
    {p: [[130,290],[170,340],[205,392]], w: 22, o: .4},                      // Bird Spring Hills, niedrig
    {p: [[520,40],[575,85],[600,120]], w: 34, o: .6},                        // River Mountains, westlicher Teil
    {p: [[645,95],[680,70],[705,40]], w: 30, o: .55},                        // River Mountains, östlich der Passstraße
    {p: [[300,70],[292,140],[290,205]], w: 32, o: .7},                       // McCullough-Kette, Nordteil
    {p: [[318,330],[332,372],[348,402]], w: 26, o: .55},                     // McCullough-Kette, Südteil (Pass dazwischen)
    {p: [[688,300],[700,380],[690,470],[700,560],[690,620]], w: 34, o: .75},  // Eldorado Mountains, Westwand des Canyons
    {p: [[790,150],[805,230],[818,320],[808,380]], w: 38, o: .85},           // Black Mountains, Ostwand des Canyons
    {p: [[812,500],[830,560],[845,620]], w: 30, o: .65},                     // Black Mountains, Südteil
    {p: [[330,560],[400,540],[470,548],[530,575]], w: 34, o: .65},           // Highland Range
    {p: [[230,600],[290,585]], w: 22, o: .45}                                // New York Mountains, Ausläufer
  ];
  let masses = '';
  R.forEach(r => { const d = smooth(r.p);
    masses += `<path d="${d}" fill="none" stroke="#000" stroke-opacity="${(r.o * .22).toFixed(2)}" stroke-width="${r.w * 2.6}" stroke-linecap="round" stroke-linejoin="round"/>`;
    masses += `<path d="${d}" fill="none" stroke="#000" stroke-opacity="${(r.o * .5).toFixed(2)}" stroke-width="${r.w}" stroke-linecap="round" stroke-linejoin="round"/>`;
    masses += `<path d="${d}" fill="none" stroke="#000" stroke-opacity="${(r.o * .45).toFixed(2)}" stroke-width="${r.w * .35}" stroke-linecap="round" stroke-linejoin="round"/>`; });
  h += `<g filter="url(#relief)"><rect width="${W}" height="${H}" fill="#000" fill-opacity="0"/>${masses}</g>`;
  // Becken: helle, flache Talböden mit Trockenseen
  h += `<path class="val" filter="url(#soft)" d="${smooth([[330,230],[430,214],[540,240],[600,300],[640,380],[620,450],[540,470],[430,440],[360,400],[320,320],[330,230]])}"/>`;
  h += `<path class="salt" d="${smooth([[336,286],[372,266],[424,262],[466,278],[472,304],[444,320],[396,324],[352,314],[334,300],[336,286]])}"/>`;
  h += `<path class="val" filter="url(#soft)" d="${smooth([[20,440],[110,420],[230,440],[270,520],[250,580],[140,610],[30,600],[10,520],[20,440]])}"/>`;
  h += `<path class="salt" d="${smooth([[70,520],[120,506],[170,520],[176,548],[130,566],[84,560],[66,540],[70,520]])}"/>`;
  h += `<rect width="${W}" height="${H}" fill="url(#g20)" pointer-events="none"/><rect width="${W}" height="${H}" fill="url(#g100)" pointer-events="none"/>`;
  const river = [[742,140],[722,230],[744,322],[720,420],[748,516],[734,620]];
  h += `<path d="${smooth(river)}" class="rvval"/>`;
  // Fluss
  h += `<path d="M690 0 C 700 60 720 110 742 140 C 790 120 830 110 860 120 V0Z" class="lake"/>`;
  h += `<path d="${smooth(river)}" class="riv0"/><path d="${smooth(river)}" class="riv"/>`;
  // Pisten (gestrichelt) und Straßen (hell, mit dunkler Kante)
  [[[262,430],[200,360],[130,320],[46,236]], [[560,414],[640,470],[680,560]], [[126,552],[60,600]]].forEach(t => h += `<path d="${smooth(t)}" class="trk"/>`);
  [[[626,0],[620,120],[626,252],[600,340],[560,414],[430,420],[262,430],[180,500],[126,552],[70,620]], [[626,252],[690,200],[742,146]], [[404,296],[300,262],[180,250],[46,236],[0,232]]]
    .forEach(r => { const d = smooth(r); h += `<path d="${d}" class="rd0"/><path d="${d}" class="rd"/>`; });
  // Hoover-Leitung
  h += `<path class="pwr0" d="${smooth([xy('damm'), xy('hemlock'), [590,340], xy('fort'), [480,350], xy('eldorado'), [330,370], xy('mast247'), [150,330], xy('west'), [0,226]])}"/>`;
  h += `<path class="pwr" id="pwr" d="${smooth([xy('damm'), xy('hemlock'), [590,340], xy('fort'), [480,350], xy('eldorado'), [330,370], xy('mast247'), [150,330], xy('west'), [0,226]])}"/>`;
  h += `<rect width="${W}" height="${H}" fill="url(#mv)" pointer-events="none"/>`;
  // Orte: Symbol, Name auf einer Plakette, große Klickfläche
  for (const [k, p] of Object.entries(P)) {
    h += `<g class="pl" data-k="${k}" tabindex="0" role="button" aria-pressed="false" aria-label="${esc(p.name)}: Infos anzeigen"><rect class="hit" x="${p.x - 26}" y="${p.y - 26}" width="52" height="52"/>`;
    h += `<g transform="translate(${p.x} ${p.y})" class="ico"><rect class="bdg" x="-15" y="-15" width="30" height="30" rx="1.5"/><g transform="scale(.92)">${ICON[p.ic]}</g></g>`;
    h += `<rect class="plate" x="0" y="0" width="0" height="0"/><text class="nm" x="${p.lx}" y="${p.ly}" text-anchor="${p.a}">${esc(p.name)}</text></g>`;
  }
  // Tess: eine klare Markierung mit einem ruhigen Puls
  h += `<path class="trail fade" id="trail" d="M0 0"/>`;
  h += `<g class="tess" id="tess" transform="translate(${P.mast247.x} ${P.mast247.y})" pointer-events="none"><rect class="ring" x="-21" y="-21" width="42" height="42" rx="1.5"/><rect class="halo" x="-21" y="-21" width="42" height="42" rx="1.5"/></g>`;
  h += `<g transform="translate(36 588)" class="nord"><path d="M0 -18 L7 6 L0 1 L-7 6 Z"/><text x="13" y="5">N</text></g>`;
  h += frame();
  return h + `</svg>`;
}
// Namensplaketten an die tatsächliche Textgröße anpassen (Schriftgröße hängt von der Bildschirmbreite ab)
function plates() { document.querySelectorAll('#map .pl').forEach(g => { const t = g.querySelector('.nm'), r = g.querySelector('.plate'); if (!t || !r) return;
  const b = t.getBBox(); const px = 5, py = 2; r.setAttribute('x', b.x - px); r.setAttribute('y', b.y - py); r.setAttribute('width', b.width + 2 * px); r.setAttribute('height', b.height + 2 * py); }); }
function placeInfo(k) {
  const p = P[k], I = INFO[k], here = k === mapState.at;
  return `<div class="pi-h"><b>${esc(p.name)}</b><span>${esc(p.sub)}</span></div>${here ? '<p class="pi-here">● Tess ist gerade hier.</p>' : ''}<p>${esc(I.t)}</p>
  <div class="pi-f">${I.f.map(f => { const n = st.trust[f]; return `<div class="pi-r"><span>${I.f.length > 1 ? 'Mit dabei' : 'Hier hat das Sagen'}: <b style="color:${FC[f]}">${esc(V.trust[f].label)}</b> · ${esc(level(n))}, ${n}/10</span>${track(n, FC[f])}</div>`; }).join('')}</div>`;
}
const mapState = {at: null, sel: null, anim: 0};
function buildMap() {
  $('mapbox').innerHTML = `<div class="maphead"><div class="where">Karte der Drahtlande</div><div class="here" id="maphere"></div><button type="button" class="mapzoom" id="mapzoom" aria-expanded="false">Vergrößern</button></div>
    <div class="mapwrap">${mapSVG()}</div>
    <details class="maplegend"><summary>Legende</summary><div><span class="k7"></span>Tess (du) <span class="k2"></span>Ort, anklickbar <span class="k8"></span>Berge <span class="k9"></span>Tal, Ebene <span class="k4"></span>Straße <span class="k5"></span>Piste <span class="k1"><svg viewBox="0 0 24 14" width="24" height="14" aria-hidden="true"><path d="M0 7.5H24" stroke="#dcbb7c" stroke-width="1.4"/><path d="M8.4 13 L12 1 L15.6 13 M5.5 4.4 H18.5 M9.8 8.6 H14.2" fill="none" stroke="#dcbb7c" stroke-width="1.4" stroke-linejoin="round"/></svg></span>Hoover-Leitung <span class="k3"></span>Fluss</div></details>`;
  requestAnimationFrame(plates); pylons();
}
// Masten entlang der Hoover-Leitung: kleine Gittermast-Symbole in gleichem Abstand, nicht unter den Ortssymbolen
function pylons() {
  const path = $('pwr'), len = path.getTotalLength(), pts = Object.values(P); let g = '';
  for (let d = 14; d < len - 6; d += 34) { const q = path.getPointAtLength(d);
    if (pts.some(p => Math.hypot(p.x - q.x, p.y - q.y) < 26)) continue;
    const m = `M${(q.x - 3.6).toFixed(1)} ${(q.y + 6).toFixed(1)}l3.6 -12l3.6 12M${(q.x - 6.5).toFixed(1)} ${(q.y - 2.6).toFixed(1)}h13M${(q.x - 2.2).toFixed(1)} ${(q.y + 1.6).toFixed(1)}h4.4`;
    g += `<path class="py0" d="${m}"/><path class="py" d="${m}"/>`; }
  path.insertAdjacentHTML('afterend', `<g class="pyls">${g}</g>`);
}
addEventListener('resize', () => requestAnimationFrame(plates));
if (document.fonts) document.fonts.ready.then(() => requestAnimationFrame(plates));
function selectPlace(k) { mapState.sel = k; markSel(k); }
function setTess(x, y) { $('tess').setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)})`); }
function moveTess(to) {
  const from = mapState.at; mapState.at = to;
  document.querySelectorAll('#map .pl').forEach(g => g.classList.toggle('here', g.dataset.k === to));
  $('maphere').innerHTML = `Tess ist hier: <b>${esc(P[to].name)}</b>`;
  $('map').setAttribute('aria-label', `Karte der Drahtlande. Tess ist bei ${P[to].name}.`);
  hidePop(); selectPlace(to);
  cancelAnimationFrame(mapState.anim);
  const trail = $('trail');
  if (!from || from === to || reduced.matches) { setTess(...xy(to)); trail.classList.add('fade'); return; }
  // Reise: geschwungene Linie zeichnet sich, die Markierung folgt ihr
  const [x0, y0] = xy(from), [x1, y1] = xy(to), mx = (x0 + x1) / 2, my = (y0 + y1) / 2, dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy);
  const cx = mx - dy / L * L * .22, cy = my + dx / L * L * .22;
  trail.setAttribute('d', `M${x0} ${y0} Q${cx.toFixed(1)} ${cy.toFixed(1)} ${x1} ${y1}`);
  trail.classList.remove('fade'); const len = trail.getTotalLength();
  trail.style.strokeDasharray = `${len}`; trail.style.strokeDashoffset = `${len}`;
  const dur = Math.min(2200, 900 + len * 2.2), t0 = performance.now();
  const step = now => { const u = Math.min(1, (now - t0) / dur), e = u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
    const pt = trail.getPointAtLength(len * e); setTess(pt.x, pt.y); trail.style.strokeDashoffset = `${len * (1 - e)}`;
    if (u < 1) mapState.anim = requestAnimationFrame(step);
    else { trail.style.strokeDasharray = '8 6'; trail.style.strokeDashoffset = '0'; setTimeout(() => trail.classList.add('fade'), 1400); } };
  setTess(x0, y0); mapState.anim = requestAnimationFrame(step);
}
function markGoals(list) { document.querySelectorAll('#map .pl').forEach(g => g.classList.toggle('goal', list.includes(g.dataset.k))); }
// Info-Fenster direkt an der Klickstelle
function markSel(k) { document.querySelectorAll('#map .pl').forEach(g => { const on = g.dataset.k === k; g.classList.toggle('sel', on); g.setAttribute('aria-pressed', on); }); }
document.body.insertAdjacentHTML('beforeend', '<div class="mappop" id="mappop" role="dialog" aria-label="Ortsinfo" hidden><button type="button" class="popx" id="popx" aria-label="Info schließen">✕</button><div id="mappopc"></div></div>');
function showPop(k, cx, cy) {
  const pop = $('mappop'), VW = innerWidth, VH = innerHeight, gap = 16, m = 8;
  $('mappopc').innerHTML = placeInfo(k); markSel(k);
  document.querySelectorAll('#map .pl').forEach(g => g.classList.toggle('open', g.dataset.k === k));
  pop.hidden = false; pop.style.maxHeight = (VH - 2 * m) + 'px';
  const pw = pop.offsetWidth, ph = pop.offsetHeight;
  // rechts unten vom Mauszeiger, sonst links bzw. oben, immer ganz im Fenster
  let x = cx + gap; if (x + pw > VW - m) x = cx - gap - pw;
  let y = cy + gap; if (y + ph > VH - m) y = cy - gap - ph;
  x = Math.max(m, Math.min(x, VW - pw - m)); y = Math.max(m, Math.min(y, VH - ph - m));
  pop.style.left = x + 'px'; pop.style.top = y + 'px';
}
addEventListener('scroll', () => hidePop(), {passive: true});
document.addEventListener('scroll', e => { if (e.target.classList && e.target.classList.contains('mapwrap')) hidePop(); }, {capture: true, passive: true});
addEventListener('resize', () => hidePop());
function hidePop() { const pop = $('mappop'); if (!pop || pop.hidden) return false; pop.hidden = true; document.querySelectorAll('#map .pl.open').forEach(g => g.classList.remove('open')); markSel(mapState.at); return true; }
document.addEventListener('click', e => { if (!e.target.closest) return;
  if (e.target.closest('#popx')) { e.stopPropagation(); hidePop(); return; }
  if (e.target.closest('#mappop')) return;
  const g = e.target.closest('#map .pl'); if (g) { showPop(g.dataset.k, e.clientX, e.clientY); return; }
  if (!$('mappop').hidden) { hidePop(); if (e.target.closest('#map')) e.stopImmediatePropagation(); } }, true);
// Großansicht: Klick auf die Karte (außerhalb der Orte) oder auf „Vergrößern“ öffnet sie, Esc oder „Schließen“ schließt sie
let lastFocus = null;
function bigMap(open) {
  const box = $('mapbox'); if (box.classList.contains('big') === open) return;
  if (open) lastFocus = document.activeElement;
  box.classList.toggle('big', open); document.body.classList.toggle('mapbig', open); requestAnimationFrame(plates);
  box.setAttribute('role', open ? 'dialog' : 'region'); box.setAttribute('aria-modal', open ? 'true' : 'false');
  $('mapzoom').textContent = open ? 'Schließen' : 'Vergrößern'; $('mapzoom').setAttribute('aria-expanded', open);
  if (open) { const w = box.querySelector('.mapwrap'), m = $('map'), [x, y] = xy(mapState.at || 'hemlock');
    w.scrollLeft = x / W * m.clientWidth - w.clientWidth / 2; w.scrollTop = y / H * m.clientHeight - w.clientHeight / 2; }
  if (open) $('mapzoom').focus({preventScroll: true}); else if (lastFocus && lastFocus.focus) lastFocus.focus({preventScroll: true});
}
document.addEventListener('click', e => {
  if (!e.target.closest) return;
  if (e.target.closest('#mapzoom')) return bigMap(!$('mapbox').classList.contains('big'));
  if (e.target.closest('#map') && !e.target.closest('#map .pl') && !$('mapbox').classList.contains('big')) bigMap(true);
});
document.addEventListener('keydown', e => { if (e.key !== 'Escape') return; if (hidePop()) return; if ($('mapbox').classList.contains('big')) bigMap(false); });
document.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('#map .pl')) { e.preventDefault(); const b = e.target.querySelector('.ico').getBoundingClientRect(); showPop(e.target.dataset.k, b.left + b.width / 2, b.top + b.height / 2); } });
// Bei den Reisezielen auf der Karte zeigt ein Hover über der Antwort das Ziel
document.addEventListener('pointerover', e => { const c = e.target.closest && e.target.closest('.choice[data-goal]'); if (c) markGoals([c.dataset.goal]); });
document.addEventListener('pointerout', e => { const c = e.target.closest && e.target.closest('.choice[data-goal]'); if (c && !(e.relatedTarget && c.contains(e.relatedTarget))) markGoals(openGoals()); });
const openGoals = () => !st.intro && st.scene === 'a2_karte' ? SC.a2_karte.choices.filter(c => GOAL[c.next] && test(c.if)).map(c => GOAL[c.next]) : [];

// ---------- Einführung ----------
const FACTIONS = [
  ['ncr', 'Die Republik aus dem Westen. Sie verwaltet die Leitung und schickt den Strom nach Kalifornien. Im Hof von Hemlock führt Captain Elias Venn das Kommando, Tess’ alter Leutnant vom Damm.'],
  ['gen', 'Die Leute aus dem Schatten von Hemlock. Sie zapfen die Leitung heimlich an, damit die halbe Stadt nicht im Dunkeln verdurstet. Ihr Treffpunkt ist die Bar „Die Spule“.'],
  ['asche', 'Die Leute vom Ostufer jenseits des Colorado, Erben einer besiegten Armee. Sie leben auf der Schlackenhalde, ohne Strom aus der Leitung. Manche wollen verhandeln. Manche wollen brennen.']];
function intro() {
  document.body.dataset.place = 'karte'; sky(false); meters(); clock(); syncSound();
  $('scene').innerHTML = `<div class="intro"><div class="where">Einführung · Bevor es beginnt</div><h2>Die Drahtlande</h2>
  <p class="canon"><b>Anmerkung:</b> Diese Geschichte setzt nach dem NCR-Ende von Fallout: New Vegas ein. Die Republik hat die Schlacht um den Hoover-Damm gewonnen und verwaltet seither die Mojave und den Strom des Damms.</p>
  <div class="txt">
  <p>Die Mojave, Jahrzehnte nach dem großen Krieg. Vom Damm am Colorado läuft eine einzige Hochspannungsleitung nach Westen, Mast für Mast durch die Wüste, bis hinüber nach Kalifornien. Wer an dieser Leitung sitzt, hat Licht, Wasser und Macht. Wer nicht, hat Lampenöl und Geduld.</p>
  <p>Hemlock ist die Stadt am alten Umspannwerk, kurz hinter dem Damm. Im Hellen Viertel brennt Strom aus der Leitung, im Schatten nur Feuer in Tonnen. Jenseits des Flusses liegt die Schlackenhalde, und niemand im Westen spricht gern darüber, wer dort lebt.</p>
  <p>Du begleitest <b>Tess Calder</b>, genannt Funke. Sie ist Leitungsläuferin im Dienst der NCR, klettert auf die Masten und hält die Leitung am Leben. Vor drei Jahren hat sie in einem Schacht unter dem Damm einen Hebel umgelegt, weil man es ihr befahl. Seitdem schläft sie nur bei Licht. In fünf Tagen ist Wahl, und Gouverneur Pryce kommt nach Hemlock.</p>
  </div>
  <div class="cards">${FACTIONS.map(([k, t]) => `<div class="card" style="--c:${FC[k]}"><b>${esc(V.trust[k].label)}</b>${esc(t)}</div>`).join('')}</div>
  <div class="fb" style="margin-top:22px"><small>So funktioniert es</small>Lies die Szene und triff eine Wahl. Jede Entscheidung verändert, wie sehr dir die drei Seiten vertrauen (die Balken bei der Karte). Manche Wege öffnen sich erst später. Die Karte zeigt dir jederzeit, wo Tess gerade ist, und oben läuft die Zeit bis zur Wahl.</div>
  <p>Es beginnt in der Nacht, bei Mast 247, dreißig Meter über der Wüste.</p>
  <div class="choices"><button class="choice" type="button" data-begin><span>Die Geschichte beginnen</span></button></div></div>`;
  moveTess('mast247'); markGoals([]);
  save();
}

// ---------- Szenen ----------
function render(delta, travel = true) {
  if (st.intro) return intro();
  const s = SC[st.scene];
  (s.on_enter || []).forEach(e => apply(e));
  document.body.dataset.place = s.theme; sky(dark()); syncSound();
  $('map').classList.toggle('dark', dark());
  meters(delta); clock();
  const paras = s.text.filter(b => typeof b === 'string' || test(b.if)).map(b => `<p>${esc(typeof b === 'string' ? b : b.text)}</p>`).join('');
  const fb = st.fb ? `<div class="fb">${esc(st.fb)}</div>` : '';
  const where = `${s.act === 'ende' ? 'Epilog' : 'Akt ' + s.act} · ${esc(s.location)}`;
  let tail = '';
  if (s.ending) {
    tail = `<div class="cards">` + S.epilogue_cards.filter(k => test(k.if)).map(k => `<div class="card">${k.figure ? `<b>${esc(k.figure)}</b>` : ''}${esc(k.text)}</div>`).join('') + `</div><div class="choices"><button class="choice" type="button" data-restart><span>Noch einmal von vorn</span></button></div>`;
  } else {
    tail = `<div class="choices">` + s.choices.map((c, i) => { const ok = test(c.if); if (!ok && !c.locked_hint) return '';
      const h = c.haltung ? V.haltung[c.haltung].label : '', goal = s.id === 'a2_karte' && GOAL[c.next] ? ` data-goal="${GOAL[c.next]}"` : '';
      return `<button class="choice" type="button" data-i="${i}"${goal} ${ok ? '' : 'disabled'}>${h ? `<span class="h">[${esc(h)}]</span>` : ''}<span>${esc(c.text)}</span>${ok ? '' : `<span class="h">[${esc(c.locked_hint)}]</span>`}</button>`; }).join('') + `</div>`;
  }
  $('scene').innerHTML = `<div class="where">${where}</div><h2>${esc(s.title)}</h2>${fb}<div class="txt">${paras}</div>${tail}`;
  const to = placeOf(s.id); if (travel) moveTess(to); else { mapState.at = null; moveTess(to); }
  markGoals(openGoals());
  const fl = Object.entries(st.flags).map(([k, v]) => `<code>${esc(k)}=${esc(v)}</code>`).join(' · ') || 'noch keine';
  $('debug').innerHTML = `<p>Szene <code>${esc(s.id)}</code> · Beweis ${st.counters.beweis} · Spuren ${st.counters.spuren} · Haltung: ${Object.entries(st.haltung).map(([k, v]) => esc(V.haltung[k].label) + ' ' + v).join(', ')}</p><p>${fl}</p>`;
  save();
}
// Nach jedem Klick sofort ganz nach oben, ohne weiches Scrollen (das springt, während sich die Höhe ändert)
const toTop = () => { const side = document.querySelector('.side'); if (side) side.scrollTop = 0;
  window.scrollTo({top: 0, left: 0, behavior: 'instant'}); };
function choose(i) {
  const c = SC[st.scene].choices[i]; if (!c || !test(c.if)) return;
  hist.push(JSON.stringify(st)); const d = {};
  c.effects.forEach(e => apply(e, d)); if (c.haltung) st.haltung[c.haltung]++;
  st.fb = c.feedback || null; st.scene = c.next; render(d); toTop();
}
const renderNoEnter = () => { const sc = SC[st.scene]; const enter = sc.on_enter; sc.on_enter = []; render(undefined, false); sc.on_enter = enter; };
function restart() { st = fresh(); hist = []; mapState.at = null; render(); toTop(); }
$('scene').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || b.disabled) return;
  if (b.dataset.begin !== undefined) { st.intro = false; render(); toTop(); } else if (b.dataset.restart !== undefined) restart(); else choose(+b.dataset.i); });
$('restart').addEventListener('click', restart);
$('back').addEventListener('click', () => { if (!hist.length) return; st = JSON.parse(hist.pop()); renderNoEnter(); toTop(); });
const setBarH = () => document.documentElement.style.setProperty('--barh', document.querySelector('.bar').offsetHeight + 'px');
addEventListener('resize', setBarH); setBarH();

if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
buildMap();
document.addEventListener('pointerdown', () => { ac(); syncSound(); }, {once: true});
try { const saved = JSON.parse(localStorage.getItem('drahtlande')); if (saved && saved.st && (saved.st.intro || SC[saved.st.scene])) { st = saved.st; hist = saved.hist || []; if (st.intro) render(); else renderNoEnter(); } else restart(); } catch (e) { st = fresh(); render(); }
syncSound();
}
start();
