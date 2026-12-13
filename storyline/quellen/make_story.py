#!/usr/bin/env python3
"""Schreibt die Drahtlande-Story (Fassung 3.1: Kabel + Fraktionen mit Sabotageplänen, echte Mojave-Orte) nach storyline/drahtlande_story.json."""
import json, sys

OUT = sys.argv[1]

def eq(var, val): return {"var": var, "op": "==", "value": val}
def ne(var, val): return {"var": var, "op": "!=", "value": val}
def ALL(*c): return {"all": list(c)}
def ANY(*c): return {"any": list(c)}
def NOT(c): return {"not": c}
def p(cond, text): return {"if": cond, "text": text}
def folge(cond, text): return {"if": cond, "text": text, "kind": "folge"}
def hand(cond, text): return {"if": cond, "text": text, "kind": "hand"}
def setf(var, val, cond=None):
    e = {"op": "set", "var": var, "value": val}
    if cond: e["if"] = cond
    return e
def add(var, n, cond=None):
    e = {"op": "add", "var": var, "value": n}
    if cond: e["if"] = cond
    return e

KABEL = "flags.kabel"; ZEICHEN = "flags.zeichen"; SPUR = "flags.spur"; VENN = "flags.venn"
FREI = "flags.gefangener_frei"
gezeigt, verschwiegen = eq(ZEICHEN, "gezeigt"), eq(ZEICHEN, "verschwiegen")
def ge(var, n): return {"var": var, "op": ">=", "value": n}
def lt(var, n): return {"var": var, "op": "<", "value": n}
NCR, GEN, ASCHE = "trust.ncr", "trust.gen", "trust.asche"
SCHWELLE = 5          # ab diesem Vertrauen hält eine Fraktion ihren Anschlag zurück und wartet auf Tess
VENN_SCHWELLE = 6     # ab diesem NCR-Vertrauen gesteht Venn
# Läuft ein Gegenanschlag am Wahltag?
sab_gen_laeuft = ALL(ne("flags.plan_gen", "gestoppt"), ANY(eq("flags.plan_gen", "mit"), lt(GEN, SCHWELLE)))
sab_asche_laeuft = ALL(ne("flags.plan_asche", "gestoppt"), ANY(eq("flags.plan_asche", "mit"), lt(ASCHE, SCHWELLE)))
# Steht eine Fraktion am Wahltag hinter Tess? (vertraut ihr und macht keinen Anschlag)
halt_gen = ALL(ne("flags.plan_gen", "mit"), ge(GEN, SCHWELLE))
halt_asche = ALL(ne("flags.plan_asche", "mit"), ge(ASCHE, SCHWELLE))
# Am Ende der Nacht vor der Wahl: Anschläge und Rückhalt festlegen, Stärke = Beweise + Rückhalt − Anschläge
SAB_EFFECTS = ([setf("flags.sab_gen", True, sab_gen_laeuft), add("sabotage", 1, sab_gen_laeuft),
                setf("flags.sab_asche", True, sab_asche_laeuft), add("sabotage", 1, sab_asche_laeuft),
                setf("flags.halt_gen", True, halt_gen), add("rueckhalt", 1, halt_gen),
                setf("flags.halt_asche", True, halt_asche), add("rueckhalt", 1, halt_asche)]
               + [add("staerke", 1, ge("beweis", n)) for n in range(1, 6)]
               + [add("staerke", 1, halt_gen), add("staerke", 1, halt_asche),
                  add("staerke", -1, sab_gen_laeuft), add("staerke", -1, sab_asche_laeuft)])
venn_traut = ge(NCR, VENN_SCHWELLE)
wahr = ANY(eq("flags.ende", "sturz"), eq("flags.ende", "zweifel"), eq("flags.ende", "dunkel"))
schutz = ANY(eq("flags.licht", True), eq("flags.sender", True))
gut = ANY(eq("flags.ende", "sturz"), eq("flags.ende", "zweifel"))
schlecht = ANY(eq("flags.ende", "dunkel"), eq("flags.ende", "medaille"))

scenes = {}
def scene(id, act, day, countdown, location, title, theme, text, choices=None, ending=False):
    s = {"id": id, "act": act, "day": day, "countdown": countdown, "location": location, "title": title,
         "theme": theme, "audio": "summen", "on_enter": [], "text": text}
    if ending: s["ending"] = True
    else: s["choices"] = choices
    scenes[id] = s

# ---------------------------------------------------------------- Akt 1
scene("a_mast", 1, 1, "Noch 5 Tage bis zur Wahl", "Mast 247, Ivanpah-Tal bei Primm", "Der Schnitt", "nacht", [
    "Es ist kurz nach zwei Uhr nachts. Tess Calder sitzt in ihrer Streckenhütte bei Primm und flickt einen Klettergurt. Draußen summt die Leitung, wie jede Nacht. Dieses Summen ist das Erste, was sie morgens hört, und das Letzte vor dem Einschlafen.",
    "Dann hört es auf. Die roten Warnlampen auf den Masten gehen aus, eine nach der anderen, bis zum Horizont. Irgendwo ist das Seil gerissen, und am Damm hat der Schutzschalter die ganze Leitung abgeworfen. Von hier bis nach Boulder City ist es jetzt dunkel.",
    "Das Funkgerät knackt. „Abschnitt sieben, Fehler zwischen Mast 240 und 250. Nachsehen.“ Tess startet den Leitungswagen und fährt mit Fernlicht die Masten entlang, zwanzig Minuten durch Staub und Josuabäume. Am alten Bombenkrater bei Mast 240 tickt der Geigerzähler am Armaturenbrett schneller, wie immer. Tess fährt dort nie langsamer als nötig.",
    "Bei Mast 247 liegt das Leiterseil im Sand. Kein Sturm hat es zerrissen, kein Blitz geschmolzen. Der Schnitt ist glatt und gepresst. So schneidet nur eine Hydraulikschere, und die haben in der Mojave nur die Pioniere der NCR. Daneben im Sand die Reifenspuren eines schweren Lasters.",
    "Gesehen hat das niemand, und das ist kein Zufall. Mast 247 ist der einsamste Mast im Tal, die nächste Siedlung liegt Meilen entfernt, und heute Nacht ist Neumond. Und wer nachts einen NCR-Laster an einem Mast sieht, denkt an einen Wartungstrupp. Die arbeiten nachts, wenn kaum Strom gebraucht wird.",
    "Doch dann leuchtet Tess mit der Lampe auf den Fuß des Mastes. Drei kleine Punkte sind frisch in den Stahl geritzt. Dieses Zeichen haben sie und ihr Bruder Haskel als Kinder erfunden, drüben am Ostufer des Colorado, bevor die Legion ihn verschleppte. Es heißt: Ich war hier. Ich habe es gesehen. Seit sieben Jahren hat sie nichts mehr von ihm gehört.",
    "Das Funkgerät knackt wieder. „Abschnitt sieben, Bericht!“ Tess sieht auf das abgeschnittene Kabelende. Es ist das Einzige, was zeigt, womit hier geschnitten wurde.",
], [
    {"id": "einstecken", "short": "Kabelende einstecken", "next": "a_hof",
     "text": "Sie sägt das Kabelende ab und steckt es ein. Das Licht muss warten.",
     "effects": [setf(KABEL, "behalten"), add("beweis", 1), add(NCR, -1)],
     "feedback": "Das Kabelende wiegt schwer in der Tasche. Solange die Leitung offen ist, schaltet der Damm nur das Helle Viertel von Boulder City wieder zu. Der Schatten bleibt dunkel, und dort wird man fragen, warum die Funke nicht geflickt hat."},
    {"id": "flicken", "short": "Notbrücke flicken", "next": "a_hof",
     "text": "Erst flicken, dann reden. Sie klemmt eine Notbrücke über die Lücke, damit der Damm die Leitung wieder ganz zuschalten kann.",
     "effects": [setf(KABEL, "geflickt"), setf("flags.licht", True), add(GEN, 2), add(NCR, -1)],
     "feedback": "Die Warnlampen gehen wieder an, Mast für Mast. Am Horizont glimmt Boulder City auf. Das Kabelende hängt weiter am Mast."},
    {"id": "melden", "short": "Camp McCarran melden", "next": "a_hof",
     "text": "„Sabotage bei 247. Schickt einen Trupp.“ Sie wartet, bis die Soldaten kommen, und übergibt ihnen alles.",
     "effects": [setf(KABEL, "gemeldet"), add(NCR, 2), add(GEN, -1)],
     "feedback": "Der Trupp nimmt das Kabelende mit. Über Funk lässt Captain Venn ausrichten: Gute Arbeit, Calder."},
])

