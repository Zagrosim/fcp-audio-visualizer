#!/usr/bin/env python3
"""Baut aus web/index.html eine eigenständige Datei, die ohne Claude und offline läuft
(mp4-muxer und webm-muxer werden eingebettet).
Aufruf: python3 build_standalone.py <pfad/zu/mp4-muxer.js> <pfad/zu/webm-muxer.js>"""
import sys, pathlib, base64
root = pathlib.Path(__file__).parent
html = (root / "web" / "index.html").read_text()
for name, ver, arg in (("mp4-muxer", "5.2.1", 1), ("webm-muxer", "5.0.3", 2)):
    code = pathlib.Path(sys.argv[arg]).read_text()
    assert "</script" not in code.lower()
    tag = f'<script src="https://cdn.jsdelivr.net/npm/{name}@{ver}/build/{name}.js"></script>'
    assert html.count(tag) == 1
    html = html.replace(tag, f"<script>/* {name} {ver}, MIT License, (c) Vanilagy */\n{code}\n</script>")
icon = root / "windows" / "icon-64.png"   # App-Symbol für Browser-Tab und Fenster
if icon.exists():
    href = "data:image/png;base64," + base64.b64encode(icon.read_bytes()).decode()
    html = html.replace("</title>", '</title>\n<link rel="icon" href="' + href + '">', 1)
(root / "Audio-Visualizer-Studio.html").write_text(html)
print("geschrieben:", root / "Audio-Visualizer-Studio.html")
