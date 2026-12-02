#!/bin/sh
# Install the native helper for the Copy Linked File extension (per user, no root needed).
set -eu
HOST=io.github.ispb88.copylinkedfile
EXT_ID=macfjdgnlmafdghdfogoceamaobpakob
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/copy-linked-file"

for cmd in wl-copy python3; do
  command -v "$cmd" >/dev/null || { echo "Missing $cmd (install wl-clipboard / python3)" >&2; exit 1; }
done

mkdir -p "$DEST"
install -m755 "$(dirname "$0")/host/copyfile-host.py" "$DEST/copyfile-host.py"

manifest() {
  cat <<JSON
{
  "name": "$HOST",
  "description": "Copy Linked File clipboard helper",
  "path": "$DEST/copyfile-host.py",
  "type": "stdio",
  "allowed_origins": ["chrome-extension://$EXT_ID/"]
}
JSON
}

found=0
for dir in google-chrome google-chrome-beta google-chrome-unstable chromium BraveSoftware/Brave-Browser vivaldi microsoft-edge; do
  base="${XDG_CONFIG_HOME:-$HOME/.config}/$dir"
  [ -d "$base" ] || continue
  mkdir -p "$base/NativeMessagingHosts"
  manifest > "$base/NativeMessagingHosts/$HOST.json"
  echo "Registered helper for $dir"
  found=1
done
[ "$found" = 1 ] || { echo "No Chromium-based browser config found in ~/.config" >&2; exit 1; }
echo "Done. Now load the extension/ folder via chrome://extensions → Developer mode → Load unpacked."