scene("a_hof", 1, 1, "Noch 5 Tage bis zur Wahl", "Der Hof, Boulder City", "Venns Frage", "hell", [
    folge(eq(KABEL, "behalten"), "Als Tess im Morgengrauen zurückkommt, hat nur das Helle Viertel Strom. Die NCR hat es am Damm von Hand zugeschaltet. Im Schatten brennen Feuertonnen. Das Kabelende liegt in ihrer Werkzeugtasche."),
    folge(eq(KABEL, "geflickt"), "Als Tess im Morgengrauen zurückkommt, rufen ihr Kinder im Schatten „Funke!“ hinterher. Sie haben gesehen, wie das Licht zurückkam. Das Kabelende hängt noch am Mast."),
    folge(eq(KABEL, "gemeldet"), "Als Tess im Morgengrauen zurückkommt, nicken ihr die Soldaten im Hof zu. Das Kabelende liegt in einer Kiste der NCR. Das Helle Viertel hat wieder Strom, im Schatten bleibt es dunkel, bis der Trupp geflickt hat."),
    "Boulder City wurde einst für die Arbeiter des Damms gebaut. Heute steht in der Mitte das alte Umspannwerk, wo der Strom vom Damm ankommt, bevor er nach Westen geht. Wer für Strom bezahlen kann, wohnt im Hellen Viertel. Alle anderen leben im armen Viertel, das alle nur den Schatten nennen, mit Lampenöl und Abzweigungen, die sie heimlich an die Leitung klemmen. Sogar die Filterpumpen für das Trinkwasser hängen dort an solchen Abzweigungen. Fällt der Strom aus, schöpfen die Leute aus dem alten Brunnen, und dessen Wasser ist verstrahlt.",
    "Im Hof des Umspannwerks wartet Captain Elias Venn. Er war am Damm ihr Leutnant und hat ihr dort das Leben gerettet. Heute führt er den Sicherungstrupp, der die Leitung für Gouverneur Pryce bewacht. Seit Tess die Uniform abgelegt hat und nur noch Masten klettert, reden die beiden kaum noch miteinander.",
    "„In fünf Tagen ist Wahl“, sagt Venn. „Pryce hält seine Rede hier im Hof, vor Reportern aus Sacramento. Bis dahin will er einen Schuldigen für 247. Bring ich keinen, sucht er sich selbst einen. Und wenn es noch einmal knallt, ruft er das Kriegsrecht aus.“",
    p(eq(KABEL, "gemeldet"), "„Du hast sofort gemeldet. Wie früher. Auf dich ist Verlass, Calder.“"),
    p(eq(KABEL, "behalten"), "„Mein Trupp hat am Mast kein Kabelende gefunden. Weißt du was darüber?“ Tess schweigt."),
    p(eq(KABEL, "geflickt"), "„Licht im Schatten, bevor Camp McCarran Bescheid wusste. Du machst es mir nicht leicht, Calder.“"),
    "Dann fragt er, fast zu schnell: „Was hast du bei 247 gefunden?“ Tess denkt an die drei Punkte im Stahl. Wenn sie Venn davon erzählt, weiß er, wo er suchen muss: bei den ehemaligen Legionären am Ostufer. Bei Haskel.",
], [
    {"id": "zeigen", "short": "Venn das Zeichen zeigen", "next": "b_morgen",
     "text": "Sie zeichnet die drei Punkte auf seinen Block. „Ein Zeichen vom Ostufer.“",
     "effects": [setf(ZEICHEN, "gezeigt"), add(NCR, 1), add(ASCHE, -2), setf("flags.plaene", True)],
     "feedback": "Venn reißt das Blatt ab. „Das reicht mir.“ Er funkt einen Befehl nach Camp McCarran."},
    {"id": "verschweigen", "short": "Das Zeichen verschweigen", "next": "b_morgen",
     "text": "„Nichts, was dir hilft.“ Das Zeichen behält sie für sich.",
     "effects": [setf(ZEICHEN, "verschwiegen"), add(ASCHE, 3), add(NCR, -1), add(GEN, -1), setf("flags.plaene", True)],
     "feedback": "Venn mustert sie lange. „Dann such ich eben weiter. Irgendwen find ich.“"},
])

# ---------------------------------------------------------------- Akt 2
scene("b_morgen", 2, 2, "Noch 4 Tage bis zur Wahl", "Tess’ Werkstatt, Boulder City", "Der Morgen danach", "schatten", [
    folge(gezeigt, "In der Nacht ist ein Trupp der NCR über den Fluss gefahren. Am Ostufer haben sie einen Mann mit drei Punkten am Handgelenk festgenommen: Haskel. Im Radio meldet Pryce, der Saboteur sei gefasst. Bei der Asche kocht die Wut."),
    folge(verschwiegen, "Venn hat von dir keinen Namen bekommen. Im Hof heißt es, die NCR holt sich vor der Wahl jemanden aus dem Schatten, am liebsten Hollis Brandt, den Kopf der Genossenschaft. Die Genossenschaft ist in Aufruhr."),
    folge(eq(KABEL, "behalten"), "Der Schatten war die ganze Nacht dunkel. Die Filterpumpen standen still, Kinder haben aus dem verstrahlten Brunnen getrunken, und eine Kühlkiste mit Strahlenmedizin ist verdorben. Manche sehen Tess heute schief an. Aber das Kabelende liegt sicher in ihrer Tasche."),
    folge(eq(KABEL, "geflickt"), "Die Leute im Schatten grüßen Tess wie eine von ihnen. Aber am Morgen war ein Trupp der NCR am Mast. Das Kabelende ist weg."),
    folge(eq(KABEL, "gemeldet"), "Im Schatten weiß man, dass Tess die Soldaten gerufen hat. Die Leute drehen sich weg, wenn sie vorbeigeht."),
    "Tess breitet die Streckenkarte auf der Werkbank aus und legt sich zurecht, was sie weiß. Ein Schnitt mit einer Armeeschere. Die Spuren eines NCR-Lasters. Und Venn, der wissen wollte, was sie gesehen hat, bevor er fragte, wie es ihr geht.",
    "Der Gedanke ist ungeheuerlich, aber er passt: Was, wenn die NCR ihre eigene Leitung gekappt hat? Ein Anschlag fünf Tage vor der Wahl macht Angst, und wer Angst hat, wählt Pryce. Jeder weitere Anschlag wäre sein Vorwand für das Kriegsrecht. Dann würden Patrouillen den Schatten räumen, Genossenschaft und Asche würden als Terroristen zerschlagen, und der Strom flösse ungestört nach Kalifornien.",
    "Und die Angst wirkt schon. Auf dem Kabelmarkt, wo im Schatten alles gehandelt wird, was Strom leitet, flüstert man von zwei Gegenschlägen am Wahltag. Die Genossenschaft will die Leitung nach Westen kappen, damit Kalifornien im Dunkeln sitzt. Die Asche will den ersten Mast hinter dem Damm sprengen. Beide sagen: Wenn man uns sowieso Saboteure nennt, dann richtig. Wenn sie das tun, hat Pryce seine echten Saboteure.",
    "Tess braucht einen Beweis, und sie muss die Anschläge verhindern. Bis zur Wahl bleibt Zeit für einen Weg. Nicht für drei.",
], [
    {"id": "spule", "short": "Zur Genossenschaft", "next": "b_spule",
     "text": "Zur Genossenschaft, in ihre Bar „Die Spule“. Brandt hört heimlich den Funk der NCR ab, und er weiß, was die Genossenschaft plant.", "effects": [add(GEN, 1)]},
    {"id": "ostufer", "short": "Zur Asche", "next": "b_ostufer",
     "text": "Über den Fluss zur Asche. Wenn jemand die drei Punkte geritzt hat, dann Haskel, und dann weiß er, wer geschnitten hat.", "effects": [add(ASCHE, 1)]},
    {"id": "fort", "short": "Nach Camp McCarran", "next": "b_fort",
     "text": "Nach Camp McCarran, ins Hauptquartier der NCR, wo die Pioniere ihre Hydraulikscheren lagern.", "effects": []},
])

