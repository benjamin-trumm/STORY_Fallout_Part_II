// Die Drahtlande: Engine. Die Geschichte steht komplett in data/drahtlande_story.json.
async function start() {
let S;
try { S = await (await fetch('data/drahtlande_story.json')).json(); }
catch (e) { document.getElementById('scene').innerHTML = '<h2>Story konnte nicht geladen werden</h2><p>Die Seite muss über einen Webserver laufen (z. B. VS Code „Live Server“), nicht per Doppelklick als Datei. Siehe README.md.</p>'; return; }
const V = S.variables, SC = S.scenes;
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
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

function sky(off) {
  const s = document.getElementById('sky');
  let h = `<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--sky1)"/><stop offset="1" style="stop-color:var(--sky2)"/></linearGradient>
  <radialGradient id="glow"><stop offset="0" style="stop-color:var(--neon);stop-opacity:.55"/><stop offset="1" style="stop-color:var(--neon);stop-opacity:0"/></radialGradient></defs>
  <rect width="860" height="220" fill="url(#g)"/>`;
  // Leuchtturm in der Ferne: eigene Form, Mast mit Scheibe und Sternexplosion
  const bx = 700, by = 96;
  let star = ''; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, r = i % 2 ? 9 : 17; star += `M${bx} ${by} L${(bx + Math.cos(a) * r).toFixed(1)} ${(by + Math.sin(a) * r).toFixed(1)} `; }
  h += `<g class="beacon"><circle cx="${bx}" cy="${by}" r="46" fill="url(#glow)"/><path d="${star}" stroke="var(--neon)" stroke-width="1.6"/><circle cx="${bx}" cy="${by}" r="3" fill="var(--neon)"/>
    <path d="M${bx - 16} ${by + 34} h32 M${bx - 10} ${by + 44} h20" stroke="var(--neon)" stroke-width="2" opacity=".8"/></g>
    <path d="M${bx - 3} ${by + 22} L${bx - 7} 200 H${bx + 7} L${bx + 3} ${by + 22} Z" fill="var(--mesa)"/><ellipse cx="${bx}" cy="${by + 34}" rx="20" ry="4" fill="var(--mesa)"/>`;
  // Tafelberge
  h += `<path d="M0 170 L40 150 H120 L140 138 H210 L232 160 L300 166 L360 146 H430 L450 162 L540 168 L600 150 H650 L672 170 L760 160 L800 140 H860 V220 H0 Z" fill="var(--mesa)" opacity=".85"/>
    <path d="M0 200 Q 200 186 430 196 T 860 192 V220 H0 Z" fill="var(--bg)"/>`;
  // Strommasten und Leitung
  for (let i = 0; i < 6; i++) { const x = 30 + i * 112, y = 92 + (i % 2) * 6;
    h += `<path d="M${x} 214 L${x + 14} ${y} L${x + 28} 214 M${x + 4} ${y + 44} H${x + 24} M${x - 6} ${y + 12} H${x + 34}" stroke="#0a0805" stroke-width="3" fill="none"/>`;
    h += `<circle class="lamp" cx="${x + 14}" cy="${y - 6}" r="3.5"/>`; }
  h += `<path d="M0 106` + Array.from({length: 6}, (_, i) => ` Q ${-12 + i * 112} ${118 + (i % 2) * 6} ${30 + i * 112 - 6} ${104 + (i % 2) * 6}`).join('') + ` Q 650 122 700 ${by + 34}" stroke="var(--acc)" stroke-opacity=".45" fill="none"/>`;
  s.innerHTML = h; s.classList.toggle('off', off);
}

let ctx, osc, gain;
function hum(on) { try { if (on) { ctx = ctx || new AudioContext(); osc = ctx.createOscillator(); gain = ctx.createGain(); osc.type = 'sawtooth'; osc.frequency.value = 60; gain.gain.value = .015; osc.connect(gain).connect(ctx.destination); osc.start(); } else if (osc) { osc.stop(); osc = null; } } catch (e) { } }
let humOn = false;
document.getElementById('hum').addEventListener('click', e => { humOn = !humOn; hum(humOn && !dark()); e.target.textContent = humOn ? 'Summen aus' : 'Summen an'; });
const dark = () => ['a1_prolog', 'h_dunkelheit', 's_schacht', 's_hebel'].includes(st.scene);

