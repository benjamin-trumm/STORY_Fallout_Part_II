#!/usr/bin/env python3
"""Erzeugt storyline/drahtlande_seitenbaum.html aus storyline/drahtlande_story.json.

Fassung 3.1 (Story rund ums Kabel, Fraktionen mit Sabotageplänen). Ein Baumdiagramm mit allen Seiten (Szenen) der interaktiven Geschichte und Pfeilen,
wohin jede Entscheidung führt. Neu erzeugen nach jeder Änderung an der Story:
    python3 -I /mnt/project-files/storyline/quellen/build_seitenbaum.py
"""
import html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "drahtlande_story.json")
OUT = os.path.join(HERE, "..", "drahtlande_seitenbaum.html")

story = json.load(open(SRC, encoding="utf-8"))
S = story["scenes"]
AKTE = story.get("akte", {})
E = html.escape

# ---------- lesbare Bedingungen und Effekte ----------
VARNAMES = {"beweis": "Beweise", "flags.kabel": "Kabel", "flags.zeichen": "Zeichen", "flags.spur": "Weg",
            "flags.venn": "Venn", "flags.ende": "Ende", "flags.licht": "Licht im Schatten", "flags.aufnahme": "Funkaufnahme",
            "flags.sender": "Sender", "flags.zeuge": "Haskel als Zeuge", "flags.liste": "Befehlsblatt",
            "flags.gefangener_frei": "Gefangener frei", "trust.ncr": "NCR", "trust.gen": "Genossenschaft",
            "trust.asche": "Asche", "sabotage": "Anschläge", "flags.plan_gen": "Plan Genossenschaft", "flags.plan_asche": "Plan Asche",
            "flags.sab_gen": "Anschlag Genossenschaft", "flags.sab_asche": "Anschlag Asche", "flags.plaene": "Pläne bekannt"}
def varname(v): return VARNAMES.get(v, v.split(".")[-1].replace("_", " "))
OPS = {"==": "=", "!=": "≠", ">=": "≥", "<=": "≤", ">": ">", "<": "<"}
def cond(c):
    if c is None: return ""
    if "all" in c: return " und ".join(cond(x) for x in c["all"])
    if "any" in c: return "(" + " oder ".join(cond(x) for x in c["any"]) + ")"
    if "not" in c: return "nicht " + cond(c["not"])
    v, op, val = c["var"], c["op"], c["value"]
    if val is True and op == "==": return varname(v)
    if val is True and op == "!=": return "nicht " + varname(v)
    if isinstance(val, str): val = "„" + val + "“"
    return f"{varname(v)} {OPS[op]} {val}"

def effects(ch):
    out = []
    for e in ch.get("effects", []):
        v = e["var"]; pre = ("wenn " + cond(e["if"]) + ": ") if e.get("if") else ""
        if v == "flags.ende": continue
        if e["op"] == "set":
            val = e["value"]
            if val is False: out.append(pre + varname(v) + " weg")
            else: out.append(pre + varname(v) + ("" if val is True else " = " + str(val)))
        else:
            n = e["value"]; out.append(pre + f"{varname(v)} {'+' if n > 0 else '−'}{abs(n)}")
    return out

# ---------- Gruppen / Farben ----------
GROUP = {"b_fort": "ncr", "b_spule": "gen", "b_ostufer": "asche",
         "e_sturz": "ncr", "e_zweifel": "gen", "e_dunkel": "asche", "e_medaille": "end"}
def group(k): return GROUP.get(k, "main")
WEICHE = {"a_mast": 1, "a_hof": 2, "b_morgen": 3, "c_nacht": 4}

# ---------- Layout ----------
W = 1330; CX = 640; COLS = {"ncr": 260, "gen": 640, "asche": 1020}
ENDX = {"e_sturz": 190, "e_zweifel": 505, "e_dunkel": 825, "e_medaille": 1140}
NW, NH = 262, 60
CH_W = 7.0
pos = {}; edges = []; labels = []; sec = []
y = 40

def choice_line(c):
    return ("🔒 " if c.get("if") else "") + (c.get("short") or c["id"])