scene("b_spule", 2, "3–4", "Noch 3 Tage bis zur Wahl", "Bar „Die Spule“, Boulder City", "Der Drahtrekorder", "schatten", [
    "Die Bar „Die Spule“ steckt im ausgehöhlten Gehäuse eines alten Transformators. Hier trifft sich die Lichtgenossenschaft. An der Tür ist mit Kreide eine Glühbirne gemalt, das Zeichen der Genossenschaft. Hollis Brandt steht hinter der Theke und schenkt mit verbrannten Händen Kaktustee aus. Er hat Tess das Klettern beigebracht, lange bevor sie die Uniform der NCR trug.",
    folge(eq(KABEL, "geflickt"), "Er grinst. „Das Licht in der Nacht, das warst du. Der ganze Schatten redet davon.“"),
    folge(eq(KABEL, "behalten"), "„In der Nacht war's hier stockdunkel“, sagt er. „Du hättest flicken können, Funke.“ Er hilft ihr trotzdem."),
    folge(eq(KABEL, "gemeldet"), "Er sieht sie nicht an. „Du hast die Soldaten gerufen. Gestern haben sie drei von unseren Abzweigungen gekappt.“ Er hilft ihr trotzdem, aus alter Freundschaft."),
    "Im Keller steht ein Drahtrekorder aus der Zeit vor dem Krieg. Brandt hört damit seit Jahren den Funk der NCR ab, und in der Nacht des Schnitts lief das Band auf einer Frequenz, die in keinem Dienstplan steht. Eine Stimme sagt: „Erdung, Punkt eins. Mast 247 ist durch.“ Eine zweite antwortet: „Gut. Der Gouverneur will bis zur Wahl einen Schuldigen.“",
    "Brandt stoppt das Band. „Erdung. So nennen die Pioniere es, wenn sie eine Leitung absichtlich stromlos machen. Die NCR hat ihre eigene Leitung gekappt, Funke. Und jetzt sollen wir es gewesen sein.“",
    "Neben dem Rekorder liegen Bolzenschneider und eine Karte mit einem Kreuz kurz vor dem Mojave Outpost, dem Grenzposten nach Kalifornien. „Wenn Pryce redet, kappen wir die Leitung nach Westen“, sagt Brandt. „Kalifornien soll merken, wie es ist, im Dunkeln zu sitzen. Die Jungs sind fest entschlossen. Mit deinen Händen am Mast ginge es schneller.“",
    "„So oder so, nimm die Aufnahme mit. Am Wahltag klemmen wir dir meinen alten Sender ans Mikrofon, ich oder meine Leute. Dann hört dich jedes Radio in den Drahtlanden.“",
], [
    {"id": "ausreden", "short": "Den Anschlag ausreden", "next": "c_nacht",
     "text": "„Wenn ihr kappt, gebt ihr Pryce genau das, was er will. Lasst mich am Wahltag reden.“",
     "effects": [setf(SPUR, "spule_stopp"), setf("flags.plan_gen", "gestoppt"), setf("flags.aufnahme", True), setf("flags.sender", True), add("beweis", 1)],
     "feedback": "Brandt sieht lange auf die Bolzenschneider. Dann schließt er sie weg. „Ein Versuch, Funke. Deiner.“ Du hast die Funkaufnahme und am Wahltag den Sender."},
    {"id": "mitmachen", "short": "Beim Anschlag mitmachen", "next": "c_nacht",
     "text": "Sie nimmt die Karte. „Vor dem Outpost steht ein schwacher Abspannmast. Ich zeig euch, wo.“",
     "effects": [setf(SPUR, "spule_mit"), setf("flags.plan_gen", "mit"), add(GEN, 3), setf("flags.aufnahme", True), setf("flags.sender", True), add("beweis", 1)],
     "feedback": "Die Genossenschaft nimmt dich auf wie eine von ihnen. Aber am Wahltag geht im Westen das Licht aus, und Pryce bekommt seinen echten Anschlag."},
])

scene("b_ostufer", 2, "3–4", "Noch 3 Tage bis zur Wahl", "Fortification Hill, Arizona", "Über den Fluss", "ostufer", [
    "Der Colorado ist braun und schnell. Unterhalb des Damms bringt ein Fährmann Tess für ein paar NCR-Dollar auf die Arizona-Seite. Drüben ragt Fortification Hill in den Morgen, ein schwarzer Tafelberg aus Lavagestein. Hier oben stand einmal das Lager von Caesars Legion.",
    "Heute lebt hier die Asche: ehemalige Legionäre, die nach der Niederlage am Damm nicht nach Osten zurückgegangen sind. Sie leben oben auf dem Berg, weil die Senke darunter seit dem großen Krieg stark verstrahlt ist. Aber auch hier oben ist der Boden nicht sauber. Ihr Gemüse wächst klein und fleckig in der schwarzen Erde, und bevor gegessen wird, hält jemand einen alten Geigerzähler darüber. Was zu laut tickt, kommt auf den Kompost. Strom haben sie keinen. Viele tragen einen Strich Asche über den Augen, zum Zeichen, dass sie die Legion hinter sich verbrannt haben.",
    folge(gezeigt, "Haskels Feuer ist kalt. Ein Mädchen mit Asche über den Augen spuckt vor Tess in den Staub. „Die Soldaten wussten genau, wen sie suchen. Drei Punkte am Handgelenk. Wer hat ihnen das verraten?“"),
    p(gezeigt, "Dann erzählt sie doch, was Haskel ihr gesagt hat, bevor sie ihn holten. Er war in jener Nacht bei Mast 247. Ein Laster der NCR hielt am Mast, Pioniere stiegen aus und schnitten im Schein ihrer Stirnlampen das Seil. Im selben Licht konnte er die Tür lesen: Sicherungstrupp Venn. „Eure eigenen Leute haben geschnitten. Und jetzt sitzt er dafür.“"),
    p(gezeigt, "Hinter den Ruinen stapeln junge Kämpfer Sprengstoff aus den alten Beständen der Legion. „Am Wahltag fliegt der erste Mast hinter dem Damm“, sagt einer. „Für Haskel.“ Ohne Haskel hält sie niemand mehr auf."),
    p(verschwiegen, "Am größten Feuer steht ein Mann mit Narben auf den Armen und drei Punkten am Handgelenk. Haskel. Er ist älter geworden, und er sagt den Namen, den sie als Kind hatte: „Teshka.“"),
    p(verschwiegen, "„Ich hab gehört, dass du die Strecke bei Primm läufst. Nach sieben Jahren wollte ich dich sehen, also hab ich bei 247 auf dich gewartet. Dann hielt ein Laster der NCR am Mast. Pioniere stiegen aus und schnitten im Schein ihrer Stirnlampen das Seil. Im selben Licht hab ich die Tür gelesen: Sicherungstrupp Venn. Als sie weg waren, hab ich das Zeichen geritzt, damit du weißt, dass es einen Zeugen gibt. Und als dein Wagen kam, hab ich mich nicht getraut. Ein Ex-Legionär an einem geschnittenen Mast, wer hätte mir geglaubt? Am Wahltag sage ich es vor allen.“"),
    p(verschwiegen, "Dann senkt er die Stimme. „Aber meine Jungen wollen am Wahltag den ersten Mast hinter dem Damm sprengen. Sie sagen: Wenn sie uns sowieso Saboteure nennen, dann richtig. Auf mich hören sie nur noch halb.“"),
], [
    {"id": "entschaerfen", "short": "Haskel frei: mit ihm den Anschlag stoppen", "next": "c_nacht", "if": verschwiegen,
     "text": "„Dann holen wir den Sprengstoff heute Nacht, du und ich. Wie früher, als wir Kinder waren.“",
     "effects": [setf(SPUR, "ostufer_stopp"), setf("flags.plan_asche", "gestoppt"), setf("flags.zeuge", True), add("beweis", 1)],
     "feedback": "In der Nacht versenken Tess und Haskel die Kisten im Fluss. Haskel wird am Wahltag aussagen, und der Mast bleibt stehen."},
    {"id": "lassen", "short": "Haskel frei: die Asche gewähren lassen", "next": "c_nacht", "if": verschwiegen,
     "text": "„Es ist euer Fluss. Ich sag euch nicht, was ihr tun sollt.“",
     "effects": [setf(SPUR, "ostufer_mit"), setf("flags.plan_asche", "mit"), add(ASCHE, 2), setf("flags.zeuge", True), add("beweis", 1)],
     "feedback": "Die Kämpfer nicken dir zu. Haskel wird am Wahltag aussagen, aber am Damm wird ein Mast fallen, und Pryce wird darauf zeigen."},
    {"id": "heimlich", "short": "Haskel in Haft: Sprengstoff heimlich versenken", "next": "c_nacht", "if": gezeigt,
     "text": "Nachts schleicht sie zu den Kisten und rollt sie eine nach der anderen in den Fluss.",
     "effects": [setf(SPUR, "ostufer_stopp"), setf("flags.plan_asche", "gestoppt"), add(ASCHE, -2)],
     "feedback": "Der Mast bleibt stehen. Aber die Asche weiß, wer es war, und einen Zeugen hast du nicht. Haskel sitzt in Camp McCarran."},
    {"id": "teshka", "short": "Haskel in Haft: sich als Teshka zeigen", "next": "c_nacht", "if": gezeigt,
     "text": "„Ich bin Teshka, Haskels Schwester. Ich hole ihn raus. Gebt mir bis zum Wahltag.“",
     "effects": [setf(SPUR, "ostufer_teshka"), add(ASCHE, 4)],
     "feedback": "Lange sagt niemand etwas. Dann streicht das Mädchen ihr Asche über die Augen. Die Kämpfer warten, ob du dein Wort hältst. Einen Zeugen hast du nicht."},
])

