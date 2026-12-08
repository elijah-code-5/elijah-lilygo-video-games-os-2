#!/usr/bin/env bash
# Build on a Linux x86_64 PC with internet. Needs: python3, python3-venv, python3-tk, curl, xz.
set -e
cd "$(dirname "$0")"
python3 -m venv .venv && . .venv/bin/activate
pip install -q pyinstaller esptool mpremote pyserial
mkdir -p bin
[ -f bin/ffmpeg ] || curl -L https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz \
  | tar -xJ --strip-components=1 -C bin --wildcards '*/ffmpeg'
pyinstaller --noconfirm --onedir --name thmi-studio --add-data "games:games" \
  --add-binary "bin/ffmpeg:bin" --collect-all esptool --collect-all mpremote app.py
rm -rf AppDir && mkdir -p AppDir/usr/bin
cp -r dist/thmi-studio AppDir/usr/bin/
printf '#!/bin/sh\nHERE="$(dirname "$(readlink -f "$0")")"\nexec "$HERE/usr/bin/thmi-studio/thmi-studio" "$@"\n' > AppDir/AppRun
chmod +x AppDir/AppRun
printf '[Desktop Entry]\nType=Application\nName=T-HMI Studio\nExec=thmi-studio\nIcon=thmi-studio\nCategories=Development;\n' > AppDir/thmi-studio.desktop
python3 - <<'PY'
import zlib, struct
w = h = 256; raw = b"".join(b"\x00" + b"\x20\x60\xd0" * w for _ in range(h))
def ch(t, d): c = struct.pack(">I", len(d)) + t + d; return c + struct.pack(">I", zlib.crc32(t + d))
open("AppDir/thmi-studio.png", "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b""))
PY
[ -f appimagetool ] || { curl -L -o appimagetool https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage; chmod +x appimagetool; }
ARCH=x86_64 ./appimagetool --appimage-extract-and-run AppDir T-HMI-Studio-x86_64.AppImage
echo "Done: T-HMI-Studio-x86_64.AppImage"