def label_box(x, y0, lines, anchor="start", cls="", eid=""):
    w = max(len(l) for l in lines) * CH_W + 16
    h = len(lines) * 16 + 8
    if anchor == "end": x = x - w
    if anchor == "middle": x = x - w / 2
    s = [f'<g class="lbl {cls}" data-e="{eid}"><rect x="{x:.0f}" y="{y0:.0f}" width="{w:.0f}" height="{h}" rx="5"/>']
    for i, l in enumerate(lines):
        s.append(f'<text x="{x+8:.0f}" y="{y0+17+i*16:.0f}">{E(l)}</text>')
    s.append("</g>"); labels.append("".join(s))
    return w, h

def gap_for(lines): return max(54, len(lines) * 16 + 34)
def by_target(k):
    out = {}
    for c in S[k].get("choices", []): out.setdefault(c["next"], []).append(c)
    return out
def add_edge(frm, to, chs, d, cls=""):
    eid = f"{frm}__{to}"; edges.append(dict(id=eid, frm=frm, to=to, d=d, cls=cls, n=len(chs))); return eid

def straight(k, nxt, cx, extra=0):
    """Pfeil senkrecht von k nach nxt; Antworten als Liste rechts daneben."""
    global y
    chs = by_target(k)[nxt]; lines = [choice_line(c) for c in chs]
    g = gap_for(lines) + extra
    y1, y2 = y + NH, y + NH + g
    eid = add_edge(k, nxt, chs, f"M{cx},{y1} L{cx},{y2-2}", cls="lock" if any(c.get("if") for c in chs) else "")
    label_box(cx + 12, y1 + (g - (len(lines)*16+8)) / 2, lines, eid=eid)
    y = y2

sec.append((y - 8, "Akt 1 · Tag 1 · Mast 247 und Boulder City")); y += 14
for k, nxt in (("a_mast", "a_hof"), ("a_hof", "b_morgen")):
    pos[k] = (CX, y); straight(k, nxt, CX, extra=20)
pos["b_morgen"] = (CX, y); sec.append((y - 14, "@Akt 2 · Tag 2"))
mx, my = pos["b_morgen"]
# Fächer: Morgen -> drei Wege
bus_y = my + NH + 26
mt = by_target("b_morgen")
track_y = bus_y + 104
for t, col in (("b_fort", "ncr"), ("b_spule", "gen"), ("b_ostufer", "asche")):
    x = COLS[col]
    d = f"M{mx},{my+NH} L{mx},{bus_y} L{x},{bus_y} L{x},{track_y-2}" if x != mx else f"M{mx},{my+NH} L{mx},{track_y-2}"
    eid = add_edge("b_morgen", t, mt[t], d)
    label_box(x + 12, bus_y + 14, [choice_line(c) for c in mt[t]], eid=eid)
    pos[t] = (x, track_y)
sec.append((track_y - 12, None))
# drei Wege -> Nacht
coll_y = track_y + NH + 92
night_y = coll_y + 46
for t, col in (("b_fort", "ncr"), ("b_spule", "gen"), ("b_ostufer", "asche")):
    x = COLS[col]; chs = by_target(t)["c_nacht"]
    d = f"M{x},{track_y+NH} L{x},{coll_y} L{CX},{coll_y} L{CX},{night_y-2}" if x != CX else f"M{x},{track_y+NH} L{x},{night_y-2}"
    eid = add_edge(t, "c_nacht", chs, d)
    label_box(x + 12, track_y + NH + 14, [choice_line(c) for c in chs], eid=eid)
y = night_y
sec.append((y - 14, "@Akt 3 · Tag 5–6"))
pos["c_nacht"] = (CX, y); straight("c_nacht", "d_wahltag", CX, extra=10)
pos["d_wahltag"] = (CX, y)
wx, wy = pos["d_wahltag"]
bus_y = wy + NH + 26
wt = by_target("d_wahltag")
end_y = bus_y + 96
for t in ("e_sturz", "e_zweifel", "e_dunkel", "e_medaille"):
    x = ENDX[t]; chs = wt[t]
    d = f"M{wx},{wy+NH} L{wx},{bus_y} L{x},{bus_y} L{x},{end_y-2}"
    eid = add_edge("d_wahltag", t, chs, d, cls="lock" if any(c.get("if") for c in chs) else "")
    lines = [choice_line(c) for c in chs]
    label_box(x, bus_y + 16, lines, anchor="middle", eid=eid)
    pos[t] = (x, end_y)