scene("b_fort", 2, "3–4", "Noch 3 Tage bis zur Wahl", "Camp McCarran, New Vegas", "Das Depot", "hell", [
    "Camp McCarran ist das Hauptquartier der NCR in der Mojave, ein befestigter alter Flughafen am Rand von New Vegas. Hier holt Tess jede Woche Ersatzisolatoren. Heute ist Appell, und der Quartiermeister schickt sie allein ins hintere Depot.",
    p(eq(KABEL, "gemeldet"), "„Venn sagt, du bist wieder eine von uns“, ruft er ihr nach. Niemand folgt ihr."),
    p(ne(KABEL, "gemeldet"), "Ein Soldat sieht ihr nach, bis er zum Appell muss. Seit 247 traut man in Camp McCarran keiner Leitungsläuferin mehr ganz."),
    "Ganz hinten steht eine Kiste mit Siegel: SICHERUNGSTRUPP VENN, NICHT ÖFFNEN. Das Siegel ist nur aufgeklebt. Drinnen liegt eine Hydraulikschere, an den Backen klebt Kupferstaub. Darunter ein Befehlsblatt mit dem Stempel des Gouverneurs: OPERATION ERDUNG.",
    "Erster Punkt: „Mast 247, Wahlwoche“, abgehakt. Zweiter Punkt: „Schuld auf Genossenschaft und Asche lenken, bis sie zurückschlagen“. Letzter Punkt: „Schuldigen vorführen, Wahltag, Rede des Gouverneurs“.",
    "Tess liest es zweimal. Pryce hat seine eigene Leitung kappen lassen, und er will die Gegenschläge. Je mehr Genossenschaft und Asche sabotieren, desto mehr Angst, desto mehr Stimmen.",
    folge(gezeigt, "Auf dem Rückweg kommt sie an den Zellen vorbei. In einer sitzt Haskel. Er sieht Tess durch das Gitter an und sagt nichts. Das Zeichen hat ihn hierhergebracht."),
    "Im Funkraum nebenan ist niemand. Vom Exerzierplatz hört sie, wie der Appell zu Ende geht.",
], [
    {"id": "liste", "short": "Das Befehlsblatt einstecken", "next": "c_nacht",
     "text": "Sie faltet das Blatt und schiebt es unter ihr Hemd. Ein Beweis für den Wahltag.",
     "effects": [setf(SPUR, "fort_liste"), setf("flags.liste", True), add("beweis", 1), add(NCR, -2)],
     "feedback": "Du hast das Befehlsblatt. Am Abend fehlt es in der Kiste, und in Camp McCarran weiß man, wer zuletzt im Depot war."},
    {"id": "funk", "short": "Das Blatt über Funk verlesen", "next": "c_nacht",
     "text": "Sie setzt sich an das Funkgerät und liest das Blatt auf den Frequenzen der Genossenschaft und der Asche vor. „Sie wollen, dass ihr zurückschlagt. Tut es nicht.“",
     "effects": [setf(SPUR, "fort_funk"), add(GEN, 2), add(ASCHE, 2), add(NCR, -2)],
     "feedback": "Genossenschaft und Asche wissen jetzt, dass Pryce ihre Gegenschläge will. Einen Beweis in der Hand hast du nicht, das Blatt bleibt in der Kiste."},
])

# ---------------------------------------------------------------- Akt 3
scene("c_nacht", 3, 5, "Morgen ist Wahl", "Tess’ Werkstatt, Boulder City", "Venn klopft", "nacht", [
    "Am Vorabend der Wahl hängt an jedem Mast in Boulder City ein Lautsprecher. Pryces Stimme wiederholt: „Sicherheit für die Drahtlande. Morgen zeige ich euch den Saboteur.“",
    folge(gezeigt, "Haskel sitzt seit vier Tagen in einer Zelle in Camp McCarran. Morgen will Pryce ihn auf der Bühne vorführen."),
    folge(verschwiegen, "Am Abend haben Soldaten Hollis Brandt aus der Bar „Die Spule“ geholt. Weil Venn von dir keinen Namen bekam, hat er den bequemsten genommen."),
    "Spät klopft es an der Werkstatt. Venn, ohne Mütze, eine halbleere Flasche in der Hand. Er setzt sich auf die Kiste, auf der Tess sonst die Isolatoren sortiert.",
    folge(venn_traut, "„Du hast mir vertraut, Calder. Wie damals am Damm.“ Er dreht die Flasche in den Händen. „247 war mein Trupp. Ich hab den Befehl gegeben, und der Befehl kam von Pryce.“"),
    folge(NOT(venn_traut), "„Ich weiß, dass du herumschnüffelst“, sagt er. Er sieht sie nicht an. „Lass es. Das kommt von ganz oben, aus dem Büro des Gouverneurs. Morgen ist alles vorbei.“"),
    p(gezeigt, "„Gib mir, was du hast. Ich verbrenne es, und heute Nacht lasse ich Haskel frei. Niemand muss sich entscheiden. Nicht du, nicht ich.“"),
    p(verschwiegen, "„Gib mir, was du hast. Ich verbrenne es, und heute Nacht lasse ich Brandt frei. Niemand muss sich entscheiden. Nicht du, nicht ich.“"),
], [
    {"id": "aussage", "short": "Venn bitten auszusagen", "next": "d_wahltag",
     "text": "„Du sagst morgen selbst aus, Elias. Vor allen.“",
     "effects": [setf(VENN, "aussage", venn_traut), add("beweis", 1, venn_traut),
                 setf(VENN, "weigert", NOT(venn_traut))] + SAB_EFFECTS,
     "feedback": [p(venn_traut, "Venn schweigt lange. Dann nickt er. „Einmal im Leben keinen Befehl befolgen.“ Die NCR vertraut dir genug, also vertraut er dir jetzt."),
                  p(NOT(venn_traut), "Venn lacht bitter. „Du hast mir nie vertraut. Warum sollte ich dir jetzt trauen?“ Er geht. (Dafür hätte die NCR dir mehr vertrauen müssen.)")]},
    {"id": "handel", "short": "Venns Handel annehmen", "next": "d_wahltag",
     "text": "Sie gibt ihm alles, was sie gesammelt hat.",
     "effects": [setf(VENN, "handel"), setf(FREI, True), add(GEN, 1, verschwiegen), add(ASCHE, 2, gezeigt),
                 add("beweis", -1, eq(KABEL, "behalten")), setf(KABEL, "verbrannt", eq(KABEL, "behalten")),
                 add("beweis", -1, eq("flags.aufnahme", True)), setf("flags.aufnahme", False, eq("flags.aufnahme", True)),
                 add("beweis", -1, eq("flags.liste", True)), setf("flags.liste", False, eq("flags.liste", True))] + SAB_EFFECTS,
     "feedback": [p(gezeigt, "Venn wirft alles in die Feuertonne. Noch in der Nacht ist Haskel frei, und die Asche atmet auf."),
                  p(verschwiegen, "Venn wirft alles in die Feuertonne. Noch in der Nacht ist Brandt frei, und die Genossenschaft atmet auf.")]},
    {"id": "weg", "short": "Venn wegschicken", "next": "d_wahltag",
     "text": "„Geh nach Hause, Elias.“",
     "effects": [setf(VENN, "weg")] + SAB_EFFECTS,
     "feedback": "Er geht. An der Tür bleibt er kurz stehen, als wollte er noch etwas sagen."},
])

