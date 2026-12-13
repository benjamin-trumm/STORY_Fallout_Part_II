#!/usr/bin/env python3
"""Erzeugt storyline/drahtlande_prototyp.html (Engine Version 2) aus
storyline/drahtlande_story.json und dem Gestaltungsrahmen der alten Fassung
(storyline/drahtlande_prototyp_v2_alt.html: Himmel, Karte, Farben, Schriften).

Neu erzeugen nach jeder Änderung an der Story:
    python3 -I /mnt/project-files/storyline/quellen/build_prototyp.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "drahtlande_prototyp_v2_alt.html")
SRC = os.path.join(HERE, "..", "drahtlande_story.json")
OUT = os.path.join(HERE, "..", "drahtlande_prototyp.html")

html = open(BASE, encoding="utf-8").read()
story = json.load(open(SRC, encoding="utf-8"))

def sub(pattern, repl, s, flags=re.S, count=1):
    new, n = re.subn(pattern, lambda m: repl, s, count=count, flags=flags)
    assert n == count, ("nicht gefunden", pattern[:60])
    return new

# ---------- Story einsetzen ----------
blob = json.dumps(story, ensure_ascii=False, indent=1).replace("</", "<\\/")
html = sub(r'<script id="story" type="application/json">.*?</script>',
           f'<script id="story" type="application/json">{blob}</script>', html)

# ---------- CSS: Akte statt Vertrauensbalken ----------
CSS = """
.akte{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:18px 0 8px}
.akte .meter{padding:9px 11px}
.akte .meter b{font-size:13px;color:var(--quiet)}
.akte .meter b i{font-style:normal;color:var(--acc);margin-right:6px}
.akte .val{display:block;font:600 16px/1.25 Barlow,sans-serif;color:var(--ink);margin-top:3px}
.akte .val.open{color:var(--quiet);font-weight:400;font-style:italic}
.akte .fol{display:block;font:13px/1.35 Barlow,sans-serif;color:var(--quiet);margin-top:3px}
.akte .meter.new{box-shadow:0 0 0 1px var(--acc),0 0 16px rgba(255,182,66,.35)}
.akte .sum{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:6px 18px;font:13px var(--mono);color:var(--quiet);padding:8px 11px}
.akte .sum b{color:var(--acc);font-weight:400}
.akte .pip{display:inline-block;width:10px;height:10px;border:1px solid var(--acc);margin-right:3px;vertical-align:-1px}
.akte .pip.on{background:var(--acc);box-shadow:0 0 6px var(--acc)}
@media(max-width:760px){.akte{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:420px){.akte{grid-template-columns:minmax(0,1fr)}}
.folge{border:1px solid var(--line);border-left:3px solid var(--acc);background:rgba(255,182,66,.07);padding:8px 14px;margin:0 0 14px;max-width:68ch}
.folge small{display:block;font:12px var(--mono);color:var(--acc);letter-spacing:.08em;text-transform:uppercase;margin-bottom:2px}
.hand{margin:4px 0 16px;padding:10px 14px;border:1px dashed var(--line);max-width:68ch}
.hand b{display:block;font:13px var(--mono);color:var(--acc);letter-spacing:.06em;text-transform:uppercase;margin-bottom:6px}
.hand ul{margin:0;padding-left:20px}.hand li{margin:0 0 6px}
.akte .frow{grid-column:1/-1;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.akte .frak .fn{color:var(--c);font-size:14px}
.akte .lv{font:12px var(--mono);color:var(--quiet)}
.akte .frak .track i.on{background:var(--c);box-shadow:0 0 6px var(--c)}
.akte .frak .track i.mark{outline:1px solid var(--ink);outline-offset:1px}
.akte .hint{display:block;font:11px var(--mono);color:var(--quiet);opacity:.75;margin-top:2px}
@media(max-width:600px){.akte .frow{grid-template-columns:minmax(0,1fr)}}
.ih{font:600 15px var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--acc);margin:22px 0 6px}
.ziel{border:1px solid var(--acc);background:rgba(255,182,66,.08);padding:10px 14px;margin:14px 0 18px;max-width:68ch}
.countdown{float:right;font:13px/1.3 var(--mono);color:var(--warn);letter-spacing:.06em;text-transform:uppercase}
"""
html = html.replace("</style>", CSS + "</style>", 1)
html = html.replace('<div class="trust" id="trust"></div>', '<div class="akte" id="akte" aria-label="Akte: deine Entscheidungen und ihre Folgen"></div>', 1)
html = html.replace("Prototyp. Die Geschichte kommt komplett aus drahtlande_story.json, diese Seite ist nur die Engine.",
                    "Prototyp, Fassung 3.1. Die Geschichte kommt komplett aus drahtlande_story.json, diese Seite ist nur die Engine.", 1)

# ---------- Zustand, Bedingungen, Effekte ----------
html = sub(r"const fresh = \(\) => .*?const level = n => [^\n]*\n", r"""const fresh = () => ({trust: Object.fromEntries(Object.entries(V.trust).map(([k, v]) => [k, v.start])), flags: {}, counters: Object.fromEntries(Object.entries(V.counters).map(([k, v]) => [k, v.start])), scene: S.meta.start, fb: null, intro: true, last: null});
let st, hist = [];
const get = v => { const [a, b] = v.split('.'); return (a === 'flags' || a === 'trust') && b !== undefined ? (st[a][b] ?? null) : (st.counters[v] ?? 0); };
const test = c => { if (!c) return true; if (c.all) return c.all.every(test); if (c.any) return c.any.some(test); if (c.not) return !test(c.not);
  const a = get(c.var), b = 'ref' in c ? get(c.ref) : c.value;
  switch (c.op) { case '==': return a === b; case '!=': return a !== b; }
  if (a === null || b === null) return false;
  return {'>=': a >= b, '<=': a <= b, '>': a > b, '<': a < b}[c.op]; };
const apply = e => { if (!test(e.if)) return; const [a, b] = e.var.split('.');
  let box = st.counters, key = e.var; if ((a === 'flags' || a === 'trust') && b !== undefined) { box = st[a]; key = b; }
  box[key] = e.op === 'set' ? e.value : (box[key] ?? 0) + e.value;
  if (a === 'trust') { const t = V.trust[key]; box[key] = Math.max(t.min, Math.min(t.max, box[key])); } };
const level = n => n >= 8 ? 'Verbündet' : n >= 6 ? 'Vertraut' : n >= 4 ? 'Neutral' : n >= 2 ? 'Misstrauisch' : 'Feindselig';
const paras = list => (typeof list === 'string' ? [list] : list || []).filter(b => typeof b === 'string' || test(b.if)).map(b => typeof b === 'string' ? b : b.text);
""", html)

# ---------- Akte statt Balken ----------
html = sub(r"const FC = \{ncr: '#C8B07A', gen: '#FFB642', asche: '#C2452D'\};\nfunction meters\(delta\) \{.*?\n\}\n",
r"""const FC = {ncr: '#C8B07A', gen: '#FFB642', asche: '#C2452D'};
const FL = {ncr: 'Mojave-Verwaltung der NCR', gen: 'Lichtgenossenschaft', asche: 'Die Asche'};
function stark() {
  if (st.flags.venn) return st.counters.staerke || 0;
  const W = V.schwellen.fraktion_wartet; let n = st.counters.beweis || 0;
  if (st.flags.plaene) for (const f of ['gen', 'asche']) { const pl = st.flags['plan_' + f];
    if (pl === 'mit' || (pl !== 'gestoppt' && st.trust[f] < W)) n--; else if (st.trust[f] >= W) n++; }
  return n;
}
function akte(changed, delta) {
  const A = S.akte;
  const fr = A.fraktionen.map(f => { const n = st.trust[f.key], d = delta && delta[f.key], stt = f.status.find(x => test(x.if));
    return `<div class="meter frak${d ? ' new' : ''}" style="--c:${FC[f.key]}"><b class="fn">${esc(f.label)}${d ? `<span class="delta ${d > 0 ? 'up' : 'down'}">${d > 0 ? '+' : '−'}${Math.abs(d)}</span>` : ''}</b><span class="lv">${esc(level(n))} · ${n} von 10</span><div class="track">${Array.from({length: 10}, (_, j) => `<i class="${j < n ? 'on' : ''}${j === (f.key === 'ncr' ? V.schwellen.venn_gesteht : V.schwellen.fraktion_wartet) - 1 ? ' mark' : ''}"></i>`).join('')}</div>${stt && stt.text ? `<span class="fol">${esc(stt.text)}</span>` : ''}<span class="hint">${esc(f.hint)}</span></div>`; }).join('');
  const cells = A.slots.map((sl, i) => { const v = get(sl.var), d = v !== null && sl.values[v];
    return `<div class="meter${changed && changed.includes(sl.var) ? ' new' : ''}"><b><i>${i + 1}</i>${esc(sl.label)}</b>${d ? `<span class="val">${esc(d.text)}</span><span class="fol">→ ${esc(d.folge)}</span>` : '<span class="val open">noch offen</span>'}</div>`; }).join('');
  const bw = A.beweise.filter(x => test(x.if)).map(x => x.label), sz = A.schutz.filter(x => test(x.if)).map(x => x.label);
  const n = get('beweis');
  const pips = Array.from({length: 3}, (_, i) => `<span class="pip${i < n ? ' on' : ''}"></span>`).join('');
  document.getElementById('akte').innerHTML = `<div class="frow">${fr}</div>` + cells + `<div class="meter sum"><span>Beweise: ${pips} <b>${bw.length ? esc(bw.join(', ')) : 'keine'}</b></span><span>Stärke am Wahltag, Stand jetzt: <b>${stark()}</b> (Beweise + Fraktionen hinter dir − Anschläge; ab 3 reicht es)</span><span>Schutz am Wahltag: <b>${sz.length ? esc(sz.join(', ')) : 'keiner'}</b></span></div>`;
}
""", html)

# ---------- Karte: Ortsinfo ohne Vertrauenswerte, neue Seiten ----------
html = sub(r"<div class=\"pi-f\">\$\{I\.f\.map\(f => \{.*?\.join\(''\)\}</div>`;",
           r"""<div class="pi-f">${I.f.map(f => `<div class="pi-r"><span>${I.f.length > 1 ? 'Mit dabei' : 'Hier hat das Sagen'}: <b style="color:${FC[f]}">${esc(FL[f])}</b></span><span>Vertrauen: ${esc(level(st.trust[f]))} · ${st.trust[f]} von 10</span><div class="track" style="--c:${FC[f]}">${Array.from({length: 10}, (_, i) => `<i class="${i < st.trust[f] ? 'on' : ''}"></i>`).join('')}</div></div>`).join('')}</div>`;""", html)
html = sub(r"const PLACES = \{.*?\n\};\nconst INFO = \{.*?\n\};\n", r"""const PLACES = {
  damm: {x: 706, y: 206, ic: 'damm', name: 'Hoover Dam', sub: 'Hauptschalter', lx: 718, ly: 236, a: 'start'},
  hemlock: {x: 604, y: 232, ic: 'stadt', name: 'Boulder City', sub: 'Umspannwerk · Hof · Spule', lx: 604, ly: 178, a: 'middle'},
  fort: {x: 528, y: 104, ic: 'fort', name: 'Camp McCarran', sub: 'NCR-Hauptquartier · New Vegas', lx: 544, ly: 100, a: 'start'},
  eldorado: {x: 396, y: 372, ic: 'salz', name: 'Eldorado-Trockensee', sub: 'Salzsee · Mast 60–180', lx: 396, ly: 422, a: 'middle'},
  mast247: {x: 246, y: 424, ic: 'mast', name: 'Mast 247', sub: 'Ivanpah-Tal · Abschnitt 7', lx: 246, ly: 398, a: 'middle'},
  ivanpah: {x: 158, y: 520, ic: 'siedlung', name: 'Primm', sub: 'Grenzsiedlung · Ivanpah', lx: 158, ly: 548, a: 'middle'},
  schlacke: {x: 790, y: 330, ic: 'schlacke', name: 'Fortification Hill', sub: 'Ostufer · Arizona', lx: 836, ly: 358, a: 'end'},
  west: {x: 40, y: 470, ic: 'west', name: 'Mojave Outpost', sub: 'Grenze nach Kalifornien', lx: 40, ly: 444, a: 'start'}
};
const INFO = {
  damm: {f: ['ncr'], t: 'Der Hoover Dam am Colorado, 2281 von der NCR gegen Caesars Legion gehalten. Hier entsteht der Strom, und am Hauptschalter entscheidet sich, wohin er fließt.'},
  hemlock: {f: ['ncr', 'gen'], t: 'Die alte Stadt der Dammarbeiter, wenige Meilen westlich des Damms. Im Hellen Viertel und im Hof hat die NCR das Sagen, im Schatten die Lichtgenossenschaft. Hier wohnt Tess, und hier hält Pryce am Wahltag seine Rede.'},
  fort: {f: ['ncr'], t: 'Das Hauptquartier der NCR in der Mojave, ein befestigter Flughafen am Rand von New Vegas. Depot, Funkraum und Zellen, alles hinter doppeltem Stacheldraht.'},
  eldorado: {f: ['ncr'], t: 'Ein ausgetrockneter Salzsee südwestlich von Boulder City. Zwischen Mast 60 und 180 stehen die Masten wie Skelette im weißen Staub.'},
  mast247: {f: ['ncr'], t: 'Tess’ Abschnitt im Ivanpah-Tal, dreißig Meter über der Wüste. Hier ist die Leitung durchtrennt worden.'},
  ivanpah: {f: ['ncr', 'gen'], t: 'Grenzsiedlung am Ivanpah-Trockensee, kurz vor Kalifornien. Die Leitung zieht direkt über die Dächer, Strom bekommen die Leute hier trotzdem kaum.'},
  schlacke: {f: ['asche'], t: 'Ein schwarzer Tafelberg aus Lavagestein auf der Arizona-Seite des Colorado. Hier stand Caesars Fort. Heute lebt hier die Asche, ohne Strom aus der Leitung.'},
  west: {f: ['ncr'], t: 'Der Grenzposten der NCR an der Straße nach Kalifornien. Hier verlässt die Leitung die Mojave, und der Strom geht weiter bis nach Sacramento.'}
};
""", html)
html = sub(r"const FACTIONS = \[.*?\]\];\n", "", html)
html = sub(r'<text class="mt riv" x="782" y="100">Stausee</text>', '<text class="mt riv" x="770" y="100">Lake Mead</text>', html)
html = sub(r"const placeOf = id => \{.*?\n\};\n", r"""const placeOf = id => {
  if (!id || id === 'a_mast') return 'mast247';
  if (id === 'b_fort') return 'fort';
  if (id === 'b_ostufer') return 'schlacke';
  return 'hemlock';
};
""", html)
html = sub(r"const dark = \(\) => \[[^\]]*\]\.includes\(st\.scene\);", "const dark = () => ['a_mast', 'c_nacht'].includes(st.scene) || (!!SC[st.scene] && SC[st.scene].id === 'e_dunkel');", html)

# ---------- Einführung ----------
html = sub(r"function intro\(\) \{.*?\n\}\nfunction render", r"""function intro() {
  document.body.dataset.place = 'karte'; sky(false); akte();
  document.getElementById('scene').innerHTML = `<div class="where">Einführung · Bevor es losgeht</div><h2>Die Drahtlande</h2>
  <p class="canon"><b>Anmerkung:</b> Die Geschichte spielt nach dem NCR-Ende von Fallout: New Vegas. Die Neukalifornische Republik (NCR) hat die Schlacht am Hoover Dam gegen Caesars Legion gewonnen und regiert jetzt die Mojave. Alle Orte gibt es im Spiel und auch in Wirklichkeit.</p>
  <div class="ih">Die Welt</div>
  <p>Der Hoover Dam macht Strom. Eine einzige Hochspannungsleitung bringt ihn quer durch die Wüste nach Kalifornien, ins Kernland der NCR. Das Land an dieser Leitung nennen die Leute die <b>Drahtlande</b>. Wer Strom hat, hat Licht, Wasser und Medizin. Wer keinen hat, sitzt im Dunkeln. Seit dem großen Krieg ist das Ödland an vielen Stellen radioaktiv verstrahlt. Sauberes Wasser gibt es nur aus Filterpumpen, und die brauchen Strom.</p>
  <div class="ih">Die Wahl</div>
  <p>In fünf Tagen stimmen die Drahtlande über Gouverneur <b>Warren Pryce</b> ab. Er regiert die Mojave im Auftrag der NCR und will Senator in der Hauptstadt Sacramento werden. Am Wahltag hält er in <b>Boulder City</b> seine große Rede, vor Reportern aus Sacramento. Er verspricht Sicherheit, notfalls mit <b>Kriegsrecht</b>. Das hieße: Das Militär regiert, und Gesetze und Rechte gelten nicht mehr.</p>
  <div class="ih">Du</div>
  <p>Du bist <b>Tess Calder</b>, genannt Funke. Du kletterst für die NCR auf die Masten und hältst die Leitung am Laufen. In der ersten Nacht wird die Leitung durchtrennt, und alle Lichter gehen aus. Wer war das? Bis zum Wahltag musst du es herausfinden.</p>
  <div class="ih">Wer hier lebt</div>
  <div class="cards">
   <div class="card" style="--c:${FC.ncr}"><b>Die NCR</b>Regiert mit Soldaten, Steuern und Gesetz und schickt den Strom nach Kalifornien. Vor Ort führt Captain Elias Venn die Soldaten, Tess’ alter Leutnant aus dem Krieg.</div>
   <div class="card" style="--c:${FC.gen}"><b>Die Lichtgenossenschaft (kurz: Genossenschaft)</b>Die armen Leute aus dem Schatten, dem ärmsten Viertel von Boulder City. Sie zapfen heimlich Strom ab und teilen ihn. Ihr Kopf ist Hollis Brandt. Sie treffen sich in seiner Bar „Die Spule“.</div>
   <div class="card" style="--c:${FC.asche}"><b>Die Asche</b>Ehemalige Soldaten der Legion, die nach dem Krieg am Ostufer des Colorado geblieben sind. Sie leben ohne Strom und wollen endlich dazugehören.</div>
  </div>
  <div class="choices"><button class="choice mapopen" type="button" data-map><span>Karte der Drahtlande ansehen</span></button></div>
  <div class="fb"><small>So funktioniert's</small>Nach dieser Einleitung folgen 7 Seiten bis zum Ende. Deine Entscheidungen verändern, wie sehr dir die drei Gruppen vertrauen. Oben in der <b>Akte</b> siehst du das Vertrauen, jede Entscheidung mit ihrer Folge und deine Beweise. Am Wahltag zählt, was du in der Hand hast. Mit „Zurück“ gehst du einen Schritt zurück.</div>
  <p>Es beginnt nachts in der Wüste bei Primm, in Tess’ Streckenhütte.</p>
  <div class="choices"><button class="choice" type="button" data-begin><span>Geschichte beginnen</span></button></div>`;
  drawMap();
  try { localStorage.setItem('drahtlande3', JSON.stringify({st, hist})); } catch (e) { }
}
function render""", html)

# ---------- Seite zeichnen ----------
html = sub(r"function render\(delta\) \{.*?\n\}\n\nfunction choose\(i\) \{.*?\n\}\n", r"""function render(changed, delta) {
  if (st.intro) return intro();
  const s = SC[st.scene];
  (s.on_enter || []).forEach(e => apply(e));
  document.body.dataset.place = s.theme; sky(dark()); if (humOn) { hum(false); hum(!dark()); }
  akte(changed, delta);
  let body = '', hand = [];
  const flush = () => { if (hand.length) { body += `<div class="hand"><b>${esc(hand.head || 'Was Tess in der Hand hat')}</b><ul>${hand.map(t => `<li>${esc(t)}</li>`).join('')}</ul></div>`; hand = []; } };
  for (const b of s.text) {
    if (typeof b !== 'string' && b.kind === 'handhead') { hand = []; hand.head = b.text.replace(/:$/, ''); continue; }
    if (typeof b !== 'string' && !test(b.if)) continue;
    const t = typeof b === 'string' ? b : b.text, k = typeof b === 'string' ? '' : b.kind || '';
    if (k === 'hand') { hand.push(t); continue; }
    if (hand.length || hand.head) flush();
    body += k === 'folge' ? `<div class="folge"><small>Folge deiner Wahl</small>${esc(t)}</div>` : `<p>${esc(t)}</p>`;
  }
  flush();
  const fb = st.fb && st.fb.length ? `<div class="fb">${st.fb.map(esc).join(' ')}</div>` : '';
  const where = `${s.act === 'ende' ? 'Ende' : 'Akt ' + s.act}${s.day ? ' · Tag ' + s.day : ''} · ${esc(s.location)}`;
  let tail = '';
  if (s.ending) {
    tail = `<div class="cards">` + S.epilogue_cards.filter(k => test(k.if)).map(k => `<div class="card">${k.figure ? `<b>${esc(k.figure)}</b>` : ''}${esc(k.text)}</div>`).join('') + `</div><div class="choices"><button class="choice" type="button" data-restart><span>Noch einmal spielen</span></button></div>`;
  } else {
    tail = `<div class="choices">` + s.choices.map((c, i) => test(c.if) ? `<button class="choice" type="button" data-i="${i}"><span>${esc(c.text)}</span></button>` : '').join('') + `</div>`;
  }
  document.getElementById('scene').innerHTML = `<div class="where">${where}${s.countdown ? `<span class="countdown">${esc(s.countdown)}</span>` : ''}</div><h2>${esc(s.title)}</h2>${fb}${body}${tail}`;
  drawMap();
  const fl = Object.entries(st.flags).map(([k, v]) => `<code>${esc(k)}=${esc(v)}</code>`).join(' · ') || 'noch keine';
  document.getElementById('debug').innerHTML = `<p>Seite <code>${esc(s.id)}</code> · Beweise ${st.counters.beweis} · Anschläge ${st.counters.sabotage || 0} · Vertrauen ${Object.entries(st.trust).map(([k, v]) => k + ' ' + v).join(', ')}</p><p>${fl}</p>`;
  try { localStorage.setItem('drahtlande3', JSON.stringify({st, hist})); } catch (e) { }
}

function choose(i) {
  const c = SC[st.scene].choices[i]; if (!c || !test(c.if)) return;
  hist.push(JSON.stringify(st));
  const before = JSON.stringify(st.flags), tr0 = {...st.trust};
  (c.effects || []).forEach(e => apply(e));
  const old = JSON.parse(before), changed = Object.keys(st.flags).filter(k => old[k] !== st.flags[k]).map(k => 'flags.' + k);
  const delta = Object.fromEntries(Object.keys(st.trust).map(k => [k, st.trust[k] - tr0[k]]).filter(([, v]) => v));
  st.fb = paras(c.feedback); st.scene = c.next; render(changed, delta);
  document.getElementById('scene').scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start'});
}
""", html)
html = html.replace("localStorage.getItem('drahtlande')", "localStorage.getItem('drahtlande3')", 1)
assert "haltung" not in html.split('<script>')[-1], "Reste der alten Engine"
# ---------- Handy: Knopfleiste in einer Reihe, Karte als Popup ----------
MOBILE_CSS = """
.bar{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;position:sticky;top:0;z-index:20;background:var(--bg);padding:8px 0;margin-top:6px}
.bar button{padding:10px 4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:clamp(12px,3.3vw,15px)}
@media(max-width:600px){.bar{gap:5px}.bar button::before,.bar button::after{content:none}.bar button{letter-spacing:.02em}}
#mapbox[hidden]{display:none}
#mapbox{position:fixed;inset:0;z-index:60;background:rgba(5,4,2,.84);display:flex;align-items:center;justify-content:center;padding:max(10px,env(safe-area-inset-top)) 10px 10px}
#mapbox .mpanel{background:#17110a;border:1px solid var(--acc);width:min(980px,100%);max-height:100%;overflow:auto;padding:12px 14px;box-shadow:0 0 30px rgba(0,0,0,.7)}
#mapbox .mhead{display:flex;align-items:center;justify-content:space-between;gap:8px;position:sticky;top:-12px;background:#17110a;padding:4px 0 8px;z-index:2}
#mapbox .mhead div{display:flex;gap:6px}
#mapbox .mhead button{padding:8px 12px}
#mapbox .mapwrap{margin:6px 0}
#mapbox .map{min-width:0}
#mapbox.zoom .map{min-width:900px}
body.noscroll{overflow:hidden}
@media(max-width:600px){.akte{gap:6px}.akte .meter{padding:7px 9px}.akte .hint{font-size:10.5px}.akte .val{font-size:14px}.akte .fol{font-size:12px}}
#mapbox:not(.zoom) .maplegend em{display:none}
.mapopen{margin-top:4px}
"""
html = html.replace("</style>", MOBILE_CSS + "</style>", 1)
html = sub(r'<div class="bar"><button id="back" type="button">Zurück</button><button id="mapbtn" type="button" aria-controls="mapbox">Karte</button><button id="hum" type="button">Summen an</button><button id="restart" type="button">Neu beginnen</button></div>',
           '<div class="bar"><button id="back" type="button">Zurück</button><button id="mapbtn" type="button" aria-controls="mapbox" aria-haspopup="dialog">Karte</button><button id="hum" type="button">Ton an</button><button id="restart" type="button">Neu</button></div>', html)
html = sub(r'<section class="scene mapbox" id="mapbox" hidden></section>', '<section class="mapbox" id="mapbox" role="dialog" aria-modal="true" aria-label="Karte der Drahtlande" hidden></section>', html)
html = sub(r"e.target.textContent = humOn \? 'Summen aus' : 'Summen an';", "e.target.textContent = humOn ? 'Ton aus' : 'Ton an';", html)
html = sub(r"function drawMap\(\) \{.*?centerMaps\(\); \}", r"""function drawMap() { const box = document.getElementById('mapbox'); box.hidden = !mapOpen; document.body.classList.toggle('noscroll', mapOpen);
  if (mapOpen) { box.innerHTML = `<div class="mpanel"><div class="mhead"><div class="where">Karte der Drahtlande</div><div><button type="button" data-zoom>${box.classList.contains('zoom') ? 'Ganz' : 'Zoom'}</button><button type="button" data-close>Schließen</button></div></div>${mapSVG(st.intro ? 'mast247' : placeOf(st.scene))}</div>`; box.querySelector('[data-close]').focus({preventScroll: true}); }
  else box.innerHTML = '';
  centerMaps(); }
document.getElementById('mapbox').addEventListener('click', e => { const box = e.currentTarget;
  if (e.target === box || e.target.closest('[data-close]')) { mapOpen = false; drawMap(); document.getElementById('mapbtn').focus({preventScroll: true}); }
  else if (e.target.closest('[data-zoom]')) { box.classList.toggle('zoom'); drawMap(); } });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && mapOpen) { mapOpen = false; drawMap(); } });""", html)
html = sub(r"document.getElementById\('mapbtn'\).addEventListener\('click', \(\) => \{ mapOpen = !mapOpen; drawMap\(\); if \(mapOpen\) document.getElementById\('mapbox'\).scrollIntoView\(\{block: 'nearest'\}\); \}\);",
           "document.getElementById('mapbtn').addEventListener('click', () => { mapOpen = true; drawMap(); });", html)
html = sub(r"const b = e.target.closest\('button'\); if \(!b\) return; if \(b.dataset.begin !== undefined\)",
           "const b = e.target.closest('button'); if (!b) return; if (b.dataset.map !== undefined) { mapOpen = true; drawMap(); return; } if (b.dataset.begin !== undefined)", html)

# ---------- Folgen oben, Sprung zum Seitenkopf, neuer Ton ----------
html = sub(r"const FL = \{[^}]*\};", "const FL = {ncr: 'NCR', gen: 'Genossenschaft', asche: 'Asche'};", html)
html = sub(r"if \(humOn\) \{ hum\(false\); hum\(!dark\(\)\); \}", "if (humOn) hum(true);", html)
html = sub(r"let body = '', hand = \[\];", "let body = '', top = '', hand = [];", html)
html = sub(r"body \+= k === 'folge' \? `<div class=\"folge\"><small>Folge deiner Wahl</small>\$\{esc\(t\)\}</div>` : `<p>\$\{esc\(t\)\}</p>`;",
           "if (k === 'folge') top += `<div class=\"folge\"><small>Folge deiner Wahl</small>${esc(t)}</div>`; else body += `<p>${esc(t)}</p>`;", html)
