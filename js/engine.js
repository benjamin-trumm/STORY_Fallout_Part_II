// Die Drahtlande: Engine. Die Geschichte steht komplett in data/drahtlande_story.json.
async function start() {
let S;
try { S = await (await fetch('data/drahtlande_story.json')).json(); }
catch (e) { document.getElementById('scene').innerHTML = '<h2>Story konnte nicht geladen werden</h2><p>Die Seite muss über einen Webserver laufen (z. B. VS Code „Live Server“), nicht per Doppelklick als Datei. Siehe README.md.</p>'; return; }
const V = S.variables, SC = S.scenes;
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fresh = () => ({trust: Object.fromEntries(Object.entries(V.trust).map(([k, v]) => [k, v.start])), flags: {},
  haltung: Object.fromEntries(Object.keys(V.haltung).map(k => [k, 0])), spur: {...V.spur},
  counters: Object.fromEntries(Object.entries(V.counters).map(([k, v]) => [k, v.start])), scene: S.meta.start, fb: null});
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

function render(delta) {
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
  document.getElementById('scene').innerHTML = `<div class="where">${where}</div><h2>${esc(s.title)}</h2>${fb}${paras}${tail}`;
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
document.getElementById('scene').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.restart !== undefined) restart(); else choose(+b.dataset.i); });
document.getElementById('restart').addEventListener('click', restart);
document.getElementById('back').addEventListener('click', () => { if (!hist.length) return; st = JSON.parse(hist.pop()); const sc = SC[st.scene]; const enter = sc.on_enter; sc.on_enter = []; render(); sc.on_enter = enter; });
try { const saved = JSON.parse(localStorage.getItem('drahtlande')); if (saved && saved.st && SC[saved.st.scene]) { st = saved.st; hist = saved.hist || []; const sc = SC[st.scene]; const enter = sc.on_enter; sc.on_enter = []; render(); sc.on_enter = enter; } else restart(); } catch (e) { restart(); }
}
start();