finale_text = [
    "Der Hof ist voller Menschen: vorne die Uniformen der NCR und die Leute aus dem Hellen Viertel, hinten der Schatten, am Rand ein paar Gesichter mit Asche über den Augen. Gouverneur Warren Pryce steht auf der Bühne vor dem Banner der Republik. Daneben stehen Kameras und Reporter aus Sacramento. Was heute hier gesagt wird, hört morgen der Senat.",
    folge(eq("flags.sab_gen", True), "Mitten in die Hymne hinein meldet das Funkgerät: Am Mojave Outpost ist die Leitung tot. Die Genossenschaft hat die Leitung nach Westen gekappt."),
    folge(ALL(ne("flags.sab_gen", True), eq("flags.plan_gen", "gestoppt")), "Am Mojave Outpost fließt der Strom weiter. Brandts Leute haben die Bolzenschneider weggeschlossen, wie du sie gebeten hast."),
    folge(eq("flags.halt_gen", True), "Vorne an der Bühne stehen Leute der Genossenschaft, eine Kreide-Glühbirne auf der Jacke. Die Genossenschaft vertraut dir und steht hinter dir."),
    folge(eq("flags.sab_asche", True), "Dann ein dumpfer Knall vom Damm her. Der erste Mast hinter der Staumauer kippt in die Schlucht. Die Asche hat zurückgeschlagen."),
    folge(ALL(ne("flags.sab_asche", True), eq("flags.plan_asche", "gestoppt")), "Am Damm bleibt es still. Der Sprengstoff der Asche liegt auf dem Grund des Colorado."),
    folge(eq("flags.halt_asche", True), "Am Rand stehen zwanzig Leute der Asche, Asche über den Augen, die Hände leer. Die Asche vertraut dir und steht hinter dir."),
    folge(ALL(gezeigt, ne(FREI, True)), "Neben Pryce stehen zwei Soldaten mit Haskel in Ketten. „Hier ist der Mann von der Asche, der eure Leitung zerschnitten hat!“"),
    folge(ALL(verschwiegen, ne(FREI, True)), "Neben Pryce steht Hollis Brandt in Handschellen. „Hier ist der Mann von der Genossenschaft, der eure Leitung zerschnitten hat!“"),
    folge(eq(FREI, True), "Pryce hat keinen Gefangenen, Venn hat Wort gehalten. Er spricht trotzdem von Saboteuren bei der Asche und bei der Genossenschaft."),
    p({"var": "sabotage", "op": ">=", "value": 1}, "„Seht ihr?“, ruft Pryce. „Sie greifen uns an, während wir wählen! Wählt Sicherheit. Wählt mich, und ab morgen gilt Kriegsrecht!“"),
    p({"var": "sabotage", "op": "==", "value": 0}, "„Wählt Sicherheit. Wählt mich. Mit mir gilt Kriegsrecht, bis die Leitung sicher ist.“ Aber es ist kein Knall gekommen, auf den er zeigen kann."),
    "Dann ruft er Tess auf die Bühne. „Die Heldin vom Damm! Sie hat die Sabotage entdeckt.“ Er hängt ihr eine Medaille um und hält ihr das Mikrofon hin. Die Kameras drehen sich zu ihr.",
    {"text": "Was Tess in der Hand hat:", "kind": "handhead"},
    hand(eq(KABEL, "behalten"), "Das Kabelende mit dem Abdruck der Armeeschere. Weil du es am Mast eingesteckt hast."),
    hand(eq(KABEL, "verbrannt"), "Kein Kabelende mehr. Du hast es Venn gegeben."),
    hand(ANY(eq(KABEL, "geflickt"), eq(KABEL, "gemeldet")), "Kein Kabelende. Die NCR hat es vom Mast geholt, weil du es dort gelassen hast."),
    hand(eq("flags.aufnahme", True), "Brandts Funkaufnahme: „Erdung, Punkt eins.“ Weil du zur Genossenschaft gegangen bist."),
    hand(eq("flags.liste", True), "Das Befehlsblatt der Operation Erdung mit dem Stempel des Gouverneurs. Weil du es in Camp McCarran eingesteckt hast."),
    hand(eq("flags.zeuge", True), "Haskel in der Menge. Er hat den Laster von Venns Trupp gesehen. Weil du sein Zeichen verschwiegen hast."),
    hand(eq(VENN, "aussage"), "Venn am Rand der Bühne, bereit auszusagen. Weil die NCR dir vertraut."),
    hand(eq("flags.halt_gen", True), "Die Genossenschaft steht hinter dir. Weil sie dir vertraut."),
    hand(eq("flags.halt_asche", True), "Die Asche steht hinter dir. Weil sie dir vertraut."),
    hand({"var": "sabotage", "op": ">=", "value": 1}, "Gegen dich: Jeder Anschlag heute spricht für Pryce und zieht einen Punkt ab."),
    hand(eq("flags.licht", True), "Hinten rücken die Leute aus dem Schatten nach vorn, denen du das Licht zurückgebracht hast. Sie werden dich nicht allein lassen."),
    hand(eq("flags.sender", True), "Brandts alter Sender ist ans Mikrofon geklemmt. Jedes Radio in den Drahtlanden hört mit."),
    hand({"var": "beweis", "op": "<=", "value": 0}, "Kein einziger Beweis, den ein Senat glauben würde."),
    "Pryce lächelt. „Sag den Leuten, wer ihre Leitung zerschnitten hat.“",
]
B = lambda op, n: {"var": "beweis", "op": op, "value": n}
SB = lambda op, n: {"var": "sabotage", "op": op, "value": n}
# Stärke = Beweise + Rückhalt − Anschläge: 3 oder mehr → Sturz, 1–2 → Zweifel, sonst → Kriegsrecht
ST = lambda op, n: {"var": "staerke", "op": op, "value": n}
c_sturz = ST(">=", 3)
c_zweifel = ALL(ST(">=", 1), ST("<", 3))
WAHR = "„Die NCR hat die Leitung zerschnitten. Auf Befehl des Gouverneurs.“"
scene("d_wahltag", 3, 6, "Wahltag", "Der Hof, Boulder City", "Die Rede des Gouverneurs", "hell", finale_text, [
    {"id": "wahr_stark", "short": "Wahrheit sagen (Stärke ≥ 3)", "next": "e_sturz", "text": WAHR,
     "if": c_sturz, "effects": [setf("flags.ende", "sturz")]},
    {"id": "wahr_knapp", "short": "Wahrheit sagen (Stärke 1–2)", "next": "e_zweifel", "text": WAHR,
     "if": c_zweifel, "effects": [setf("flags.ende", "zweifel")]},
    {"id": "wahr_leer", "short": "Wahrheit sagen (Stärke ≤ 0)", "next": "e_dunkel", "text": WAHR,
     "if": ALL(NOT(c_sturz), NOT(c_zweifel)), "effects": [setf("flags.ende", "dunkel")]},
    {"id": "schweigen", "short": "Schweigen und die Medaille nehmen", "next": "e_medaille",
     "text": "Sie behält die Medaille und sagt, was Pryce hören will.", "effects": [setf("flags.ende", "medaille")]},
])

