# Die Drahtlande

Interaktive Geschichte im Stil von Fallout: New Vegas. Reines HTML, CSS und JavaScript, ohne Build-Schritt.

## Ordnerstruktur

```
drahtlande/
├── index.html                 Seitengerüst
├── css/style.css              Gestaltung (Farben, Buttons, Scanlines)
├── js/engine.js               Engine: lädt die Story, rendert Szenen, speichert den Spielstand
└── data/drahtlande_story.json Die komplette Geschichte (Szenen, Entscheidungen, Werte)
```

Die Seite beginnt mit einer kurzen Einführung (Welt, Figur, Fraktionen, Karte). Über den Button „Karte“ lässt sich die Karte der Drahtlande jederzeit ein- und ausblenden; sie markiert den Ort der aktuellen Szene. Orte lassen sich anklicken und zeigen dann Beschreibung, zuständige Fraktion und den aktuellen Beziehungswert. Die Karte wird in `js/engine.js` gezeichnet (Abschnitt „Karte der Drahtlande“).

Text und Entscheidungen änderst du nur in `data/drahtlande_story.json`. Die Engine muss dafür nicht angefasst werden.

## Lokal starten (VS Code)

Die Seite lädt die Story per `fetch`. Das funktioniert nur über einen Webserver, nicht per Doppelklick auf `index.html`.

1. Ordner `drahtlande` in VS Code öffnen (Datei → Ordner öffnen).
2. Erweiterung **Live Server** (Ritwick Dey) installieren.
3. Rechtsklick auf `index.html` → **Open with Live Server**.

Alternative im Terminal (Python ist meist installiert):

```
cd drahtlande
python3 -m http.server 8000
```

Dann im Browser `http://localhost:8000` öffnen.

## Hosten

Es ist eine statische Seite. Jeder Static Host funktioniert, zum Beispiel:

- **GitHub Pages:** Inhalt des Ordners in ein Repository legen, dann unter Settings → Pages den Branch `main` und Ordner `/ (root)` wählen.
- **Netlify:** Auf app.netlify.com/drop den Ordner `drahtlande` per Drag-and-drop hochladen.
- **Vercel:** Repository importieren, Framework „Other“, kein Build-Befehl.

Wichtig: `index.html` muss im obersten Ordner der Seite liegen, und die Unterordner `css`, `js` und `data` müssen mit hochgeladen werden.

## Hinweise

- Schriften kommen von Google Fonts, dafür braucht die Seite Internet.
- Der Spielstand wird im Browser gespeichert (localStorage). „Neu beginnen“ setzt ihn zurück.