html = sub(r"const fb = st.fb && st.fb.length \? `<div class=\"fb\">\$\{st.fb.map\(esc\).join\(' '\)\}</div>` : '';",
           "const fb = st.fb && st.fb.length ? `<div class=\"folge wahl\"><small>Deine Wahl</small>${st.fb.map(esc).join(' ')}</div>` : '';", html)
html = sub(r"<h2>\$\{esc\(s.title\)\}</h2>\$\{fb\}\$\{body\}\$\{tail\}", "<h2>${esc(s.title)}</h2>${fb || top ? `<div class=\"folgen\">${fb}${top}</div>` : ''}${body}${tail}", html)
html = sub(r"  document.getElementById\('scene'\).scrollIntoView\(\{behavior: matchMedia\('\(prefers-reduced-motion: reduce\)'\).matches \? 'auto' : 'smooth', block: 'start'\}\);\n", "  toTop();\n", html)
html = sub(r"st.intro = false; render\(\); document.getElementById\('scene'\).scrollIntoView\(\{block: 'start'\}\);", "st.intro = false; render(); toTop();", html)
html = sub(r"function restart\(\) \{ st = fresh\(\); hist = \[\]; render\(\); \}", "function toTop() { window.scrollTo({top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'}); }\nfunction restart() { st = fresh(); hist = []; render(); toTop(); }", html)
html = sub(r"render\(\); sc.on_enter = enter; \}\);\ntry \{", "render(); sc.on_enter = enter; toTop(); });\ntry {", html)
# Ton: leiser Retro-Terminal-Klang (eigene Synthese per Web Audio)
html = sub(r"function hum\(on\) \{.*?\n", r"""let vol = 12;
try { const v = localStorage.getItem('drahtlande_vol2'); if (v !== null && +v >= 0 && +v <= 100) vol = +v; } catch (e) { }
function hum(on) { try { if (humOn && on) { ctx = ctx || new AudioContext(); ctx.resume();
    if (!osc) { osc = ctx.createOscillator(); gain = ctx.createGain(); osc.type = 'sawtooth'; osc.frequency.value = 60; gain.gain.value = 0; const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 160; lp.Q.value = .5; osc.connect(lp).connect(gain).connect(ctx.destination); osc.start(); }
    gain.gain.setTargetAtTime(vol / 100 * .05, ctx.currentTime, .2); }
  else if (osc) { const o = osc; gain.gain.setTargetAtTime(0, ctx.currentTime, .1); osc = null; setTimeout(() => { try { o.stop(); } catch (e) { } }, 400); } } catch (e) { } }
function blip(kind) { try { if (!humOn) return; ctx = ctx || new AudioContext(); ctx.resume(); const t = ctx.currentTime, o = ctx.createOscillator(), g = ctx.createGain(), lp = ctx.createBiquadFilter();
  const f0 = kind === 'map' ? 1700 : 1250, f1 = kind === 'map' ? 1100 : 800;
  o.type = 'square'; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + .045);
  lp.type = 'lowpass'; lp.frequency.value = 3000;
  g.gain.setValueAtTime(vol / 100 * .12, t); g.gain.exponentialRampToValueAtTime(.0001, t + .06);
  o.connect(lp).connect(g).connect(ctx.destination); o.start(t); o.stop(t + .07); } catch (e) { } }
document.addEventListener('click', e => { const el = e.target.closest && e.target.closest('button, .map .pl, summary, input[type=range]'); if (el) blip(el.matches('.map .pl') ? 'map' : 'btn'); });
""", html)
html = sub(r"document.getElementById\('hum'\).addEventListener\('click', e => \{ humOn = !humOn; hum\(humOn && !dark\(\)\); e.target.textContent = humOn \? 'Ton aus' : 'Ton an'; \}\);",
           """document.getElementById('hum').addEventListener('click', e => { humOn = !humOn; hum(!dark()); e.target.textContent = humOn ? 'Ton aus' : 'Ton an'; document.getElementById('volrow').hidden = !humOn; });
document.getElementById('vol').value = vol;
document.getElementById('vol').addEventListener('input', e => { vol = +e.target.value; try { localStorage.setItem('drahtlande_vol2', vol); } catch (er) { } hum(true); });""", html)
html = sub(r'<div class="akte" id="akte"', '<div class="volrow" id="volrow" hidden><label for="vol">Lautstärke</label><input type="range" id="vol" min="0" max="100" step="1"></div>\n<div class="akte" id="akte"', html)
html = html.replace("</style>", """
.folgen{margin:0 0 18px}
.folge{border:2px solid var(--acc);border-left-width:4px;background:rgba(255,182,66,.08);font-style:normal;color:var(--ink)}
.folge.wahl{font-style:italic}
.volrow{display:flex;align-items:center;gap:12px;margin:4px 0 6px;font:13px var(--mono);color:var(--quiet);text-transform:uppercase;letter-spacing:.06em}
.volrow[hidden]{display:none}
.volrow input{flex:1;accent-color:var(--acc);height:28px;min-width:0}
</style>""", 1)

