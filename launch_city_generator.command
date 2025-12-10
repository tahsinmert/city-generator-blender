#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ADDON_FILE="$SCRIPT_DIR/city_generator.py"

BLENDER_APP="/Applications/Blender.app"

if [ ! -d "$BLENDER_APP" ]; then
    BLENDER_APP=$(mdfind "kMDItemCFBundleIdentifier == 'org.blenderfoundation.blender'" | head -1)
fi

if [ -z "$BLENDER_APP" ] || [ ! -d "$BLENDER_APP" ]; then
    osascript -e 'display alert "Blender Not Found" message "Please install Blender or check the path in this script." as critical'
    exit 1
fi

BLENDER_BIN="$BLENDER_APP/Contents/MacOS/Blender"

echo "=========================================="
echo "Procedural City Generator Launcher"
echo "=========================================="
echo "Blender: $BLENDER_APP"
echo "Add-on: $ADDON_FILE"
echo "=========================================="
echo ""
echo "Starting Blender..."

"$BLENDER_BIN" --python "$ADDON_FILE"

