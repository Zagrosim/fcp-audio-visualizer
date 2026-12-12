#!/usr/bin/env python3
"""Baut aus web/index.html eine eigenständige Datei, die ohne Claude und offline läuft
(mp4-muxer wird eingebettet). Aufruf: python3 build_standalone.py <pfad/zu/mp4-muxer.js>"""
import sys, pathlib
root = pathlib.Path(__file__).parent
html = (root / "web" / "index.html").read_text()
muxer = pathlib.Path(sys.argv[1]).read_text()
assert "</script" not in muxer.lower()
tag = '<script src="https://cdn.jsdelivr.net/npm/mp4-muxer@5.2.1/build/mp4-muxer.js"></script>'
assert html.count(tag) == 1
html = html.replace(tag, "<script>/* mp4-muxer 5.2.1, MIT License, (c) 2023 Vanilagy */\n" + muxer + "\n</script>")
(root / "Audio-Visualizer-Studio.html").write_text(html)
print("geschrieben:", root / "Audio-Visualizer-Studio.html")