# ---------- Handy: Akte zusammenklappbar, damit die Geschichte oben bleibt ----------
_ak = re.search(r'<div class="akte" id="akte"[^>]*></div>', html).group(0)
html = html.replace(_ak, _ak + '\n<button type="button" class="aktebtn" id="aktebtn" aria-controls="akte" aria-expanded="false">Entscheidungen und Beweise zeigen</button>', 1)
html = html.replace("</style>", """
.map path,.map polyline{pointer-events:none}
.aktebtn{display:none;width:100%;margin:0 0 6px;font-size:13px}
@media(max-width:600px){.aktebtn{display:block}.akte:not(.open)>.meter{display:none}.akte:not(.open) .frak .hint{display:none}.akte{margin-bottom:6px}}
</style>""", 1)
html = sub(r"document.getElementById\('restart'\).addEventListener\('click', restart\);", """document.getElementById('restart').addEventListener('click', restart);
document.getElementById('aktebtn').addEventListener('click', e => { const a = document.getElementById('akte'), o = a.classList.toggle('open'); e.currentTarget.setAttribute('aria-expanded', o); e.currentTarget.textContent = o ? 'Entscheidungen und Beweise verbergen' : 'Entscheidungen und Beweise zeigen'; });""", html)

# ---------- Karte zoomen, Röhreneffekt überall, Pip-Boy-artige Töne, Geigerzähler ----------
html = html.replace("</style>", """
body::after{z-index:200}
.map .ping{animation:ping 1.8s infinite}
.map .ping2{animation:ping 1.8s .9s infinite}
@media(prefers-reduced-motion:reduce){.map .ping,.map .ping2{animation:pingsoft 2.4s infinite}}
@keyframes pingsoft{0%,100%{opacity:.25}50%{opacity:1}}
#mapbox .map *{vector-effect:non-scaling-stroke}
#mapbox .map{touch-action:none;cursor:grab;user-select:none;-webkit-user-select:none}
#mapbox .map.drag{cursor:grabbing}
#mapbox .ztag{font:12px var(--mono);color:var(--quiet);letter-spacing:.06em;text-transform:uppercase;white-space:nowrap}
.bar button{text-shadow:0 0 6px rgba(255,182,66,.55);box-shadow:inset 0 0 12px rgba(255,182,66,.12)}
</style>""", 1)
html = sub(r'if \(on\) h \+= `<circle class="ping" cx="\$\{p.x\}" cy="\$\{p.y\}" r="18" fill="none" stroke="#FFB642" stroke-width="1.5"/>`;',
           'if (on) h += `<circle class="ping" cx="${p.x}" cy="${p.y}" r="18" fill="none" stroke="#FFB642" stroke-width="1.5"/><circle class="ping ping2" cx="${p.x}" cy="${p.y}" r="18" fill="none" stroke="#FFB642" stroke-width="1"/><circle cx="${p.x}" cy="${p.y}" r="13" fill="#FFB642" fill-opacity=".18"/>`;', html)