# ---------------------------------------------------------------- Enden
scene("e_sturz", "ende", 6, "Wahlabend", "Boulder City und Sacramento", "Der Gouverneur fällt", "hell", [
    "Tess sagt es ins Mikrofon, und die Kameras laufen. Dann legt sie auf das Rednerpult, was sie hat.",
    p(eq(VENN, "aussage"), "Venn tritt neben sie. „Operation Erdung. Mein Trupp hat geschnitten, auf Befehl des Gouverneurs.“"),
    p(eq("flags.zeuge", True), "Haskel ruft aus der Menge, was er bei 247 gesehen hat. Niemand hält ihn auf."),
    "Pryce lässt das Mikrofon abdrehen. Zu spät. Die Menge hat gehört, was sie gehört hat.",
    p(SB("==", 0), "Und weil weder die Genossenschaft noch die Asche zurückgeschlagen hat, gibt es nichts, worauf er zeigen kann."),
    "Am Abend zählen die Wahlhelfer: Die Drahtlande haben gegen Warren Pryce gestimmt. Der Senat in Sacramento ruft ihn zurück, und Kriegsrecht gibt es keines. Jetzt weiß jeder, wer an der Leitung geschnitten hat.",
    "Eine Woche später schickt der Senat eine neue Gouverneurin: Ruth Calloway, Richterin aus Shady Sands, der ältesten Stadt der Republik. Ihr erster Satz im Hof von Boulder City: „Die Leitung gehört nicht dem Gouverneur. Sie gehört den Drahtlanden.“",
], ending=True)
scene("e_zweifel", "ende", 6, "Wahlabend", "Boulder City und Sacramento", "Ein Riss im Licht", "schatten", [
    "Tess sagt die Wahrheit. Aber es reicht nicht ganz.",
    p(SB(">=", 1), "Pryce zeigt nach draußen, wo der Rauch des Anschlags aufsteigt. „Eine Fälschung, und da drüben seht ihr, wer wirklich sabotiert.“ Viele glauben ihm."),
    p(SB("==", 0), "Pryce nennt ihre Beweise eine Fälschung der Asche, und viele glauben ihm."),
    "Am Abend gewinnt Pryce die Wahl knapp und wird Senator. Doch Zeitungen in Sacramento drucken Tess’ Geschichte, und der Senat lässt das Kriegsrecht nicht zu. Eine Untersuchung beginnt. Gouverneur der Mojave wird Pryces Stellvertreter Owen Haddock, ein vorsichtiger Beamter, der weiß, dass Sacramento ihm jetzt genau zusieht.",
    "Es ist kein Sieg. Aber es ist ein Riss, durch den Licht fällt.",
], ending=True)
scene("e_dunkel", "ende", 6, "Wahlabend", "Boulder City", "Kriegsrecht", "feuer", [
    "Tess sagt die Wahrheit.",
    p(SB(">=", 1), "Aber draußen steigt der Rauch der Anschläge auf, und jeder sieht ihn. Gegen echte Saboteure helfen keine Worte."),
    p(SB("==", 0), "Aber es ist zu wenig. Ihr Wort gegen das eines Gouverneurs."),
    "Pryce nennt sie eine verwirrte Veteranin vom Damm. Er gewinnt die Wahl deutlich. Am nächsten Morgen gilt Kriegsrecht in den Drahtlanden, und Patrouillen räumen den Schatten. Wer dort wohnte, zieht hinaus in die verstrahlten Senken vor der Stadt. Das Kommando in den Drahtlanden übernimmt Colonel Harlan Briggs, ein Mann, der nie ohne Befehl handelt.",
], ending=True)
scene("e_medaille", "ende", 6, "Wahlabend", "Das Helle Viertel, Boulder City", "Die zweite Medaille", "hell", [
    "Tess sagt ins Mikrofon, was Pryce hören will. Die Menge klatscht, vorne mehr als hinten.",
    "Pryce gewinnt die Wahl und wird Senator. Das Kriegsrecht gilt, bis die Leitung sicher ist. Also für immer.",
    p(eq("flags.zeuge", True), "Haskel stand in der Menge. Er ging, bevor sie von der Bühne kam."),
    "Tess bekommt ein Zimmer im Hellen Viertel, mit Licht, das nie ausgeht. Die Medaille legt sie zu der vom Damm, in dieselbe Schachtel. Auch die öffnet sie nie.",
], ending=True)

