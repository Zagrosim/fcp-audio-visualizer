#!/usr/bin/env python3
"""
FCP Audio Visualizer
====================
Analysiert eine Audiodatei (FFT-Spektrum) und rendert einen Audio-Visualizer
als ProRes-4444-Video MIT Alpha-Kanal (transparenter Hintergrund).
Das Video legst du in Final Cut Pro einfach über dein Material.

Styles: bars | mirror | circle | wave

Beispiele:
  python3 visualizer.py song.wav
  python3 visualizer.py song.mp3 --style circle --color1 "#00e5ff" --color2 "#ff00c8" --fps 30
  python3 visualizer.py song.m4a --preview 42      # nur ein PNG-Standbild bei 0:42
"""
import argparse
import math
import shutil
import subprocess
import sys
import time
from fractions import Fraction

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SR = 44100
FPS_ALIASES = {
    "23.976": "24000/1001", "23.98": "24000/1001",
    "29.97": "30000/1001", "59.94": "60000/1001", "47.95": "48000/1001",
}


# ----------------------------------------------------------------------------
# Hilfsfunktionen
# ----------------------------------------------------------------------------
def parse_fps(text):
    text = FPS_ALIASES.get(text.strip(), text.strip())
    return Fraction(text).limit_denominator(1001)


def parse_color(text):
    t = text.strip().lstrip("#")
    if len(t) == 3:
        t = "".join(c * 2 for c in t)
    if len(t) != 6:
        raise argparse.ArgumentTypeError(f"Ungültige Farbe: {text} (Format: #RRGGBB)")
    return tuple(int(t[i:i + 2], 16) for i in (0, 2, 4))


def need_ffmpeg():
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg wurde nicht gefunden. Auf dem Mac installieren mit:  brew install ffmpeg")


def load_audio(path):
    """Dekodiert jede Audio-/Videodatei per ffmpeg zu Mono float32 @ 44.1 kHz."""
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    res = subprocess.run(cmd, capture_output=True)
    if res.returncode != 0:
        sys.exit(f"Audio konnte nicht gelesen werden:\n{res.stderr.decode(errors='replace')}")
    samples = np.frombuffer(res.stdout, dtype=np.float32)
    if samples.size == 0:
        sys.exit("Die Datei enthält keine Audiodaten.")
    return samples


# ----------------------------------------------------------------------------
# Analyse
# ----------------------------------------------------------------------------
def band_matrix(n_bands, fmin, fmax, fft_size):
    """Gewichtsmatrix: FFT-Bins -> logarithmisch verteilte Frequenzbänder."""
    freqs = np.fft.rfftfreq(fft_size, 1.0 / SR)
    edges = np.geomspace(fmin, fmax, n_bands + 1)
    df = freqs[1]
    w = np.zeros((len(freqs), n_bands), np.float32)
    for b in range(n_bands):
        lo, hi = edges[b], edges[b + 1]
        mask = (freqs >= lo) & (freqs < hi)
        if mask.any():
            w[mask, b] = 1.0 / mask.sum()
        else:  # Band schmaler als ein Bin -> linear interpolieren
            pos = math.sqrt(lo * hi) / df
            k = int(pos)
            f = pos - k
            w[k, b] += 1 - f
            w[k + 1, b] += f
    centers = np.sqrt(edges[:-1] * edges[1:])
    return w, centers


