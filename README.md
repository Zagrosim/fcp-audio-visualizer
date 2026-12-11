# FCP Audio Visualizer

Zwei Wege, einen Audio-Spektrum-Visualizer für Final Cut Pro zu erzeugen:

- **`web/index.html`**: Web-App ohne Code. Song reinziehen, Look mit Reglern einstellen, live ansehen und als MP4 exportieren (schwarzer oder grüner Hintergrund). In FCP dann Füllmethode „Negativ multiplizieren“ (Screen) bzw. Keyer.
- **`visualizer.py`**: Kommandozeilen-Tool, das ProRes 4444 mit echtem Alpha-Kanal rendert (Anleitung unten).

![Styles](vorschau_styles.png)

Styles: `bars` · `mirror` · `circle` · `wave`

## Einmalige Installation (Mac, Terminal)

```bash
brew install ffmpeg python
```

```bash
pip3 install numpy pillow
```

(Falls du Homebrew noch nicht hast: https://brew.sh)

## Benutzung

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

### Erst eine Vorschau ansehen (dauert eine Sekunde)

```bash
python3 visualizer.py song.wav --style circle --preview 42
```

Damit entsteht ein PNG-Standbild bei Sekunde 42. Probier damit Farben und Größen aus, bevor du
den ganzen Song renderst.

## Beispiele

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

## Wichtige Optionen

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

## Gut zu wissen

- Die Datei ist ProRes 4444 mit Alpha und daher groß (etwa 1–2 GB pro Minute in 1080p). Das ist für
  FCP normal und läuft flüssig.
- Falls die Ränder dunkel wirken: Clip auswählen → Informationen-Inspektor → Einstellungen →
  **Alpha-Verarbeitung: Gerade (Straight)**.
- Du kannst das Video in FCP ganz normal weiter bearbeiten (skalieren, Mischmodus „Hinzufügen“,
  Farbe korrigieren und so weiter).