sec.append((end_y - 12, None))
H = end_y + NH + 40

missing = set(S) - set(pos); assert not missing, missing
drawn = {(e["frm"], e["to"]) for e in edges}
for k, sc in S.items():
    for c in sc.get("choices", []):
        assert (k, c["next"]) in drawn, (k, c); assert c["next"] in S, (k, c)
n_choices = sum(len(sc.get("choices", [])) for sc in S.values())

# ---------- SVG ----------
svg = [f'<svg id="tree" viewBox="0 0 {W} {H}" width="{W}" height="{H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Baumdiagramm aller Seiten">',
       '<defs>'
       '<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#7d89aa"/></marker>'
       '<marker id="ahh" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#C9A66B"/></marker>'
       '</defs>']
_n0 = len(svg)
for sy, st in sec:
    if st and st.startswith("@"):
        svg.append(f'<text class="sec" x="{CX-14}" y="{sy:.0f}" text-anchor="end">{E(st[1:])}</text>')
    elif st:
        svg.append(f'<text class="sec" x="{CX}" y="{sy:.0f}" text-anchor="middle">{E(st)}</text>')
for col, name in (("ncr", "NCR · Befehlsblatt oder Funkwarnung"), ("gen", "Genossenschaft · Anschlag stoppen?"), ("asche", "Asche · Anschlag stoppen?")):
    svg.append(f'<text class="sec {col}" x="{COLS[col]}" y="{track_y-12:.0f}" text-anchor="middle">{E(name)}</text>')
svg.append(f'<text class="sec small" x="{CX}" y="{track_y-34:.0f}" text-anchor="middle">Tag 3–4 · nur ein Weg, danach geht es für alle in derselben Nacht weiter</text>')
svg.append(f'<text class="sec small" x="{CX}" y="{end_y-34:.0f}" text-anchor="middle">Welches Ende? Stärke = Beweise + Fraktionen hinter Tess − Anschläge am Wahltag</text>')
_secs = svg[_n0:]; del svg[_n0:]
for e in edges:
    svg.append(f'<path class="edge {e["cls"]}" id="{e["id"]}" data-from="{e["frm"]}" data-to="{e["to"]}" d="{e["d"]}" marker-end="url(#ah)"/>')
svg.extend(_secs); svg.extend(labels)
for k, (x, ny) in pos.items():
    sc = S[k]; g = group(k)
    title = sc.get("title", k); sub = sc.get("location") or ""
    if len(sub) > 34: sub = sub[:33] + "…"
    svg.append(f'<g class="node {g}{" end" if sc.get("ending") else ""}" data-id="{k}" tabindex="0">'
               f'<rect x="{x-NW/2}" y="{ny}" width="{NW}" height="{NH}" rx="9"/>'
               f'<text class="t" x="{x}" y="{ny+25}" text-anchor="middle">{E(title)}</text>'
               f'<text class="s" x="{x}" y="{ny+45}" text-anchor="middle">{E(sub)}</text>')
    if k in WEICHE:
        bx = x - NW/2 - 16
        svg.append(f'<circle class="w" cx="{bx}" cy="{ny+NH/2}" r="13"/><text class="wn" x="{bx}" y="{ny+NH/2+6}" text-anchor="middle">{WEICHE[k]}</text>')
    svg.append('</g>')
svg.append("</svg>")