def analyze(samples, fps, n_frames, a):
    """Liefert pro Videoframe geglättete Pegel (0..1) und Peak-Werte pro Band."""
    fft = a.fft_size
    win = np.hanning(fft).astype(np.float32)
    weights, centers = band_matrix(a.bars, a.fmin, a.fmax, fft)
    pad = np.concatenate([np.zeros(fft // 2, np.float32), samples, np.zeros(fft, np.float32)])
    offs = np.arange(fft)
    fpsf = float(fps)

    db = np.empty((n_frames, a.bars), np.float32)
    for s in range(0, n_frames, 256):
        e = min(s + 256, n_frames)
        centers_s = np.round(np.arange(s, e) / fpsf * SR).astype(np.int64)
        centers_s = np.clip(centers_s, 0, len(samples))
        block = pad[centers_s[:, None] + offs[None, :]] * win
        spec = np.fft.rfft(block, axis=1)
        power = (spec.real ** 2 + spec.imag ** 2).astype(np.float32)
        db[s:e] = 10.0 * np.log10(power @ weights + 1e-12)

    # Höhen ausgleichen (Musik hat oben weniger Energie): +tilt dB pro Oktave ab 1 kHz
    db += a.tilt * np.log2(centers / 1000.0)[None, :].astype(np.float32)

    ref = np.percentile(db, 99.5)
    level = np.clip((db - (ref - a.range)) / a.range, 0.0, 1.0) ** a.gamma

    # leichte Glättung zwischen benachbarten Bändern
    if a.bars >= 8:
        p = np.pad(level, ((0, 0), (1, 1)), mode="edge")
        level = 0.25 * p[:, :-2] + 0.5 * p[:, 1:-1] + 0.25 * p[:, 2:]

    # zeitliche Glättung: schneller Anstieg, langsames Abfallen
    k_up = 1.0 if a.attack <= 0 else 1 - math.exp(-1000.0 / (fpsf * a.attack))
    k_dn = 1.0 if a.release <= 0 else 1 - math.exp(-1000.0 / (fpsf * a.release))
    fall = 1.0 / (fpsf * a.peak_fall)
    hold_frames = int(round(0.25 * fpsf))
    out = np.empty_like(level)
    peaks = np.empty_like(level)
    cur = np.zeros(a.bars, np.float32)
    pk = np.zeros(a.bars, np.float32)
    hold = np.zeros(a.bars, np.int32)
    for i in range(n_frames):
        x = level[i]
        cur = np.where(x > cur, cur + (x - cur) * k_up, cur + (x - cur) * k_dn)
        up = cur >= pk
        pk = np.where(up, cur, np.where(hold > 0, pk, np.maximum(pk - fall, cur)))
        hold = np.where(up, hold_frames, np.maximum(hold - 1, 0))
        out[i] = cur
        peaks[i] = pk
    return out, peaks


# ----------------------------------------------------------------------------
# Rendering
# ----------------------------------------------------------------------------
class Renderer:
    def __init__(self, a, samples, fps):
        self.a = a
        self.W, self.H, self.S = a.width, a.height, a.supersample
        self.samples = samples
        self.fps = float(fps)
        self.wave_gain = 1.0 / max(np.percentile(np.abs(samples), 99.9), 1e-4)
        self.y = a.y if a.y is not None else {"bars": 0.85}.get(a.style, 0.5)

        # Farbverlauf einmal vorberechnen
        gdir = a.gradient
        if gdir == "auto":
            gdir = {"circle": "angular", "bars": "horizontal"}.get(a.style, "horizontal")
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        cx, cy = self.W / 2, self.H * self.y
        if gdir == "horizontal":
            t = xx / max(self.W - 1, 1)
        elif gdir == "vertical":
            t = 1 - yy / max(self.H - 1, 1)
        elif gdir == "radial":
            r = np.hypot(xx - cx, yy - cy)
            t = r / r.max()
        else:  # angular, symmetrisch (oben = color1, unten = color2)
            ang = np.abs(np.arctan2(xx - cx, -(yy - cy)))
            t = ang / math.pi
        t = t[..., None]
        c1 = np.array(a.color1, np.float32)
        c2 = np.array(a.color2 or a.color1, np.float32)
        self.rgb = (c1 * (1 - t) + c2 * t).astype(np.uint8)

        self.out = np.empty((self.H, self.W, 4), np.uint8)
        self.out[..., :3] = self.rgb
        self.bg = None
        if a.bg is not None:
            self.bg = np.array(a.bg, np.float32)

    # --- Formen ins Masken-Bild zeichnen ------------------------------------
    def _bar_geometry(self, n):
        S = self.S
        total = self.W * S * self.a.span
        x0 = (self.W * S - total) / 2
        slot = total / n
        bw = max(slot * (1 - self.a.gap), 1)
        return x0, slot, bw

    def draw_bars(self, d, lv, pk, frame):
        S, a = self.S, self.a
        n = len(lv)
        x0, slot, bw = self._bar_geometry(n)
        base = self.H * S * self.y
        maxh = self.H * S * a.height_frac
        minh = 2 * S
        for i in range(n):
            x = x0 + i * slot + (slot - bw) / 2
            h = max(lv[i] * maxh, minh)
            r = min(bw / 2 * a.round, h / 2)
            d.rounded_rectangle([x, base - h, x + bw, base], radius=r, fill=255)
            if a.peaks:
                ph = max(bw * 0.35, 2 * S)
                py = base - max(pk[i] * maxh, minh) - ph * 1.6
                d.rounded_rectangle([x, py - ph, x + bw, py], radius=min(bw, ph) / 2 * a.round, fill=255)

    def draw_mirror(self, d, lv, pk, frame):
        S, a = self.S, self.a
        n = len(lv)
        x0, slot, bw = self._bar_geometry(n)
        c = self.H * S * self.y
        maxh = self.H * S * a.height_frac
        minh = 2 * S
        for i in range(n):
            x = x0 + i * slot + (slot - bw) / 2
            h = max(lv[i] * maxh, minh)
            r = min(bw / 2 * a.round, h / 2)
            d.rounded_rectangle([x, c - h / 2, x + bw, c + h / 2], radius=r, fill=255)

    def draw_circle(self, d, lv, pk, frame):
        S, a = self.S, self.a
        vals = np.concatenate([lv, lv[::-1]])  # symmetrisch links/rechts
        m = len(vals)
        cx, cy = self.W * S / 2, self.H * S * self.y
        R = min(self.W, self.H) * S * a.radius
        maxlen = min(self.W, self.H) * S * a.height_frac
        thick = 2 * math.pi * R / m * (1 - a.gap)
        for i in range(m):
            ang = -math.pi / 2 + (i + 0.5) / m * 2 * math.pi
            ux, uy = math.cos(ang), math.sin(ang)
            vx, vy = -uy * thick / 2, ux * thick / 2
            r0, r1 = R, R + max(vals[i] * maxlen, 2 * S)
            pts = [(cx + ux * r0 + vx, cy + uy * r0 + vy), (cx + ux * r1 + vx, cy + uy * r1 + vy),
                   (cx + ux * r1 - vx, cy + uy * r1 - vy), (cx + ux * r0 - vx, cy + uy * r0 - vy)]
            d.polygon(pts, fill=255)
        if a.ring:
            w = max(int(2 * S), 1)
            d.ellipse([cx - R + w * 2, cy - R + w * 2, cx + R - w * 2, cy + R - w * 2], outline=255, width=w)

    def draw_wave(self, d, lv, pk, frame):
        S, a = self.S, self.a
        n_pts = 400
        win = int(SR * a.wave_ms / 1000)
        c = int(round(frame / self.fps * SR))
        seg = self.samples[max(c - win // 2, 0): c + win // 2]
        if seg.size < win:
            seg = np.pad(seg, (0, win - seg.size))
        idx = np.linspace(0, win - 1, n_pts).astype(int)
        ys = np.clip(seg[idx] * self.wave_gain, -1, 1)
        ys *= np.hanning(n_pts) ** 0.5  # Enden sanft auf die Mittellinie ziehen
        total = self.W * S * a.span
        x0 = (self.W * S - total) / 2
        base = self.H * S * self.y
        amp = self.H * S * a.height_frac / 2
        pts = [(x0 + total * j / (n_pts - 1), base - ys[j] * amp) for j in range(n_pts)]
        d.line(pts, fill=255, width=max(int(a.line_width * S), 1), joint="curve")

    # --- Frame zusammensetzen ------------------------------------------------
    def frame(self, i, lv, pk):
        a, S = self.a, self.S
        mask = Image.new("L", (self.W * S, self.H * S), 0)
        getattr(self, "draw_" + a.style)(ImageDraw.Draw(mask), lv, pk, i)
        if S > 1:
            mask = mask.reduce(S)  # Supersampling -> Antialiasing
        alpha = np.asarray(mask, dtype=np.uint8)

        if a.glow > 0:
            q = 4
            small = mask.reduce(q).filter(ImageFilter.GaussianBlur(a.glow_radius / q))
            g = np.asarray(small.resize((self.W, self.H), Image.BILINEAR), np.float32) * a.glow
            af = alpha.astype(np.float32)
            alpha = (255 - (255 - af) * (255 - np.clip(g, 0, 255)) / 255).astype(np.uint8)

        if a.opacity < 1:
            alpha = (alpha.astype(np.float32) * a.opacity).astype(np.uint8)

        if self.bg is None:
            self.out[..., 3] = alpha
            return self.out
        af = (alpha.astype(np.float32) / 255)[..., None]
        rgb = self.rgb.astype(np.float32) * af + self.bg * (1 - af)
        return rgb.astype(np.uint8)


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def build_parser():
    p = argparse.ArgumentParser(
        description="Audio-Spektrum-Visualizer -> ProRes 4444 mit Alpha für Final Cut Pro",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    p.add_argument("audio", help="Audiodatei (wav, mp3, m4a, aiff, ... oder ein Video)")
    p.add_argument("-o", "--output", help="Ausgabedatei (.mov). Standard: <audio>_visualizer.mov")

    g = p.add_argument_group("Video")
    g.add_argument("--width", type=int, default=1920)
    g.add_argument("--height", type=int, default=1080)
    g.add_argument("--fps", type=parse_fps, default=parse_fps("25"),
                   help="Muss zur FCP-Projekt-Framerate passen: 23.976, 24, 25, 29.97, 30, 50, 59.94, 60")
    g.add_argument("--bg", type=parse_color, default=None,
                   help="Hintergrundfarbe statt Transparenz (dann ProRes 422 HQ ohne Alpha)")
    g.add_argument("--with-audio", action="store_true", help="Audio mit ins .mov packen (erleichtert das Synchronisieren)")
    g.add_argument("--start", type=float, default=0.0, help="Startzeit in Sekunden (zum Testen)")
    g.add_argument("--duration", type=float, default=None, help="Länge in Sekunden (Standard: ganze Datei)")
    g.add_argument("--preview", type=float, default=None, metavar="SEK",
                   help="Nur ein PNG-Standbild bei dieser Sekunde erzeugen (schnell zum Ausprobieren)")

    g = p.add_argument_group("Look")
    g.add_argument("--style", choices=["bars", "mirror", "circle", "wave"], default="bars")
    g.add_argument("--color1", type=parse_color, default=parse_color("#00e5ff"))
    g.add_argument("--color2", type=parse_color, default=parse_color("#ff2bd6"), help="zweite Farbe für den Verlauf")
    g.add_argument("--gradient", choices=["auto", "horizontal", "vertical", "radial", "angular"], default="auto")
    g.add_argument("--bars", type=int, default=64, help="Anzahl Frequenzbänder/Balken")
    g.add_argument("--gap", type=float, default=0.3, help="Lücke zwischen Balken (0..0.9)")
    g.add_argument("--round", type=float, default=1.0, help="Abrundung der Balken (0 = eckig, 1 = rund)")
    g.add_argument("--span", type=float, default=0.8, help="genutzte Bildbreite (0..1)")
    g.add_argument("--height-frac", type=float, default=0.35, help="maximale Ausschlaghöhe relativ zur Bildhöhe")
    g.add_argument("--y", type=float, default=None, help="vertikale Position (0 = oben, 1 = unten)")
    g.add_argument("--radius", type=float, default=0.18, help="circle: Innenradius relativ zur Bildhöhe")
    g.add_argument("--ring", action="store_true", help="circle: Ring am Innenradius zeichnen")
    g.add_argument("--peaks", action=argparse.BooleanOptionalAction, default=True, help="bars: fallende Peak-Kappen")
    g.add_argument("--line-width", type=float, default=4, help="wave: Linienstärke in px")
    g.add_argument("--wave-ms", type=float, default=40, help="wave: gezeigtes Zeitfenster in ms")
    g.add_argument("--glow", type=float, default=1.2, help="Glow-Stärke (0 = aus)")
    g.add_argument("--glow-radius", type=float, default=18)
    g.add_argument("--opacity", type=float, default=1.0)
    g.add_argument("--supersample", type=int, default=2, help="Antialiasing-Faktor (1 = schneller, 3 = glatter)")

    g = p.add_argument_group("Analyse / Reaktion")
    g.add_argument("--fmin", type=float, default=35, help="tiefste Frequenz (Hz)")
    g.add_argument("--fmax", type=float, default=16000, help="höchste Frequenz (Hz)")
    g.add_argument("--fft-size", type=int, default=4096)
    g.add_argument("--range", type=float, default=50, help="Dynamikbereich in dB (kleiner = mehr Ausschlag)")
    g.add_argument("--gamma", type=float, default=1.6, help=">1 = mehr Kontrast/Punch, <1 = weicher")
    g.add_argument("--tilt", type=float, default=3.0, help="Höhenanhebung in dB/Oktave")
    g.add_argument("--attack", type=float, default=20, help="Anstiegszeit in ms")
    g.add_argument("--release", type=float, default=180, help="Abfallzeit in ms")
    g.add_argument("--peak-fall", type=float, default=1.2, help="Sekunden, bis eine Peak-Kappe ganz gefallen ist")
    return p


def main():
    a = build_parser().parse_args()
    need_ffmpeg()
    fps = a.fps

    print(f"Lade Audio: {a.audio}", file=sys.stderr)
    samples = load_audio(a.audio)
    total_sec = samples.size / SR
    n_total = int(math.ceil(total_sec * fps))
    print(f"Dauer {total_sec:.2f}s  ->  {n_total} Frames @ {float(fps):.3f} fps", file=sys.stderr)

    print("Analysiere Spektrum ...", file=sys.stderr)
    levels, peaks = analyze(samples, fps, n_total, a)
    r = Renderer(a, samples, fps)

    if a.preview is not None:
        i = min(int(round(a.preview * fps)), n_total - 1)
        img = r.frame(i, levels[i], peaks[i])
        out = a.output or f"{a.audio.rsplit('.', 1)[0]}_preview_{a.style}.png"
        Image.fromarray(img).save(out)
        print(f"Vorschau gespeichert: {out}", file=sys.stderr)
        return

    f0 = int(round(a.start * fps))
    f1 = n_total if a.duration is None else min(n_total, f0 + int(round(a.duration * fps)))
    out = a.output or f"{a.audio.rsplit('.', 1)[0]}_visualizer_{a.style}.mov"

    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24" if a.bg is not None else "rgba",
           "-s", f"{a.width}x{a.height}", "-r", f"{fps.numerator}/{fps.denominator}", "-i", "-"]
    if a.with_audio:
        cmd += ["-ss", f"{f0 / fps:.6f}", "-i", a.audio, "-map", "0:v", "-map", "1:a",
                "-c:a", "pcm_s16le", "-shortest"]
    if a.bg is None:
        cmd += ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16"]
    else:
        cmd += ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le"]
    cmd += ["-vendor", "apl0", "-movflags", "+write_colr", "-color_primaries", "bt709",
            "-color_trc", "bt709", "-colorspace", "bt709", out]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    n = f1 - f0
    try:
        for k, i in enumerate(range(f0, f1)):
            proc.stdin.write(r.frame(i, levels[i], peaks[i]).tobytes())
            if k % 25 == 0 or k == n - 1:
                el = time.time() - t0
                speed = (k + 1) / el if el > 0 else 0
                eta = (n - k - 1) / speed if speed > 0 else 0
                print(f"\rRendere {k + 1}/{n}  ({100 * (k + 1) / n:5.1f}%)  {speed:5.1f} fps  "
                      f"Rest ~{eta:4.0f}s", end="", file=sys.stderr)
        proc.stdin.close()
    except (BrokenPipeError, KeyboardInterrupt):
        proc.kill()
        sys.exit("\nAbgebrochen.")
    if proc.wait() != 0:
        sys.exit("\nffmpeg ist beim Kodieren fehlgeschlagen.")
    print(f"\nFertig: {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