const FC = {ncr: '#C8B07A', gen: '#FFB642', asche: '#C2452D'};
function meters(delta) {
  document.getElementById('trust').innerHTML = Object.entries(V.trust).map(([k, t]) => { const n = st.trust[k], d = delta && delta[k];
    return `<div class="meter"><b>${esc(t.short)}${d ? `<span class="delta ${d > 0 ? 'up' : 'down'}">${d > 0 ? '+' : '−'}${Math.abs(d)}</span>` : ''}</b><span>${esc(level(n))} · ${n} von 10</span><div class="track" style="--c:${FC[k] || t.color}">${Array.from({length: 10}, (_, j) => `<i class="${j < n ? 'on' : ''}"></i>`).join('')}</div></div>`; }).join('');
}


// Karte der Drahtlande: eigene Zeichnung im Stil einer Feldkarte (Relief, Raster, Straßen, Ortssymbole)
const PLACES = {
  damm: {x: 706, y: 206, ic: 'damm', name: 'Damm', sub: 'Hauptschalter', lx: 718, ly: 236, a: 'start'},
  hemlock: {x: 604, y: 232, ic: 'stadt', name: 'Hemlock', sub: 'Umspannwerk · Hof · Spule', lx: 604, ly: 178, a: 'middle'},
  fort: {x: 506, y: 330, ic: 'fort', name: 'Fort Ostrander', sub: 'NCR · Mast 12', lx: 492, ly: 324, a: 'end'},
  eldorado: {x: 396, y: 372, ic: 'salz', name: 'Eldorado-Senke', sub: 'Salzsee · Mast 60–180', lx: 396, ly: 422, a: 'middle'},
  mast247: {x: 246, y: 424, ic: 'mast', name: 'Mast 247', sub: 'Abschnitt 7', lx: 246, ly: 398, a: 'middle'},
  ivanpah: {x: 158, y: 520, ic: 'siedlung', name: 'Ivanpah-Ebene', sub: 'Grenzsiedlungen', lx: 158, ly: 548, a: 'middle'},
  schlacke: {x: 790, y: 330, ic: 'schlacke', name: 'Schlackenhalde', sub: 'Ostufer', lx: 836, ly: 358, a: 'end'},
  west: {x: 40, y: 470, ic: 'west', name: 'nach Kalifornien', sub: 'Sacramento', lx: 40, ly: 444, a: 'start'}
};
const INFO = {
  damm: {f: ['ncr'], t: 'Die alte Staumauer am Colorado. Darunter liegt der Hauptschalter, an dem sich entscheidet, wohin der Strom fließt.'},
  hemlock: {f: ['ncr', 'gen'], t: 'Die Stadt am Umspannwerk. Im Hellen Viertel und im Hof hat die NCR das Sagen, im Schatten die Lichtgenossenschaft. Hier wohnt Tess.'},
  fort: {f: ['ncr'], t: 'Stützpunkt der NCR bei Mast 12. Depot, Funkraum und Kantine der Leitungssicherung, alles hinter doppeltem Stacheldraht.'},
  eldorado: {f: ['ncr'], t: 'Ein ausgetrockneter Salzsee. Zwischen Mast 60 und 180 stehen die Masten wie Skelette im weißen Staub.'},
  mast247: {f: ['ncr'], t: 'Tess’ Abschnitt, dreißig Meter über der Wüste. Hier ist die Leitung durchtrennt worden.'},
  ivanpah: {f: ['ncr', 'asche'], t: 'Grenzsiedlungen zwischen Josuabäumen. Umstritten: Die NCR will sie schützen, Trupps der Asche kommen über die Ebene.'},
  schlacke: {f: ['asche'], t: 'Schwarze Schlackenberge am Ostufer, jenseits des Colorado. Heimat der Asche, ohne Strom aus der Leitung.'},
  west: {f: ['ncr'], t: 'Hier verlässt die Leitung die Mojave. Der Strom geht nach Kalifornien, bis nach Sacramento.'}
};
function placeInfo(k) {
  const p = PLACES[k], I = INFO[k], here = !st.intro && placeOf(st.scene) === k || st.intro && k === 'mast247';
  return `<div class="pi-h"><b>${esc(p.name)}</b><span>${esc(p.sub)}</span></div>${here ? '<p class="pi-here">Tess ist gerade hier.</p>' : ''}<p>${esc(I.t)}</p>
  <div class="pi-f">${I.f.map(f => { const n = st.trust[f]; return `<div class="pi-r"><span>${I.f.length > 1 ? 'Mit dabei' : 'Hier hat das Sagen'}: <b style="color:${FC[f]}">${esc(V.trust[f].label)}</b></span><span>Beziehung: ${esc(level(n))} · ${n} von 10</span><div class="track" style="--c:${FC[f]}">${Array.from({length: 10}, (_, i) => `<i class="${i < n ? 'on' : ''}"></i>`).join('')}</div></div>`; }).join('')}</div>`;
}
function pickPlace(g) {
  const blk = g.closest('.mapblock'); if (!blk) return;
  blk.querySelectorAll('.pl.sel').forEach(x => { x.classList.remove('sel'); x.setAttribute('aria-pressed', 'false'); });
  g.classList.add('sel'); g.setAttribute('aria-pressed', 'true');
  blk.querySelector('.mapinfo').innerHTML = placeInfo(g.dataset.k);
}
document.addEventListener('click', e => { const g = e.target.closest && e.target.closest('.map .pl'); if (g) pickPlace(g); });
document.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('.map .pl')) { e.preventDefault(); pickPlace(e.target); } });
const placeOf = id => {
  if (!id || id === 'a1_prolog') return 'mast247';
  if (id === 'ncr_1') return 'eldorado';
  if (id.startsWith('ncr_')) return 'fort';
  if (id.startsWith('asche_') || id === 'e_ost') return 'schlacke';
  if (id === 'h_mordax') return 'ivanpah';
  if (id === 'e_west') return 'west';
  if (id === 's_hebel') return 'damm';
  if (id === 'a2_karte') return null;
  return 'hemlock';
};
const ICON = {
  stadt: '<path d="M-3.5-3.5h2.5v2.5h-2.5zM1-3.5h2.5v2.5H1zM-3.5 1h2.5v2.5h-2.5zM1 1h2.5v2.5H1z"/>',
  damm: '<path d="M-4-3h8v2h-8zM-3 0h6v4h-6z"/>',
  fort: '<path d="M-3-4v8M-3-4h6l-2 2 2 2h-6" fill="none" stroke-width="1.6"/>',
  salz: '<ellipse rx="4" ry="2.2"/>',
  mast: '<path d="M-3.5 4L0-4 3.5 4M-4-1.5h8" fill="none" stroke-width="1.5"/>',
  siedlung: '<path d="M-4 0L0-4 4 0v4h-8z"/>',
  schlacke: '<path d="M-4.5 4L-1-3 1 0l1.5-2L4.5 4z"/>',
  west: '<path d="M3-4L-2 0 3 4" fill="none" stroke-width="2"/>',
  fremd: '<circle r="1.6"/>'
};
function mapSVG(here) {
  const W = 860, H = 620, P = PLACES;
  let seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const uid = 'm' + Math.floor(Math.random() * 1e6);
  let h = `<svg class="map" data-x="${here ? P[here].x : 430}" viewBox="0 0 ${W} ${H}" role="img" aria-label="Karte der Drahtlande${here ? ', Tess ist bei ' + P[here].name : ''}">
  <defs>
    <filter id="${uid}r" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".0085" numOctaves="6" seed="11" result="n"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.4 0 0 0 -.35" result="hgt"/>
      <feDiffuseLighting in="hgt" surfaceScale="14" diffuseConstant="1.05" lighting-color="#FFB642" result="lit"><feDistantLight azimuth="225" elevation="38"/></feDiffuseLighting>
      <feColorMatrix in="lit" type="matrix" values=".34 0 0 0 0  0 .23 0 0 0  0 0 .11 0 0  0 0 0 0 1"/>
    </filter>
    <pattern id="${uid}g" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#FFB642" stroke-opacity=".07"/></pattern>
    <pattern id="${uid}G" width="100" height="100" patternUnits="userSpaceOnUse"><path d="M100 0H0V100" fill="none" stroke="#FFB642" stroke-opacity=".14"/></pattern>
    <radialGradient id="${uid}v"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>
  </defs>
  <rect width="${W}" height="${H}" fill="#120d07"/>
  <rect width="${W}" height="${H}" filter="url(#${uid}r)"/>`;
  // Salzsee und Senken: helle, flache Flächen
  h += `<path d="M306 366 L322 350 L350 344 L372 336 L404 340 L432 334 L462 344 L486 358 L480 378 L452 392 L420 398 L388 394 L356 400 L326 392 L310 380Z" fill="#C9A66B" fill-opacity=".22"/>`;
  
  // Krater (alter Einschlag) im Süden
  
  // Stausee und Colorado
  h += `<path d="M690 0 C 740 30 820 20 860 50 V 150 C 820 170 770 150 740 180 C 722 196 712 200 708 206 C 700 180 676 120 690 0Z" fill="#05070a" fill-opacity=".72" stroke="#9FB7C4" stroke-opacity=".35"/>`;
  h += `<path d="M708 206 C 716 250 690 300 712 360 S 750 470 730 540 S 744 600 750 620" fill="none" stroke="#05070a" stroke-opacity=".8" stroke-width="10"/><path d="M708 206 C 716 250 690 300 712 360 S 750 470 730 540 S 744 600 750 620" fill="none" stroke="#9FB7C4" stroke-opacity=".35" stroke-width="1.2"/>`;
  h += `<text class="mt riv" x="782" y="100">Stausee</text><text class="mt riv" x="756" y="500" transform="rotate(75 756 500)">Colorado</text>`;
  // Raster
  h += `<rect width="${W}" height="${H}" fill="url(#${uid}g)"/><rect width="${W}" height="${H}" fill="url(#${uid}G)"/>`;
  // Schotterpisten: dünne, verzweigte Wege
  const track = (pts) => `<path d="M${pts.map(p => p.join(' ')).join(' L')}" class="trk"/>`;
  [[[506,330],[470,300],[430,250],[380,200],[300,170]], [[396,372],[360,330],[300,320],[240,290],[160,260],[120,200]], [[246,424],[210,380],[150,360],[80,330]],
   [[158,520],[200,580],[260,620]], [[470,520],[520,470],[560,400],[580,330]], [[604,232],[560,160],[520,90],[470,40]], [[300,170],[260,90],[230,0]],
   [[158,520],[110,560],[60,600]], [[580,330],[640,380],[660,460],[630,560]], [[396,372],[420,440],[470,520]]].forEach(t => h += track(t));
  // Fernstraßen: hell, breiter
  const road = 'M 604 0 C 600 80 610 150 604 232 C 596 280 560 300 506 330 C 470 350 430 365 396 372 C 340 384 290 410 246 424 C 200 440 120 460 0 474';
  h += `<path d="${road}" class="rd0"/><path d="${road}" class="rd"/>`;
  h += `<path d="M604 232 C 640 226 680 214 706 206" class="rd0"/><path d="M604 232 C 640 226 680 214 706 206" class="rd"/>`;
  h += `<path d="M396 372 C 330 430 220 470 158 520 C 120 550 80 580 40 620" class="rd0"/><path d="M396 372 C 330 430 220 470 158 520 C 120 550 80 580 40 620" class="rd"/>`;
  // Fähre zum Ostufer
  h += `<path d="M716 300 L 776 324" stroke="#EADBC0" stroke-opacity=".6" stroke-dasharray="2 4"/><text class="mt sm" x="730" y="292">Fähre</text>`;
  // Hemlock: dichter Stadtblock
  for (let gx = 0; gx < 9; gx++) for (let gy = 0; gy < 7; gy++) { if (rnd() < .18) continue; const x = 566 + gx * 9 + (gy % 2) * 2, y = 204 + gy * 8;
    h += `<rect x="${x}" y="${y}" width="${6 + (rnd() * 2 | 0)}" height="5" fill="${gx > 5 && gy < 4 ? '#FFB642' : '#C9A66B'}" fill-opacity="${gx > 5 && gy < 4 ? .55 : .3}"/>`; }
  h += `<path d="M562 230 H 650 M 604 200 V 262 M 584 202 L 584 260" stroke="#EADBC0" stroke-opacity=".55" stroke-width="1.2"/>`;
  // Hoover-Leitung: feine Linie mit Masten, eine Spur unter vielen
  const pl = [[706,206],[650,214],[604,226],[540,300],[470,340],[396,362],[320,392],[246,418],[160,440],[70,456],[0,464]];
  h += `<polyline points="${pl.map(p => p.join(',')).join(' ')}" fill="none" stroke="#FFB642" stroke-opacity=".55" stroke-dasharray="1 5" stroke-linecap="round" stroke-width="2"/>`;
  // Unbenannte Orte: kleine, gedimmte Quadrate
  const taken = Object.values(P).map(p => [p.x, p.y]);
  let n = 0; while (n < 34) { const x = 30 + rnd() * 800, y = 30 + rnd() * 560;
    if (x > 690 && x < 740) continue; if (taken.some(([a, b]) => Math.hypot(a - x, b - y) < 70)) continue; taken.push([x, y]); n++;
    h += `<g transform="translate(${x.toFixed(0)} ${y.toFixed(0)})" class="ico dim"><rect x="-5" y="-5" width="10" height="10"/><g>${ICON.fremd}</g></g>`; }
  // Orte aus der Geschichte
  for (const [k, p] of Object.entries(P)) {
    const on = k === here;
    h += `<g class="pl${on ? ' here' : ''}${k === (here || 'hemlock') ? ' sel' : ''}" data-k="${k}" tabindex="0" role="button" aria-pressed="false" aria-label="${esc(p.name)}: Infos anzeigen"><rect class="hit" x="${p.x - 22}" y="${p.y - 22}" width="44" height="44"/>`;
    if (on) h += `<circle class="ping" cx="${p.x}" cy="${p.y}" r="18" fill="none" stroke="#FFB642" stroke-width="1.5"/>`;
    h += `<g transform="translate(${p.x} ${p.y})" class="ico"><rect x="-8" y="-8" width="16" height="16"/><g>${ICON[p.ic]}</g></g>`;
    h += `<text class="mt nm" x="${p.lx}" y="${p.ly}" text-anchor="${p.a}">${esc(p.name)}</text><text class="mt sm" x="${p.lx}" y="${p.ly + 14}" text-anchor="${p.a}">${esc(p.sub)}</text></g>`;
  }
  // Gebietsnamen
  h += `<text class="reg" x="230" y="120">Gebiet der NCR</text><text class="reg" x="830" y="440" text-anchor="end">Ostufer</text><text class="reg" x="260" y="600">Mojave</text>`;
  // Vignette und Rahmen mit Skala, Eckwinkeln und Fadenkreuzen
  
  h += `<rect width="${W}" height="${H}" fill="url(#${uid}v)"/>`;
  let fr = `<rect x="6" y="6" width="${W - 12}" height="${H - 12}" fill="none" stroke="#FFB642" stroke-opacity=".5"/>`;
  for (let x = 20; x < W - 10; x += 10) { const L = x % 100 === 0 ? 9 : 4; fr += `<path d="M${x} 6v${L}M${x} ${H - 6}v-${L}"/>`; }
  for (let y = 20; y < H - 10; y += 10) { const L = y % 100 === 0 ? 9 : 4; fr += `<path d="M6 ${y}h${L}M${W - 6} ${y}h-${L}"/>`; }
  [[6, 6, 1, 1], [W - 6, 6, -1, 1], [6, H - 6, 1, -1], [W - 6, H - 6, -1, -1]].forEach(([x, y, sx, sy]) => fr += `<path d="M${x} ${y + sy * 26}V${y}H${x + sx * 26}" stroke-width="3"/>`);
  [[34, H / 2], [W - 34, H / 2], [W / 2, 30], [W / 2, H - 30]].forEach(([x, y]) => fr += `<circle cx="${x}" cy="${y}" r="9" fill="none"/><path d="M${x - 15} ${y}h30M${x} ${y - 15}v30"/>`);
  h += `<g class="frame">${fr}</g>`;
  h += `<g transform="translate(70 70)" class="frame"><path d="M0 -20 L7 6 L0 1 L-7 6 Z" fill="#FFB642" stroke="none"/><text class="mt nm" x="0" y="22" text-anchor="middle">N</text></g>`;
  h += `</svg>`;
  const legend = here ? `<p class="maphint">Tess ist hier: <b>${esc(P[here].name)}</b>.</p>` : '';
  const first = here || 'hemlock';
  return `<div class="mapblock"><div class="mapwrap">${h}</div>${legend}<div class="mapinfo" aria-live="polite">${placeInfo(first)}</div><p class="maptip">Tipp: Orte auf der Karte anklicken.</p><p class="maplegend"><em>Karte seitlich verschieben</em><span class="k4"></span>Fernstraße <span class="k5"></span>Piste <span class="k1"></span>Hoover-Leitung <span class="k2"></span>Ort der Geschichte <span class="k6"></span>unerforscht <span class="k3"></span>Fluss</p></div>`;
}
function centerMaps() { document.querySelectorAll('.mapwrap').forEach(w => { const svg = w.querySelector('svg'), x = +(svg.dataset.x || 430);
  w.scrollLeft = Math.max(0, x / 860 * svg.clientWidth - w.clientWidth / 2); }); }
