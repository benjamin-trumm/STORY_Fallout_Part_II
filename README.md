# Die Drahtlande

Interaktive Geschichte nach Fallout: New Vegas, Fassung 3.1. Tess Calder, Leitungsläuferin der NCR, findet fünf Tage vor der Wahl die Hochspannungsleitung bei Mast 247 durchtrennt und muss herausfinden, wer geschnitten hat. Vier Entscheidungen, vier Enden, 7 Seiten pro Durchgang.

## Ordnerstruktur

```
index.html                         Die fertige Seite (eine Datei, Story eingebettet, läuft ohne Webserver)
storyline/
├── drahtlande_story.json          Die komplette Geschichte (Szenen, Entscheidungen, Werte)
├── drahtlande_prototyp.html       Dieselbe Seite wie index.html (Ausgabe des Build-Skripts)
├── drahtlande_prototyp_v2_alt.html Gestaltungsrahmen (Himmel, Karte, Farben), Grundlage des Builds
├── drahtlande_seitenbaum.html/.png Übersicht aller Seiten und Entscheidungen
└── quellen/
    ├── make_story.py              Schreibt drahtlande_story.json
    ├── build_prototyp.py          Baut drahtlande_prototyp.html aus JSON und Gestaltungsrahmen
    └── build_seitenbaum.py        Baut den Seitenbaum
```

## Funktionen der Seite

- Einleitung ohne Spoiler: Welt, Wahl, Figur, Fraktionen (NCR, Lichtgenossenschaft, Asche).
- Akte oben mit Vertrauen der Fraktionen, Folgen der Entscheidungen, Beweisen und Stärke am Wahltag. Folgen der letzten Wahl stehen gelb umrandet oben auf jeder Seite.
- Karte mit echten Orten aus New Vegas (Boulder City, Camp McCarran, Fortification Hill, Mojave Outpost, Primm, Ivanpah, Eldorado-Trockensee) als Pop-up: 4 Zoomstufen (Mausrad zum Mauszeiger, Pinch auf dem Handy), verschieben per Ziehen. Schrift, Symbole und Linien bleiben beim Zoomen gleich groß. Ein Ping markiert den aktuellen Ort.
- Ton mit Web Audio erzeugt, keine Audiodateien: gedämpftes Summen, Klick- und Hover-Töne, ein Geigerzähler, der je nach Strahlung am Ort schneller tickt. Standardmäßig an und leise, startet beim ersten Klick. Lautstärkeregler und Stummschalten werden gespeichert.
- Responsiv: auf dem Handy eine Leiste mit vier Knöpfen (Zurück, Karte, Ton, Neu), die Akte lässt sich einklappen.
- Der Spielstand wird im Browser gespeichert (localStorage). „Neu“ setzt ihn zurück.

## Geschichte ändern

```
cd storyline/quellen
python3 make_story.py ../drahtlande_story.json
python3 build_prototyp.py
python3 build_seitenbaum.py
cp ../drahtlande_prototyp.html ../../index.html
```

## Starten und hosten

`index.html` per Doppelklick öffnen, oder lokal mit `python3 -m http.server 8000` und `http://localhost:8000`. Es ist eine statische Seite, jeder Static Host funktioniert (GitHub Pages: Branch `main`, Ordner `/ (root)`). Schriften kommen von Google Fonts, dafür braucht die Seite Internet.
