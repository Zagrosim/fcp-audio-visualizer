#!/usr/bin/env bash
# Baut den Windows-Installer. Braucht makensis (NSIS 3), z. B. "apt-get install nsis" oder "brew install makensis".
# Vorher im Hauptordner die eigenständige HTML-Datei bauen: python3 build_standalone.py <mp4-muxer.js>
set -euo pipefail
cd "$(dirname "$0")"
VERSION="${VERSION:-2.1.0}"
mkdir -p build
cp ../Audio-Visualizer-Studio.html build/app.html
[ -f app.ico ] || python3 make_icon.py
makensis -V2 -DVERSION="$VERSION" launcher.nsi
makensis -V2 -DVERSION="$VERSION" installer.nsi
rm -rf build
ls -l AudioVisualizerStudio-Setup.exe