# ---------- Ursache und Wirkung ----------
WIRKUNG = [
    ("Fraktionen", "die ganze Geschichte", [
        ("NCR", "Hat Mast 247 selbst geschnitten (Operation Erdung) und will Gegenschläge provozieren. Ab Vertrauen 6 gesteht Venn."),
        ("Genossenschaft", "Plant, am Wahltag die Leitung am Mojave Outpost zu kappen (−1). Passiert, außer Tess stoppt es oder die Genossenschaft vertraut ihr mit 5 oder mehr. Dann steht sie hinter Tess (+1)."),
        ("Asche", "Plant, am Wahltag den ersten Mast hinter dem Damm zu sprengen (−1). Gleiche Regel: stoppen, oder ab Vertrauen 5 steht sie hinter Tess (+1)."),
    ]),
    ("1 · Das Kabel", "Mast 247, Tag 1", [
        ("Kabelende einstecken", "Beweis. NCR −1, der Schatten bleibt eine Nacht dunkel."),
        ("Notbrücke flicken", "Genossenschaft +2, NCR −1. Schutz am Wahltag. Das Kabelende holt die NCR."),
        ("Camp McCarran melden", "NCR +2, Genossenschaft −1. Der Weg zu Venns Geständnis."),
    ]),
    ("2 · Das Zeichen", "Der Hof, Tag 1", [
        ("Venn zeigen", "Haskel verhaftet. NCR +1, Asche −2: Die Asche will Rache."),
        ("Verschweigen", "Haskel frei. Asche +3 (steht dann hinter Tess), NCR −1, Genossenschaft −1, weil Venn sich Brandt holt."),
    ]),
    ("3 · Der Weg", "Tag 3–4, nur einer", [
        ("Spule: ausreden / mitmachen", "Beide: Funkaufnahme und Sender. Ausreden stoppt den Anschlag, mitmachen bringt Genossenschaft +3, aber der Anschlag passiert sicher."),
        ("Ostufer (Haskel frei)", "Zeuge. Mit Haskel stoppen, oder gewähren lassen (Asche +2, Anschlag passiert)."),
        ("Ostufer (Haskel verhaftet)", "Sprengstoff heimlich versenken (Asche −2) oder sich als Teshka erkennen geben (Asche +4)."),
        ("Camp McCarran", "Befehlsblatt einstecken (Beweis, NCR −2) oder über Funk verlesen (Genossenschaft und Asche je +2, NCR −2)."),
    ]),
    ("4 · Venn", "Vorabend der Wahl", [
        ("Bitten auszusagen", "Klappt nur bei NCR-Vertrauen 6 oder mehr: weiterer Beweis."),
        ("Handel annehmen", "Sündenbock frei (dessen Fraktion freut sich), aber Kabelende, Aufnahme und Liste werden verbrannt."),
        ("Wegschicken", "Nichts ändert sich."),
    ]),
    ("Wahltag", "Rede des Gouverneurs", [
        ("Wahrheit, Stärke 3 oder mehr", "Ende „Der Gouverneur fällt“. Stärke = Beweise + Fraktionen hinter Tess − Anschläge."),
        ("Wahrheit, Stärke 1–2", "Ende „Ein Riss im Licht“: Pryce gewinnt knapp, aber kein Kriegsrecht."),
        ("Wahrheit, Stärke 0 oder weniger", "Ende „Kriegsrecht“."),
        ("Schweigen", "Ende „Die zweite Medaille“."),
        ("Schutz (Licht oder Sender)", "Entscheidet, ob Tess nach der Wahrheit verhaftet wird."),
    ]),
]
def wirkung_html():
    out = []
    for head, where, rows in WIRKUNG:
        out.append(f'<article class="card wk"><header><div><b>{E(head)}</b><span>{E(where)}</span></div></header><ul>'
                   + "".join(f'<li><span class="ct">{E(a)}</span> <span class="arr">→</span> {E(b)}</li>' for a, b in rows) + '</ul></article>')
    return "\n".join(out)

# ---------- Daten für Detailansicht und Liste ----------
incoming = {k: [] for k in S}
for k, sc in S.items():
    for c in sc.get("choices", []):
        incoming[c["next"]].append(k)