def card(id, fig, cond, text): return {"id": id, "figure": fig, "if": cond, "text": text}
cards = [
    # Tess
    card("tess_licht", "Tess Calder", ALL(wahr, eq("flags.licht", True)), "Als die Soldaten sie von der Bühne holen wollten, stellte sich der Schatten dazwischen. Die Leute, denen sie das Licht zurückgebracht hatte. Niemand legte ihr Handschellen an."),
    card("tess_sender", "Tess Calder", ALL(wahr, eq("flags.sender", True), ne("flags.licht", True)), "Weil jedes Radio mitgehört hatte, wagte niemand, sie festzunehmen. Ihre Stimme war schon überall."),
    card("tess_haft_sturz", "Tess Calder", ALL(eq("flags.ende", "sturz"), NOT(schutz)), "Tess wurde noch auf der Bühne festgenommen. Sie saß zwei Nächte in einer Zelle in Camp McCarran, bis der Befehl aus Sacramento kam."),
    card("tess_haft_zweifel", "Tess Calder", ALL(eq("flags.ende", "zweifel"), NOT(schutz)), "Tess wurde noch auf der Bühne festgenommen. Nach einem Monat ließ die Untersuchung sie frei."),
    card("tess_haft_dunkel", "Tess Calder", ALL(eq("flags.ende", "dunkel"), NOT(schutz)), "Tess wurde noch auf der Bühne festgenommen. Wie lange sie bleibt, entscheidet jetzt das Kriegsrecht."),
    # NCR
    card("ncr_gut", "Die NCR", gut, "In Sacramento wurde Operation Erdung zum Skandal. In der Mojave-Verwaltung regiert jetzt der Senat mit, und die neue Führung senkte als Erstes die Lichtsteuer."),
    card("ncr_schlecht", "Die NCR", schlecht, "Die Mojave-Verwaltung zog doppelt so viele Truppen an die Leitung. In Sacramento fragte niemand, warum."),
    # Genossenschaft
    card("gen_sab", "Die Lichtgenossenschaft", eq("flags.sab_gen", True), "Drei Leute der Genossenschaft wurden für den Anschlag am Mojave Outpost verurteilt. Pryce hatte bekommen, was er wollte."),
    card("gen_gut", "Die Lichtgenossenschaft", ALL(ne("flags.sab_gen", True), gut), "Im Herbst bekam der Schatten seine erste legale Leitung und sauberes Wasser aus eigenen Filterpumpen. Die Genossenschaft nannte sie „die Funke“."),
    card("gen_schlecht", "Die Lichtgenossenschaft", ALL(ne("flags.sab_gen", True), schlecht), "Die Genossenschaft ging in den Untergrund. Im Schatten brennen weiter Feuertonnen."),
    card("brandt_deal", "Hollis Brandt", ALL(verschwiegen, eq(FREI, True)), "Brandt kam in der Nacht vor der Wahl frei. Er hat nie gefragt, wofür."),
    card("brandt_frei", "Hollis Brandt", ALL(verschwiegen, ne(FREI, True), gut), "Brandt kam frei und schenkte eine Woche lang umsonst aus."),
    card("brandt_lager", "Hollis Brandt", ALL(verschwiegen, ne(FREI, True), schlecht), "Brandt kam ins Arbeitslager. Die Bar „Die Spule“ blieb zu, die Glühbirne aus Kreide an der Tür verblasste."),
    # Asche
    card("asche_sab", "Die Asche", eq("flags.sab_asche", True), "Nach dem Anschlag am Damm sperrte die NCR alle Fähren. Am Ostufer wurde es noch dunkler."),
    card("asche_gut", "Die Asche", ALL(ne("flags.sab_asche", True), gut), "Nach der Wahl fuhr zum ersten Mal eine Fähre über den Colorado, ohne dass jemand Schmiergeld zahlte."),
    card("asche_schlecht", "Die Asche", ALL(ne("flags.sab_asche", True), schlecht), "Die Asche blieb auf ihrer Seite des Flusses und wartete. Wie lange noch, weiß keiner."),
    card("haskel_deal", "Haskel", ALL(gezeigt, eq(FREI, True)), "Haskel kam in der Nacht vor der Wahl frei. Er weiß bis heute nicht, was seine Schwester dafür bezahlt hat."),
    card("haskel_frei", "Haskel", ALL(gezeigt, ne(FREI, True), gut), "Haskel kam frei. Er nannte sie wieder Teshka, aber erst nach einem Winter."),
    card("haskel_lager", "Haskel", ALL(gezeigt, ne(FREI, True), schlecht), "Haskel wurde als Saboteur verurteilt und in ein Arbeitslager im Westen gebracht. In seiner Akte stand das Zeichen, das Tess Venn gezeigt hatte."),
    card("haskel_wartet", "Haskel", ALL(verschwiegen, ne("flags.zeuge", True)), "Haskel erfuhr erst Wochen später, was in Boulder City passiert war. Er hatte am Fluss auf seine Schwester gewartet."),
    # Venn
    card("venn_aussage_gut", "Elias Venn", ALL(eq(VENN, "aussage"), gut), "Venn sagte vor dem Militärgericht gegen Pryce aus. Er verlor seinen Rang, aber zum ersten Mal seit dem Damm schlief er durch."),
    card("venn_aussage_schlecht", "Elias Venn", ALL(eq(VENN, "aussage"), schlecht), "Venn hatte ausgesagt, oder wollte es. Es half nichts. Er wurde unehrenhaft entlassen und verließ die Drahtlande."),
    card("venn_weigert", "Elias Venn", eq(VENN, "weigert"), "Venn blieb Captain. Am Wahlabend saß er allein in der Kantine, vor einer leeren Flasche."),
    card("venn_handel", "Elias Venn", eq(VENN, "handel"), "Venn hielt Wort. Ob er sich für den Handel schämte, sagte er nie."),
    card("venn_weg_sturz", "Elias Venn", ALL(eq(VENN, "weg"), eq("flags.ende", "sturz")), "Mit Pryce fiel auch Venn. Beim Verhör sagte er nur einen Satz: „Calder hat recht.“"),
    card("venn_weg", "Elias Venn", ALL(eq(VENN, "weg"), ne("flags.ende", "sturz")), "Venn ließ sich nach Kalifornien versetzen. Er schrieb Tess einen Brief, den er nie abschickte."),
]

def status(cond, text): return {"if": cond, "text": text}
akte = {
    "fraktionen": [
        {"key": "ncr", "label": "NCR", "status": [
            status(ne(SPUR, None), "Hat selbst geschnitten (Operation Erdung). Sie will Gegenschläge provozieren."),
            status(eq("flags.plaene", True), "Verdacht: Hat die NCR selbst geschnitten?"),
            status(None, "Wer hat Mast 247 geschnitten?")],
         "hint": f"Ab {VENN_SCHWELLE} vertraut dir Venn ganz"},
        {"key": "gen", "label": "Genossenschaft", "status": [
            status(eq("flags.sab_gen", True), "Anschlag am Mojave Outpost ausgeführt"),
            status(ALL(eq("flags.plan_gen", "gestoppt"), ge(GEN, SCHWELLE)), "Anschlag gestoppt, steht hinter dir (+1)"),
            status(eq("flags.plan_gen", "gestoppt"), "Anschlag am Mojave Outpost gestoppt"),
            status(eq("flags.plan_gen", "mit"), "Anschlag am Mojave Outpost läuft, mit dir"),
            status(ALL(eq("flags.plaene", True), ge(GEN, SCHWELLE)), "Vertraut dir: kein Anschlag, steht am Wahltag hinter dir (+1)"),
            status(eq("flags.plaene", True), "Anschlag am Mojave Outpost droht"),
            status(None, "")],
         "hint": f"Ab {SCHWELLE} steht sie hinter dir, darunter droht ein Anschlag"},
        {"key": "asche", "label": "Asche", "status": [
            status(eq("flags.sab_asche", True), "Anschlag auf den Mast am Damm ausgeführt"),
            status(ALL(eq("flags.plan_asche", "gestoppt"), ge(ASCHE, SCHWELLE)), "Anschlag gestoppt, steht hinter dir (+1)"),
            status(eq("flags.plan_asche", "gestoppt"), "Anschlag am Damm gestoppt"),
            status(eq("flags.plan_asche", "mit"), "Anschlag am Damm läuft"),
            status(ALL(eq("flags.plaene", True), ge(ASCHE, SCHWELLE)), "Vertraut dir: kein Anschlag, steht am Wahltag hinter dir (+1)"),
            status(eq("flags.plaene", True), "Anschlag am Damm droht"),
            status(None, "")],
         "hint": f"Ab {SCHWELLE} steht sie hinter dir, darunter droht ein Anschlag"},
    ],
    "slots": [
        {"id": "kabel", "label": "Das Kabel", "var": KABEL, "values": {
            "behalten": {"text": "Kabelende eingesteckt", "folge": "Beweis für den Wahltag. Venn ist misstrauisch (NCR −1)."},
            "geflickt": {"text": "Notbrücke geflickt", "folge": "Der Schatten hält zu dir (Genossenschaft +2). Das Kabelende holt die NCR."},
            "gemeldet": {"text": "Camp McCarran gemeldet", "folge": "Venn vertraut dir (NCR +2). Das Kabelende hat die NCR."},
            "verbrannt": {"text": "Kabelende an Venn gegeben", "folge": "Der Beweis ist verbrannt."}}},
        {"id": "zeichen", "label": "Das Zeichen", "var": ZEICHEN, "values": {
            "gezeigt": {"text": "Venn gezeigt", "folge": "Haskel verhaftet, die Asche hasst dich (−2)."},
            "verschwiegen": {"text": "Verschwiegen", "folge": "Haskel frei (Asche +3). Venn holt sich Brandt."}}},
        {"id": "spur", "label": "Der Weg", "var": SPUR, "values": {
            "spule_stopp": {"text": "Genossenschaft: Anschlag ausgeredet", "folge": "Funkaufnahme und Sender. Kein Anschlag der Genossenschaft."},
            "spule_mit": {"text": "Genossenschaft: beim Anschlag dabei", "folge": "Funkaufnahme und Sender, aber am Mojave Outpost wird die Leitung gekappt."},
            "ostufer_stopp": {"text": "Asche: Sprengstoff versenkt", "folge": "Kein Anschlag der Asche."},
            "ostufer_mit": {"text": "Asche: gewähren lassen", "folge": "Haskel sagt aus, aber der Mast am Damm fällt."},
            "ostufer_teshka": {"text": "Asche: als Teshka erkannt", "folge": "Die Asche vertraut dir (+4). Kein Zeuge."},
            "fort_liste": {"text": "Camp McCarran: Befehlsblatt eingesteckt", "folge": "Beweis. Das Camp weiß es (NCR −2)."},
            "fort_funk": {"text": "Camp McCarran: Befehlsblatt über Funk verlesen", "folge": "Genossenschaft und Asche gewarnt (je +2). Kein Beweis."}}},
        {"id": "venn", "label": "Venn", "var": VENN, "values": {
            "aussage": {"text": "Er sagt aus", "folge": "Ein Zeuge aus der NCR."},
            "weigert": {"text": "Er weigert sich", "folge": "Die NCR vertraut dir zu wenig."},
            "handel": {"text": "Handel angenommen", "folge": "Gefangener frei, Beweise verbrannt."},
            "weg": {"text": "Weggeschickt", "folge": "Er hält sich raus."}}},
    ],
    "beweise": [
        {"if": eq(KABEL, "behalten"), "label": "Kabelende"},
        {"if": eq("flags.aufnahme", True), "label": "Funkaufnahme"},
        {"if": eq("flags.liste", True), "label": "Befehlsblatt"},
        {"if": eq("flags.zeuge", True), "label": "Haskel als Zeuge"},
        {"if": eq(VENN, "aussage"), "label": "Venns Aussage"},
    ],
    "schutz": [
        {"if": eq("flags.licht", True), "label": "Der Schatten steht hinter dir"},
        {"if": eq("flags.sender", True), "label": "Brandts Sender"},
    ],
}