let mapOpen = false;
function drawMap() { const box = document.getElementById('mapbox'); box.hidden = !mapOpen; document.getElementById('mapbtn').textContent = mapOpen ? 'Karte zu' : 'Karte';
  if (mapOpen) box.innerHTML = `<div class="where">Karte der Drahtlande</div>${mapSVG(st.intro ? 'mast247' : placeOf(st.scene))}`;
  centerMaps(); }
document.getElementById('mapbtn').addEventListener('click', () => { mapOpen = !mapOpen; drawMap(); if (mapOpen) document.getElementById('mapbox').scrollIntoView({block: 'nearest'}); });

const FACTIONS = [
  ['ncr', 'Die Republik aus dem Westen. Sie verwaltet die Leitung und schickt den Strom nach Kalifornien. Im Hof von Hemlock hat Captain Elias Venn das Kommando.'],
  ['gen', 'Die Leute aus dem Schatten von Hemlock. Sie zapfen die Leitung heimlich an, damit die Hälfte der Stadt nicht im Dunkeln sitzt. Ihr Treffpunkt ist die Bar „Die Spule“.'],
  ['asche', 'Die Leute vom Ostufer jenseits des Colorado. Sie leben auf der Schlackenhalde, ohne Strom aus der Leitung. Manche handeln, manche wollen brennen.']];
