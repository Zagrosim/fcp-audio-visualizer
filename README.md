# FCP Audio Visualizer

Zwei Wege, einen Audio-Spektrum-Visualizer für Final Cut Pro zu erzeugen:

- **Audio Visualizer Studio**: App ohne Code. Sprache oder Musik reinziehen, Look einstellen, live ansehen und als MP4 exportieren, dazu FCPXML-Keyframes, damit Effekte in Final Cut im Takt reagieren.
- **`visualizer.py`**: Kommandozeilen-Tool, das ProRes 4444 mit echtem Alpha-Kanal rendert (Anleitung weiter unten).

## Audio Visualizer Studio installieren

### Windows 10 und 11

1. [`windows/AudioVisualizerStudio-Setup.exe`](windows/AudioVisualizerStudio-Setup.exe) öffnen und rechts auf **Download raw file** klicken.
2. Die Datei starten. Weil sie nicht signiert ist, zeigt Windows eventuell „Der Computer wurde durch Windows geschützt“: auf **Weitere Informationen** und dann **Trotzdem ausführen** klicken. Fragt dein Browser beim Download nach, auf **Behalten** klicken.
3. Den Assistenten durchklicken. Danach liegt „Audio Visualizer Studio“ im Startmenü und auf dem Desktop.

Die App läuft offline in einem eigenen Fenster über Microsoft Edge (auf jedem Windows 10 und 11 vorhanden, sonst Chrome). Administratorrechte sind nicht nötig. Deinstallieren geht über *Einstellungen → Apps*.

Der Installer ist nur etwa 400 KB groß, deshalb muss er nicht in Teile aufgeteilt werden.

### Mac, Linux oder ohne Installation

[`Audio-Visualizer-Studio.html`](Audio-Visualizer-Studio.html) herunterladen und doppelklicken. Sie läuft in Chrome, Edge oder Safari komplett offline. `web/index.html` ist dieselbe App für claude.ai (lädt eine Bibliothek aus dem Netz).

## Was die App kann

**61 Styles** in fünf Gruppen, mit Vorschaubildern:

- **Einfach:** Scharf live, Zacken, Striche, Doppelwelle, Balken, Spiegel, Linie, Welle, Scharf laufend, Stimme, Mini-Balken, Punktreihe, Pegel, Punkt, Ring, Saite, Fläche, Stufen
- **70er:** Streifen, Regenbogen, Sonne, Hügel, Blume, Tapete, Boxen, Fernseher, Kofferradio, Lavalampe, Discokugel
- **Vintage:** Oszilloskop (auch Röhrenmonitor und alter Film), VU-Meter, Schallplatte, Tonband, Radio, Röhrenauge, Lissajous, Papier, Lichtton
- **Kassetten:** realistisch und gebraucht: Dachboden, Abgerockt, Kreppband, Flohmarkt, Sonnengelb (mit Dreck, Kratzern, Staub und abgerissenen Etiketten); sauber: Klassisch, 70er Streifen, Mixtape, Chrom, Transparent, Mikro, Umriss, Bandwelle, Schlicht. Dazu wahlweise eine einfache oder scharfe Welle, eine Linie oder Balken, über, auf oder unter der Kassette, mit eigener Gehäusefarbe und Abnutzung
- **Besonders:** Kreis, Form (um ein eigenes PNG, Logo oder eine gezeichnete Form), Memo, Blob, Bänder, Gebirge, Verlauf, Raster, Tunnel

**Beschriftung:** Alle Kassetten sowie Schallplatte, Tonband, Radio, VU-Meter, Röhrenauge, Papier, Lichtton, Boxen, Fernseher, Kofferradio, Lavalampe und Discokugel tragen eigenen Text. Schrift und Farbe passen von selbst zum Gegenstand, lassen sich aber ändern, ebenso Größe, Lage und Drehung.

**Farben:** Standard ist ein 70er-Look mit Senfgelb, Orange und Rostrot auf Braun, ohne Leuchten. Unter „Oberfläche“ gibt es Matt, Siebdruck, Kreide, Stempel und Zeitungsraster. Für Schwarz als Hintergrund (Final Cut) auf „Nur die Wellen, alles andere aus“ klicken.

**Export** (Knopf oben rechts): MP4 (H.264 oder H.265), WebM (VP9), PNG-Folge als ZIP oder Einzelbild, beide auf Wunsch mit transparentem Hintergrund. Dazu Größe bis 4K oder eigene Maße, 23,976 bis 60 Bilder pro Sekunde, Qualität oder eigene Datenrate, Ausschnitt, Ein- und Ausblenden, Tonqualität und Dateiname. H.265 kann nicht jeder Browser.

Die Beispielaufnahme ist eine Computerstimme (Piper, Stimme „Thorsten“, CC0). Die Überschriften-Schrift ist Caprasimo (SIL Open Font License). Für Beschriftungen sind außerdem Caveat, Bebas Neue und Righteous (SIL Open Font License) sowie Permanent Marker, Special Elite und Yellowtail (Apache License 2.0) eingebettet, jeweils auf lateinische Zeichen gekürzt.

**Anpassen:**