story = {
    "meta": {"title": "Die Drahtlande", "subtitle": "Eine interaktive Geschichte nach Fallout: New Vegas",
             "language": "de", "version": "3.1", "start": "a_mast", "author": "Benjamin Trumm",
             "notes": "Fassung 3.1 vom 13.12.2026: echte Orte aus Fallout: New Vegas (Boulder City, Camp McCarran, Fortification Hill, Mojave Outpost, Ivanpah, Primm, Eldorado-Trockensee) statt erfundener Namen, Wahl und Kriegsrecht im Text erklärt. Fassung 3 vom 12.12.2026: ein Hauptstrang rund um das durchtrennte Kabel. Die NCR sabotiert selbst (Operation Erdung), um Genossenschaft und Asche zu Gegenschlägen zu provozieren. Tess’ Entscheidungen verändern das Vertrauen der Fraktionen und damit, ob am Wahltag Anschläge passieren. Ältere Fassungen: drahtlande_story_fassung3_alt.json, drahtlande_story_fassung2_alt.json und drahtlande_story_alt.json."},
    "variables": {
        "trust": {
            "ncr": {"label": "NCR", "short": "NCR", "start": 5, "min": 0, "max": 10, "color": "#6FD3FF"},
            "gen": {"label": "Genossenschaft", "short": "Genossenschaft", "start": 4, "min": 0, "max": 10, "color": "#F2B544"},
            "asche": {"label": "Asche", "short": "Asche", "start": 3, "min": 0, "max": 10, "color": "#8B3A1E"},
        },
        "schwellen": {"fraktion_wartet": SCHWELLE, "venn_gesteht": VENN_SCHWELLE},
        "counters": {"beweis": {"label": "Beweise", "start": 0},
                     "sabotage": {"label": "Anschläge am Wahltag", "start": 0},
                     "rueckhalt": {"label": "Fraktionen, die hinter Tess stehen", "start": 0},
                     "staerke": {"label": "Stärke am Wahltag: Beweise + Rückhalt − Anschläge", "start": 0}},
        "flags": {
            "kabel": {"type": "enum", "values": ["behalten", "geflickt", "gemeldet", "verbrannt"], "desc": "Entscheidung 1: Was Tess am Mast mit dem Kabelende macht"},
            "licht": {"type": "bool", "desc": "Tess hat das Licht im Schatten zurückgebracht (Schutz am Wahltag)"},
            "zeichen": {"type": "enum", "values": ["gezeigt", "verschwiegen"], "desc": "Entscheidung 2: Haskels Zeichen Venn gezeigt oder verschwiegen"},
            "plaene": {"type": "bool", "desc": "Die Gegenschläge der Fraktionen sind bekannt (ab Tag 2)"},
            "spur": {"type": "enum", "values": ["spule_stopp", "spule_mit", "ostufer_stopp", "ostufer_mit", "ostufer_teshka", "fort_liste", "fort_funk"], "desc": "Entscheidung 3: Weg an Tag 2–3 und was Tess dort tut"},
            "plan_gen": {"type": "enum", "values": ["gestoppt", "mit"], "desc": "Anschlag der Genossenschaft am Mojave Outpost"},
            "plan_asche": {"type": "enum", "values": ["gestoppt", "mit"], "desc": "Anschlag der Asche auf den ersten Mast hinter dem Damm"},
            "sab_gen": {"type": "bool", "desc": "Die Genossenschaft schlägt am Wahltag zu"},
            "sab_asche": {"type": "bool", "desc": "Die Asche schlägt am Wahltag zu"},
            "halt_gen": {"type": "bool", "desc": "Die Genossenschaft steht am Wahltag hinter Tess"},
            "halt_asche": {"type": "bool", "desc": "Die Asche steht am Wahltag hinter Tess"},
            "aufnahme": {"type": "bool", "desc": "Brandts Funkaufnahme (Beweis)"},
            "sender": {"type": "bool", "desc": "Brandts Sender am Wahltag (Schutz)"},
            "zeuge": {"type": "bool", "desc": "Haskel sagt am Wahltag aus (Beweis)"},
            "liste": {"type": "bool", "desc": "Befehlsblatt der Operation Erdung (Beweis)"},
            "venn": {"type": "enum", "values": ["aussage", "weigert", "handel", "weg"], "desc": "Entscheidung 4: Venn in der Nacht vor der Wahl"},
            "gefangener_frei": {"type": "bool", "desc": "Venn hat den Sündenbock (Haskel oder Brandt) freigelassen"},
            "ende": {"type": "enum", "values": ["sturz", "zweifel", "dunkel", "medaille"], "desc": "Welches Ende"},
        },
    },
    "akte": akte,
    "rules": {
        "conditions": "Eine Bedingung ist {var, op, value}, kombinierbar mit {all:[...]}, {any:[...]}, {not:{...}}. op ist ==, !=, >=, <=, > oder <. Nicht gesetzte Flags gelten als null.",
        "effects": "Ein Effekt ist {op:'add'|'set', var, value} mit optionalem if. trust-Werte werden auf min/max begrenzt.",
        "fraktionen": f"Genossenschaft und Asche planen Gegenschläge für den Wahltag. Ein Anschlag passiert, außer Tess hat ihn gestoppt oder die Fraktion vertraut ihr mit {SCHWELLE} oder mehr. Hat Tess mitgemacht, passiert er immer. Vertraut eine Fraktion Tess mit {SCHWELLE} oder mehr und plant keinen Anschlag, steht sie am Wahltag hinter ihr. Venn gesteht nur bei NCR-Vertrauen {VENN_SCHWELLE} oder mehr.",
        "wahltag": "Stärke = Beweise + Fraktionen, die hinter Tess stehen − Anschläge am Wahltag. 3 oder mehr: Pryce verliert. 1 bis 2: Pryce gewinnt knapp, kein Kriegsrecht. 0 oder weniger: Kriegsrecht.",
        "text": "text ist eine Liste von Absätzen. Ein Absatz ist ein String oder {if, text, kind}. kind 'folge' zeigt den Absatz als Kasten „Folge deiner Wahl“, kind 'hand' als Punkt in der Liste „Was Tess in der Hand hat“.",
        "choices": "Antworten mit if, die nicht erfüllt sind, werden ausgeblendet.",
        "feedback": "feedback ist ein String oder eine Liste von Absätzen wie bei text.",
        "akte": "Die Akte oben zeigt die drei Fraktionen mit Vertrauen und Anschlagsplan, die vier Entscheidungen mit ihrer Folge, die Beweise und den Schutz für den Wahltag.",
        "endings": "Szenen mit ending zeigen ihren Text und danach alle epilogue_cards, deren if stimmt, in Listenreihenfolge.",
    },
    "scenes": scenes,
    "epilogue_cards": cards,
}
json.dump(story, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", len(scenes), "Seiten", sum(len(s.get("choices", [])) for s in scenes.values()), "Antworten", len(cards), "Karten")