# Zoomknopf raus, Zoomstufen-Anzeige rein
html = sub(r"<button type=\"button\" data-zoom>\$\{box.classList.contains\('zoom'\) \? 'Ganz' : 'Zoom'\}</button>", "<span class=\"ztag\" id=\"ztag\">Zoom 1/4</span>", html)
html = sub(r"  else if \(e.target.closest\('\[data-zoom\]'\)\) \{ box.classList.toggle\('zoom'\); drawMap\(\); \} \}\);", "  });", html)
html = sub(r"box.querySelector\('\[data-close\]'\).focus\(\{preventScroll: true\}\); \}", "box.querySelector('[data-close]').focus({preventScroll: true}); initZoom(box.querySelector('svg.map')); }", html)
html = sub(r"function drawMap\(\) \{", r"""const ZL = [1, 1.6, 2.5, 4];
function initZoom(svg) {
  if (!svg) return;
  const W = 860, H = 620, ptrs = new Map(); let li = 0, vx = 0, vy = 0, start = null, moved = false, pinch0 = null, lastWheel = 0;
  const tag = document.getElementById('ztag');
  // Schrift, Symbole und Linien behalten beim Zoomen ihre Größe
  const txt = [...svg.querySelectorAll('text')].map(el => { const g = el.closest('.pl'), hr = g && g.querySelector('rect.hit');
    if (hr) return {el, x: +hr.getAttribute('x') + +hr.getAttribute('width') / 2, y: +hr.getAttribute('y') + +hr.getAttribute('height') / 2, tf: el.getAttribute('transform') || ''};
    return {el, x: +el.getAttribute('x') || 0, y: +el.getAttribute('y') || 0, tf: el.getAttribute('transform') || ''}; });
  const ico = [...svg.querySelectorAll('g.ico')].map(el => ({el, tf: el.getAttribute('transform') || ''}));
  const cir = [...svg.querySelectorAll('.pl circle')].map(el => ({el, r: +el.getAttribute('r')}));
  const hit = [...svg.querySelectorAll('rect.hit')].map(el => ({el, x: +el.getAttribute('x'), y: +el.getAttribute('y'), w: +el.getAttribute('width')}));
  const keep = () => { const s = 1 / ZL[li];
    txt.forEach(o => o.el.setAttribute('transform', s === 1 ? o.tf : `translate(${o.x} ${o.y}) scale(${s}) translate(${-o.x} ${-o.y}) ${o.tf}`));
    ico.forEach(o => o.el.setAttribute('transform', s === 1 ? o.tf : `${o.tf} scale(${s})`));
    cir.forEach(o => o.el.setAttribute('r', (o.r * s).toFixed(2)));
    hit.forEach(o => { const c = o.w / 2, nw = o.w * s; o.el.setAttribute('x', o.x + c - nw / 2); o.el.setAttribute('y', o.y + c - nw / 2); o.el.setAttribute('width', nw); o.el.setAttribute('height', nw); }); };
  const apply = () => { const w = W / ZL[li], h = H / ZL[li]; vx = Math.max(0, Math.min(W - w, vx)); vy = Math.max(0, Math.min(H - h, vy));
    svg.setAttribute('viewBox', `${vx.toFixed(1)} ${vy.toFixed(1)} ${w.toFixed(1)} ${h.toFixed(1)}`); if (tag) tag.textContent = `Zoom ${li + 1}/4`; keep(); };
  const zoomAt = (nl, cx, cy) => { nl = Math.max(0, Math.min(ZL.length - 1, nl)); if (nl === li) return;
    const r = svg.getBoundingClientRect(), fx = (cx - r.left) / r.width, fy = (cy - r.top) / r.height, w0 = W / ZL[li], h0 = H / ZL[li];
    const sx = vx + fx * w0, sy = vy + fy * h0; li = nl; vx = sx - fx * W / ZL[li]; vy = sy - fy * H / ZL[li]; apply(); tick('zoom'); };
  svg.addEventListener('wheel', e => { e.preventDefault(); const now = Date.now(); if (now - lastWheel < 160 || Math.abs(e.deltaY) < 2) return; lastWheel = now; zoomAt(li + (e.deltaY < 0 ? 1 : -1), e.clientX, e.clientY); }, {passive: false});
  svg.addEventListener('pointerdown', e => { ptrs.set(e.pointerId, [e.clientX, e.clientY]);
    if (ptrs.size === 1) { start = [e.clientX, e.clientY, vx, vy]; moved = false; }
    if (ptrs.size === 2) { const p = [...ptrs.values()]; pinch0 = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]); moved = true; } });
  svg.addEventListener('pointermove', e => { if (!ptrs.has(e.pointerId)) return; ptrs.set(e.pointerId, [e.clientX, e.clientY]);
    if (ptrs.size === 2 && pinch0) { const p = [...ptrs.values()], d = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]), mx = (p[0][0] + p[1][0]) / 2, my = (p[0][1] + p[1][1]) / 2;
      if (d / pinch0 > 1.3) { zoomAt(li + 1, mx, my); pinch0 = d; } else if (d / pinch0 < .77) { zoomAt(li - 1, mx, my); pinch0 = d; } return; }
    if (ptrs.size === 1 && start && li > 0) { const r = svg.getBoundingClientRect(), dx = e.clientX - start[0], dy = e.clientY - start[1];
      if (!moved && Math.hypot(dx, dy) > 6) { moved = true; svg.classList.add('drag'); }
      if (moved) { vx = start[2] - dx / r.width * W / ZL[li]; vy = start[3] - dy / r.height * H / ZL[li]; apply(); } } });
  const up = e => { ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch0 = null; if (!ptrs.size) { start = null; svg.classList.remove('drag'); } };
  svg.addEventListener('pointerup', up); svg.addEventListener('pointercancel', up); svg.addEventListener('pointerleave', up);
  svg.addEventListener('click', e => { if (moved) { e.stopPropagation(); e.preventDefault(); moved = false; } }, true);
  apply();
}
function drawMap() {""", html)
html = sub(r'<p class="maptip">Tipp: Orte auf der Karte anklicken.</p>', '<p class="maptip">Tipp: Orte anklicken. Zoomen mit dem Mausrad oder zwei Fingern, verschieben durch Ziehen.</p>', html)
# Töne: Klick, Hover, Geigerzähler (selbst erzeugt, nur im Charakter angelehnt)
html = sub(r"function blip\(kind\) \{.*?\n  o.connect\(lp\).connect\(g\).connect\(ctx.destination\); o.start\(t\); o.stop\(t \+ .07\); \} catch \(e\) \{ \} \}\n", r"""let noiseBuf = null;
function nbuf() { if (!noiseBuf) { const n = ctx.sampleRate * .2; noiseBuf = ctx.createBuffer(1, n, ctx.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < n; i++) d[i] = Math.random() * 2 - 1; } return noiseBuf; }
function burst(t, dur, f, q, amp, type) { const s = ctx.createBufferSource(), bp = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = nbuf();
  bp.type = type || 'bandpass'; bp.frequency.value = f; bp.Q.value = q; g.gain.setValueAtTime(amp, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur);
  s.connect(bp).connect(g).connect(ctx.destination); s.start(t, Math.random() * .15); s.stop(t + dur + .01); }
function thump(t, f, dur, amp) { const o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'triangle'; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * .6, t + dur);
  g.gain.setValueAtTime(amp, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur); o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + dur + .01); }
function tick(kind) { try { if (!humOn) return; ctx = ctx || new AudioContext(); ctx.resume(); const t = ctx.currentTime + .005, v = vol / 100;
  if (kind === 'hover') { burst(t, .018, 3800, 4, v * .05); return; }
  if (kind === 'geiger') { const a = v * (.18 + Math.random() * .12); burst(t, .0015, 6000, .7, a, 'highpass'); burst(t, .012, 3300, 9, a * .8); thump(t, 900, .006, a * .35); return; }
  if (kind === 'zoom') { burst(t, .03, 2200, 6, v * .08); return; }
  // Klick: kurzer metallischer Schalter mit leichtem Nachklang
  burst(t, .025, 2600, 5, v * .22); thump(t, 190, .05, v * .12); burst(t + .035, .02, 3400, 7, v * .08);
  if (kind === 'map') burst(t + .07, .02, 3000, 7, v * .1); } catch (e) { } }
const blip = kind => tick(kind === 'map' ? 'map' : 'btn');
let lastHover = null;
document.addEventListener('pointerover', e => { if (e.pointerType !== 'mouse') return; const el = e.target.closest && e.target.closest('button, .map .pl, summary'); if (el && el !== lastHover) { lastHover = el; tick('hover'); } else if (!el) lastHover = null; });
const RAD = {mast247: .55, schlacke: .75, eldorado: .3, ivanpah: .25, hemlock: .12, damm: .08, fort: .04, west: .08};
let geigerT = null;
function geiger() { clearTimeout(geigerT); if (!humOn) return; const pl = st && !st.intro ? placeOf(st.scene) : null, r = pl ? RAD[pl] || 0 : 0;
  if (r > 0) { tick('geiger'); if (Math.random() < r * .35) setTimeout(() => tick('geiger'), 25 + Math.random() * 60); } const rate = Math.max(.15, r * 6); geigerT = setTimeout(geiger, -Math.log(1 - Math.random()) / rate * 1000 + 40); }
""", html)
html = sub(r"document.addEventListener\('click', e => \{ const el = e.target.closest && e.target.closest\('button, .map .pl, summary, input\[type=range\]'\); if \(el\) blip\(el.matches\('.map .pl'\) \? 'map' : 'btn'\); \}\);",
           "document.addEventListener('click', e => { const el = e.target.closest && e.target.closest('button, .map .pl, summary'); if (el) blip(el.matches('.map .pl') ? 'map' : 'btn'); });", html)