function intro() {
  document.body.dataset.place = 'karte'; sky(false); meters();
  document.getElementById('scene').innerHTML = `<div class="where">Einführung · Bevor es losgeht</div><h2>Wo du bist</h2>
  <p class="canon"><b>Anmerkung:</b> Diese Geschichte baut auf dem NCR-Ende von Fallout: New Vegas auf. Die NCR hat die Schlacht um den Hoover-Damm gewonnen und verwaltet seitdem die Mojave und den Strom des Damms.</p>
  <p>Die Mojave, Jahre nach dem großen Krieg. Vom Damm am Colorado läuft eine einzige Hochspannungsleitung nach Westen, Mast für Mast durch die Wüste bis nach Kalifornien. Wer an dieser Leitung sitzt, hat Licht, Wasser und Macht.</p>
  <p>Hemlock ist die Stadt am alten Umspannwerk, kurz hinter dem Damm. Im Hellen Viertel brennt Strom aus der Leitung, im Schatten nur Lampenöl. Am anderen Ufer des Flusses liegt die Schlackenhalde.</p>
  <p>Du spielst <b>Tess Calder</b>, genannt Funke. Sie ist Leitungsläuferin im Dienst der NCR, klettert auf die Masten und hält die Leitung am Leben. In fünf Tagen ist Wahl, und Gouverneur Pryce kommt nach Hemlock.</p>
  ${mapSVG('mast247')}
  <div class="cards">${FACTIONS.map(([k, t]) => `<div class="card" style="--c:${FC[k]}"><b>${esc(V.trust[k].label)}</b>${esc(t)}</div>`).join('')}</div>
  <div class="fb"><small>So funktioniert's</small>Lies die Szene und wähle eine Antwort. Jede Wahl verändert, wie sehr dir die drei Seiten vertrauen (die Balken oben). Manche Antworten öffnen sich erst später. Über „Karte“ siehst du jederzeit, wo Tess gerade ist.</div>
  <p>Es beginnt nachts bei Mast 247, dreißig Meter über der Wüste.</p>
  <div class="choices"><button class="choice" type="button" data-begin><span>Geschichte beginnen</span></button></div>`;
  drawMap();
  try { localStorage.setItem('drahtlande', JSON.stringify({st, hist})); } catch (e) { }
}
function render(delta) {
  if (st.intro) return intro();
  const s = SC[st.scene];
  (s.on_enter || []).forEach(e => apply(e));
  document.body.dataset.place = s.theme; sky(dark()); if (humOn) { hum(false); hum(!dark()); }
  meters(delta);
  const paras = s.text.filter(b => typeof b === 'string' || test(b.if)).map(b => `<p>${esc(typeof b === 'string' ? b : b.text)}</p>`).join('');
  const fb = st.fb ? `<div class="fb">${esc(st.fb)}</div>` : '';
  const where = `${s.act === 'ende' ? 'Epilog' : 'Akt ' + s.act}${s.day ? ' · Tag ' + s.day : (s.id === 'a2_karte' ? '' : '')} · ${esc(s.location)}`;
  let tail = '';
  if (s.ending) {
    tail = `<div class="cards">` + S.epilogue_cards.filter(k => test(k.if)).map(k => `<div class="card">${k.figure ? `<b>${esc(k.figure)}</b>` : ''}${esc(k.text)}</div>`).join('') + `</div><div class="choices"><button class="choice" type="button" data-restart><span>Noch einmal spielen</span></button></div>`;
  } else {
    tail = `<div class="choices">` + s.choices.map((c, i) => { const ok = test(c.if); if (!ok && !c.locked_hint) return '';
      const h = c.haltung ? V.haltung[c.haltung].label : '';
      return `<button class="choice" type="button" data-i="${i}" ${ok ? '' : 'disabled'}>${h ? `<span class="h">[${esc(h)}]</span>` : ''}<span>${esc(c.text)}</span>${ok ? '' : `<span class="h">[${esc(c.locked_hint)}]</span>`}</button>`; }).join('') + `</div>`;
  }
  document.getElementById('scene').innerHTML = `<div class="where">${where}</div><h2>${esc(s.title)}</h2>${fb}${paras}${s.id === 'a2_karte' ? mapSVG(null) : ''}${tail}`;
  drawMap();
  const fl = Object.entries(st.flags).map(([k, v]) => `<code>${esc(k)}=${esc(v)}</code>`).join(' · ') || 'noch keine';
  document.getElementById('debug').innerHTML = `<p>Szene <code>${esc(s.id)}</code> · Beweis ${st.counters.beweis} · Haltung: ${Object.entries(st.haltung).map(([k, v]) => esc(V.haltung[k].label) + ' ' + v).join(', ')}</p><p>${fl}</p>`;
  try { localStorage.setItem('drahtlande', JSON.stringify({st, hist})); } catch (e) { }
}

