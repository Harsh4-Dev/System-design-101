#!/usr/bin/env bash
# art/run.sh <out folder> [extra ink.py arguments]: renders with whichever Blender is installed (Store version included)
here="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; out="$1"; shift
B="$LOCALAPPDATA/Microsoft/WindowsApps/blender-launcher.exe"; [ -f "$B" ] || B="$(command -v blender)"
"$B" -b --factory-startup --python "$here/ink.py" -- --out "$out" "$@"