html = sub(r"humOn = !humOn; hum\(!dark\(\)\); e.target.textContent", "humOn = !humOn; hum(true); geiger(); e.target.textContent", html)


# Ton standardmäßig an (startet beim ersten Klick/Tastendruck, Browser blockieren Autoplay); Stummschalten wird gemerkt
html = sub(r"let humOn = false;", """let humOn = true; try { if (localStorage.getItem('drahtlande_mute') === '1') humOn = false; } catch (e) { }
function sndStart() { removeEventListener('pointerdown', sndStart, true); removeEventListener('keydown', sndStart, true); if (humOn) { hum(true); geiger(); } }
addEventListener('pointerdown', sndStart, true); addEventListener('keydown', sndStart, true);
document.getElementById('hum').textContent = humOn ? 'Ton aus' : 'Ton an'; document.getElementById('volrow').hidden = !humOn;""", html)
html = sub(r"e.target.textContent = humOn \? 'Ton aus' : 'Ton an'; document.getElementById\('volrow'\).hidden = !humOn; \}\);",
           "e.target.textContent = humOn ? 'Ton aus' : 'Ton an'; document.getElementById('volrow').hidden = !humOn; try { localStorage.setItem('drahtlande_mute', humOn ? '0' : '1'); } catch (er) { } });", html)
open(OUT, "w", encoding="utf-8").write(html)
print("geschrieben:", os.path.normpath(OUT))