function choose(i) {
  const c = SC[st.scene].choices[i]; if (!c || !test(c.if)) return;
  hist.push(JSON.stringify(st)); const d = {};
  c.effects.forEach(e => apply(e, d)); if (c.haltung) st.haltung[c.haltung]++;
  st.fb = c.feedback || null; st.scene = c.next; render(d);
  document.getElementById('scene').scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start'});
}
function restart() { st = fresh(); hist = []; render(); }
document.getElementById('scene').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.begin !== undefined) { st.intro = false; render(); document.getElementById('scene').scrollIntoView({block: 'start'}); } else if (b.dataset.restart !== undefined) restart(); else choose(+b.dataset.i); });
document.getElementById('restart').addEventListener('click', restart);
document.getElementById('back').addEventListener('click', () => { if (!hist.length) return; st = JSON.parse(hist.pop()); const sc = SC[st.scene]; const enter = sc.on_enter; sc.on_enter = []; render(); sc.on_enter = enter; });
try { const saved = JSON.parse(localStorage.getItem('drahtlande')); if (saved && saved.st && SC[saved.st.scene]) { st = saved.st; hist = saved.hist || []; const sc = SC[st.scene]; const enter = sc.on_enter; sc.on_enter = []; render(); sc.on_enter = enter; } else restart(); } catch (e) { restart(); }
}
start();