data = {}
for k, sc in S.items():
    data[k] = dict(title=sc.get("title", k), act=sc.get("act"), day=sc.get("day"), loc=sc.get("location", ""),
                   group=group(k), ending=bool(sc.get("ending")),
                   incoming=sorted(set(incoming[k]), key=list(S).index),
                   choices=[dict(id=c["id"], text=c.get("short") or c["id"], to=c["next"],
                                 cond=cond(c.get("if")), hint=c.get("locked_hint", ""), eff=effects(c))
                            for c in sc.get("choices", [])])
epi = {}
for card in story.get("epilogue_cards", []):
    epi.setdefault(card.get("figure", "?"), 0); epi[card.get("figure", "?")] += 1

def scene_list():
    out = []
    for i, (k, d) in enumerate(data.items(), 1):
        rows = []
        for c in d["choices"]:
            extra = ""
            if c["cond"]: extra += f'<div class="cond">🔒 nur wenn {E(c["cond"])}</div>'
            if c["eff"]: extra += f'<div class="eff">{E(" · ".join(c["eff"]))}</div>'
            rows.append(f'<li><span class="ct">{E(c["text"])}</span> <span class="arr">→</span> '
                        f'<a href="#" data-go="{c["to"]}" class="to {data[c["to"]]["group"]}">{E(data[c["to"]]["title"])}</a>{extra}</li>')
        if d["ending"]:
            rows.append(f'<li class="endnote">Ende der Geschichte. Danach folgen die Epilog-Karten, die zu den Entscheidungen passen.</li>')
        inc = ", ".join(f'<a href="#" data-go="{j}">{E(data[j]["title"])}</a>' for j in d["incoming"]) or "Start der Geschichte"
        act = "Ende" if d["ending"] else f"Akt {d['act']}" + (f" · Tag {d['day']}" if d["day"] else "")
        out.append(f'<article class="card {d["group"]}" id="card-{k}"><header><span class="no">{i:02d}</span>'
                   f'<div><b>{E(d["title"])}</b><span>{E(act)} · {E(d["loc"])}</span></div></header>'
                   f'<p class="from">Kommt von: {inc}</p><ul>{"".join(rows)}</ul></article>')
    return "\n".join(out)

page = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Seitenbaum – Die Drahtlande</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:dark;--bg:#141A2B;--panel:#1d2539;--panel2:#262f48;--ink:#E8E1D3;--quiet:#a9a396;--line:#7d89aa;--acc:#C9A66B;--ncr:#6FD3FF;--gen:#F2B544;--asche:#e08a52}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 Barlow,system-ui,sans-serif}}
.band{{padding:clamp(24px,4vw,44px) max(3vw,16px) 10px;max-width:1360px;margin:0 auto}}
h1{{font:700 clamp(32px,5vw,46px)/1.05 "Barlow Condensed",sans-serif;margin:0 0 8px}}
h2{{font:700 28px/1.1 "Barlow Condensed",sans-serif;margin:40px 0 6px}}
.lead{{color:var(--quiet);margin:0 0 12px;max-width:80ch}}
.stats{{display:flex;flex-wrap:wrap;gap:10px;margin:6px 0 14px}}
.stats div{{background:var(--panel);border:1px solid #33405f;border-radius:8px;padding:6px 12px;font-size:14px;color:var(--quiet)}}
.stats b{{color:var(--ink);font:700 22px "Barlow Condensed",sans-serif;margin-right:6px}}
.key{{display:flex;flex-wrap:wrap;gap:8px 20px;color:var(--quiet);font-size:14px;margin:0 0 10px;align-items:center}}
.key svg{{vertical-align:middle;margin-right:6px}}
.tools{{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 10px}}
button,select{{font:600 14px Barlow,sans-serif;background:var(--panel2);color:var(--ink);border:1px solid #3e4a6b;border-radius:7px;padding:6px 12px;cursor:pointer}}
.wrap{{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:16px;max-width:1720px;margin:0 auto;padding:0 max(2vw,12px)}}
.scroll{{overflow:auto;background:#10162a;border:1px solid #2a3452;border-radius:12px;max-height:88vh}}
#tree{{display:block;margin:0 auto;transform-origin:0 0}}
#side{{position:sticky;top:12px;align-self:start;background:var(--panel);border:1px solid #33405f;border-radius:12px;padding:14px 16px;max-height:88vh;overflow:auto}}
#side h3{{font:700 22px/1.1 "Barlow Condensed",sans-serif;margin:0 0 2px}}
#side .meta{{color:var(--quiet);font-size:13.5px;margin-bottom:8px}}
#side ol{{padding-left:18px;margin:6px 0}} #side li{{margin:0 0 8px;font-size:14.5px}}
#side .cond{{color:var(--gen);font-size:13px}} #side .eff{{color:var(--quiet);font-size:13px}}
#side a,.list a{{color:var(--acc);text-decoration:none;border-bottom:1px dotted}}
/* SVG */
.sec{{font:700 17px "Barlow Condensed",sans-serif;fill:var(--quiet);letter-spacing:.02em;paint-order:stroke;stroke:#10162a;stroke-width:7px;stroke-linejoin:round}}
.sec.small{{font-size:14px;font-weight:600}}
.sec.ncr{{fill:var(--ncr)}}.sec.gen{{fill:var(--gen)}}.sec.asche{{fill:var(--asche)}}
.edge{{fill:none;stroke:var(--line);stroke-width:2;stroke-linejoin:round}}
.edge.lock{{stroke-dasharray:7 5}}
.edge.back{{stroke:#8e7cc3}}
.edge.hi{{stroke:var(--acc);stroke-width:3.2}}
.edge.dim,.lbl.dim{{opacity:.15}}
.node{{cursor:pointer}}
.node rect{{fill:var(--panel);stroke:var(--acc);stroke-width:2}}
.node.ncr rect{{stroke:var(--ncr)}}.node.gen rect{{stroke:var(--gen)}}.node.asche rect{{stroke:var(--asche)}}
.node.end rect{{stroke-width:3.5;fill:#232c45}}
.node .t{{font:700 18px "Barlow Condensed",sans-serif;fill:var(--ink)}}
.node .s{{font:500 12.5px Barlow,sans-serif;fill:var(--quiet)}}
.node .b{{font:600 10.5px Barlow,sans-serif;fill:#7f8aa8}}
.node:hover rect,.node:focus rect{{fill:#2b3554}}
.node.sel rect{{fill:#3a3322;stroke-width:3.5}}
.node.dim{{opacity:.3}}
.w{{fill:var(--acc)}} .wn{{font:700 15px Barlow,sans-serif;fill:#141A2B}}
.card.wk{{border-left-color:var(--acc)}}
.lbl rect{{fill:#1a2136;stroke:#3a4566}}
.lbl text{{font:500 12.5px Barlow,sans-serif;fill:#cfc8b8}}
.lbl.note rect{{fill:none;stroke:none}} .lbl.note text{{fill:#b3a6dd;font-weight:600}}
.lbl.hi rect{{stroke:var(--acc)}}
/* Liste */
.list{{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:12px;max-width:1720px;margin:0 auto;padding:0 max(2vw,12px) 50px}}
.card{{background:var(--panel);border:1px solid #33405f;border-left:4px solid var(--acc);border-radius:10px;padding:10px 14px}}
.card.ncr{{border-left-color:var(--ncr)}}.card.gen{{border-left-color:var(--gen)}}.card.asche{{border-left-color:var(--asche)}}
.card header{{display:flex;gap:10px;align-items:baseline}}
.card .no{{font:700 20px "Barlow Condensed",sans-serif;color:var(--quiet)}}
.card b{{font:700 20px/1.1 "Barlow Condensed",sans-serif;display:block}}
.card header span:not(.no){{font-size:13px;color:var(--quiet)}}
.card .from{{font-size:13px;color:var(--quiet);margin:6px 0}}
.card ul{{margin:0;padding-left:18px}} .card li{{font-size:14.5px;margin:0 0 5px}}
.card .arr{{color:var(--line)}} .card .cond{{font-size:12.5px;color:var(--gen)}} .card .eff{{font-size:12.5px;color:var(--quiet)}}
.card .endnote{{list-style:none;margin-left:-18px;color:var(--quiet);font-size:13.5px}}
.card.flash{{outline:2px solid var(--acc)}}
@media(max-width:980px){{.wrap{{grid-template-columns:minmax(0,1fr)}}#side{{position:static}}}}
@media print{{.scroll{{max-height:none;overflow:visible}}#side,.tools{{display:none}}.wrap{{display:block}}}}
</style>
</head>
<body>
<div class="band">
<h1>Die Drahtlande, Fassung 3.1: alle Seiten und wohin sie führen</h1>
<p class="lead">Ein Hauptstrang rund um das durchtrennte Kabel: 7 Seiten bis zum Ende, vier Entscheidungen (gelbe Nummern) und vier Enden. Die drei Fraktionen sabotieren: die NCR am Anfang, Genossenschaft und Asche vielleicht am Wahltag. Jeder Kasten ist eine Seite (Szene) der interaktiven Geschichte, jeder Pfeil eine Entscheidung. Neben dem Pfeil steht, welche Antworten dorthin führen. Klick auf eine Seite: Ihre Wege werden hervorgehoben und rechts stehen alle Antworten mit Bedingungen und Folgen. Unten folgt dieselbe Übersicht als Liste.</p>
<div class="stats"><div><b>{len(S)}</b>Seiten</div><div><b>{n_choices}</b>Antworten</div><div><b>{len(edges)}</b>Pfeile</div><div><b>{sum(1 for s in S.values() if s.get('ending'))}</b>Enden</div><div><b>{len(story.get('epilogue_cards', []))}</b>Epilog-Karten</div></div>
<div class="key">
<span><svg width="40" height="10"><path d="M0,5 L32,5" stroke="#7d89aa" stroke-width="2" marker-end="url(#ah)"/></svg>führt immer dorthin</span>
<span><svg width="40" height="10"><path d="M0,5 L32,5" stroke="#7d89aa" stroke-width="2" stroke-dasharray="7 5"/></svg>🔒 nur möglich, wenn eine Bedingung stimmt</span>
<span><svg width="26" height="26"><circle cx="13" cy="13" r="11" fill="#C9A66B"/><text x="13" y="18" text-anchor="middle" font-weight="700" font-size="14" fill="#141A2B">1</text></svg>Entscheidung mit Folgen bis zum Wahltag</span>
<span style="color:var(--ncr)">■ Camp McCarran / NCR</span><span style="color:var(--gen)">■ Spule / Genossenschaft</span><span style="color:var(--asche)">■ Fortification Hill / Asche</span><span style="color:var(--acc)">■ Hauptstrang, für alle gleich</span>
</div>
<div class="tools"><button id="zin">＋ größer</button><button id="zout">− kleiner</button><button id="zfit">ganz zeigen</button><button id="clear">Auswahl aufheben</button></div>
</div>
<div class="wrap">
<div class="scroll" id="scroll">
{''.join(svg)}
</div>
<aside id="side"><h3>Seite wählen</h3><p class="meta">Klick im Baum auf eine Seite, um alle ihre Antworten, Bedingungen und Ziele zu sehen.</p></aside>
</div>
<div class="band"><h2>Ursache und Wirkung</h2><p class="lead">Was jede Entscheidung später bewirkt. Genau das zeigt auch die Akte oben im Prototyp.</p></div>
<section class="list">
{wirkung_html()}
</section>
<div class="band"><h2>Alle {len(S)} Seiten als Liste</h2><p class="lead">In der Reihenfolge der Geschichte. Ein Klick auf ein Ziel springt zu dessen Karte.</p></div>
<section class="list">
{scene_list()}
</section>
<script>
const D={json.dumps(data, ensure_ascii=False)};
const svg=document.getElementById('tree'),side=document.getElementById('side'),scroll=document.getElementById('scroll');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
let zoom=1;const W0={W},H0={H};
function setZoom(z){{zoom=Math.max(.3,Math.min(2,z));svg.setAttribute('width',W0*zoom);svg.setAttribute('height',H0*zoom);}}
document.getElementById('zin').onclick=()=>setZoom(zoom*1.2);
document.getElementById('zout').onclick=()=>setZoom(zoom/1.2);
document.getElementById('zfit').onclick=()=>setZoom(Math.min(scroll.clientWidth/W0,scroll.clientHeight/H0));
function clear(){{svg.querySelectorAll('.hi,.dim,.sel').forEach(n=>n.classList.remove('hi','dim','sel'));svg.querySelectorAll('.edge').forEach(p=>p.setAttribute('marker-end','url(#ah)'));}}
document.getElementById('clear').onclick=()=>{{clear();side.innerHTML='<h3>Seite wählen</h3><p class="meta">Klick im Baum auf eine Seite.</p>';}};
function select(id,center){{
  clear();const d=D[id];if(!d)return;
  const keep=new Set([id]);
  svg.querySelectorAll('.edge').forEach(p=>{{const on=p.dataset.from===id||p.dataset.to===id;
    if(on){{p.classList.add('hi');p.setAttribute('marker-end','url(#ahh)');keep.add(p.dataset.from);keep.add(p.dataset.to);}}else p.classList.add('dim');}});
  svg.querySelectorAll('.lbl').forEach(l=>{{const e=svg.getElementById(l.dataset.e);if(!l.dataset.e)return;if(e&&e.classList.contains('hi'))l.classList.add('hi');else l.classList.add('dim');}});
  svg.querySelectorAll('.node').forEach(n=>{{if(n.dataset.id===id)n.classList.add('sel');else if(!keep.has(n.dataset.id))n.classList.add('dim');}});
  const act=d.ending?'Ende':'Akt '+d.act+(d.day?' · Tag '+d.day:'');
  let h='<h3>'+esc(d.title)+'</h3><div class="meta">'+esc(act)+' · '+esc(d.loc)+'</div>';
  h+='<div class="meta">Kommt von: '+(d.incoming.length?d.incoming.map(j=>'<a href="#" data-go="'+j+'">'+esc(D[j].title)+'</a>').join(', '):'Start der Geschichte')+'</div>';
  if(d.ending)h+='<p>Ende der Geschichte. Danach zeigt die Geschichte die Epilog-Karten, die zu den getroffenen Entscheidungen passen.</p>';
  else h+='<b>Antworten:</b><ol>'+d.choices.map(c=>'<li>'+esc(c.text)+' → <a href="#" data-go="'+c.to+'">'+esc(D[c.to].title)+'</a>'+(c.cond?'<div class="cond">🔒 nur wenn '+esc(c.cond)+'</div>':'')+(c.hint?'<div class="cond">Hinweis: '+esc(c.hint)+'</div>':'')+(c.eff.length?'<div class="eff">'+esc(c.eff.join(' · '))+'</div>':'')+'</li>').join('')+'</ol>';
  h+='<p><a href="#card-'+id+'">zur Karte in der Liste ↓</a></p>';
  side.innerHTML=h;
  if(center){{const n=svg.querySelector('.node[data-id="'+id+'"] rect');const y=+n.getAttribute('y')*zoom, x=+n.getAttribute('x')*zoom;scroll.scrollTo({{top:y-scroll.clientHeight/3,left:x-scroll.clientWidth/3,behavior:'smooth'}});}}
}}
svg.querySelectorAll('.node').forEach(n=>{{n.addEventListener('click',()=>select(n.dataset.id));n.addEventListener('keydown',e=>{{if(e.key==='Enter')select(n.dataset.id);}});}});
document.addEventListener('click',e=>{{const a=e.target.closest('[data-go]');if(!a)return;e.preventDefault();const id=a.dataset.go;
  if(a.closest('.list')){{const c=document.getElementById('card-'+id);c.scrollIntoView({{behavior:'smooth',block:'center'}});c.classList.add('flash');setTimeout(()=>c.classList.remove('flash'),1400);}}
  else{{select(id,true);scroll.scrollIntoView({{behavior:'smooth',block:'start'}});}}}});
</script>
</body>
</html>
"""
open(OUT, "w", encoding="utf-8").write(page)
print(f"OK: {len(S)} Seiten, {n_choices} Antworten, {len(edges)} Pfeile -> {os.path.normpath(OUT)}")