- Knöpfe: Zufall, Rückgängig, Zurücksetzen und „Nur die Wellen, alles andere aus“. Doppelklick auf einen Reglernamen setzt ihn zurück.
- Farben: 2 oder 3 Farben, 5 Verlaufsarten inkl. Regenbogen, eigene Glow-Farbe und Glow-Größe
- Form und Größe: Balkenform (gefüllt, LED, Punkte, Umriss, Spitzen), Anordnung (z. B. Bass in der Mitte), Breite, Lage, Größe, Drehung, Deckkraft, Glätten, Mindesthöhe, Spiegelung
- Reaktion: Empfindlichkeit, Kontrast, Nachklingen, Frequenzbereich von/bis
- Looks: 38 fertige Looks und eigene Looks speichern
- Hintergrund: Schwarz, Grün (Keyer), eigene Farbe, Farbverlauf oder ein eigenes Bild
- Text, Partikel (4 Richtungen, 4 Formen), Beat-Zoom, wandernde Farben, Dauerdrehung, Retro-Effekte, Fortschrittsbalken

Es werden immer nur Regler angezeigt, die im gewählten Style auch etwas bewirken.

**Final Cut Pro:** Das MP4 als verbundenen Clip über die Musik legen. Bei schwarzem Hintergrund Füllmethode *Negativ multiplizieren* (Screen), bei Grün den Effekt *Keyer*. Mit eigenem Hintergrundbild brauchst du keine Füllmethode.

### Windows-Installer selbst bauen

```bash
python3 build_standalone.py pfad/zu/mp4-muxer.js pfad/zu/webm-muxer.js
```

```bash
bash windows/build.sh
```

Braucht NSIS 3 (`apt-get install nsis` oder `brew install makensis`) und für das Icon Pillow.

## Python-Tool (ProRes mit Alpha)

![Styles](vorschau_styles.png)

Styles: `bars` · `mirror` · `circle` · `wave`

### Einmalige Installation (Mac, Terminal)

```bash
brew install ffmpeg python
```

```bash
pip3 install numpy pillow
```

(Falls du Homebrew noch nicht hast: https://brew.sh)

### Benutzung

1. Exportiere in FCP die Audiospur (oder nimm direkt die Originaldatei: wav, mp3, m4a, aiff …).
2. Rendere den Visualizer. Die `--fps` müssen zu deinem FCP-Projekt passen:

```bash
python3 visualizer.py song.wav --style bars --fps 25
```

3. Die fertige Datei `song_visualizer_bars.mov` in FCP importieren und als verbundenen Clip
   **genau an den Anfang der Audiospur** legen. Die Transparenz funktioniert automatisch.

**Tipp zum Synchronisieren:** Mit `--with-audio` landet das Audio mit im `.mov`. Dann kannst du
in FCP beide Clips markieren und *Clip → Clips synchronisieren* wählen, und anschließend das
doppelte Audio stummschalten.

#### Erst eine Vorschau ansehen (dauert eine Sekunde)

```bash
python3 visualizer.py song.wav --style circle --preview 42
```

Damit entsteht ein PNG-Standbild bei Sekunde 42. Probier damit Farben und Größen aus, bevor du
den ganzen Song renderst.

### Beispiele

```bash
python3 visualizer.py song.wav --style circle --color1 "#ffd000" --color2 "#ff3b3b" --ring
```

```bash
python3 visualizer.py song.wav --style mirror --bars 96 --gap 0.4 --fps 29.97
```

```bash
python3 visualizer.py song.wav --style wave --line-width 6 --glow 2
```

```bash
python3 visualizer.py song.wav --style bars --width 3840 --height 2160 --fps 60
```

```bash
python3 visualizer.py song.wav --style bars --width 1080 --height 1920 --y 0.75
```

Das erste Beispiel ist ein gelb-roter Kreis, das zweite mehr Balken für NTSC, das dritte eine
Wellenlinie mit starkem Glow, das vierte 4K mit 60 fps und das letzte ein Hochformat für
Reels/TikTok.

### Wichtige Optionen

| Option | Bedeutung |
|---|---|
| `--style` | `bars`, `mirror`, `circle`, `wave` |
| `--fps` | 23.976, 24, 25, 29.97, 30, 50, 59.94, 60 (wie dein Projekt!) |
| `--width/--height` | Auflösung (Standard 1920×1080) |
| `--color1/--color2` | Farbverlauf, z. B. `"#00e5ff"` |
| `--gradient` | `horizontal`, `vertical`, `radial`, `angular` |
| `--bars` | Anzahl der Balken / Frequenzbänder |
| `--height-frac` | Wie hoch die Balken maximal ausschlagen |
| `--y` | Vertikale Position (0 = oben, 1 = unten) |
| `--glow` | Glow-Stärke (0 = aus) |
| `--range` | Kleiner = Balken schlagen stärker aus |
| `--release` | Größer = Balken fallen langsamer/weicher |
| `--bg "#000000"` | Fester Hintergrund statt Transparenz |
| `--start/--duration` | Nur einen Ausschnitt rendern |

Alle Optionen zeigt dir `python3 visualizer.py --help`.

### Gut zu wissen

- Die Datei ist ProRes 4444 mit Alpha und daher groß (etwa 1–2 GB pro Minute in 1080p). Das ist für
  FCP normal und läuft flüssig.
- Falls die Ränder dunkel wirken: Clip auswählen → Informationen-Inspektor → Einstellungen →
  **Alpha-Verarbeitung: Gerade (Straight)**.
- Du kannst das Video in FCP ganz normal weiter bearbeiten (skalieren, Mischmodus „Hinzufügen“,
  Farbe korrigieren und so weiter).
