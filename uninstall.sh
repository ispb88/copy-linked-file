#!/bin/sh
set -eu
HOST=io.github.ispb88.copylinkedfile
rm -f "${XDG_CONFIG_HOME:-$HOME/.config}"/*/NativeMessagingHosts/$HOST.json \
      "${XDG_CONFIG_HOME:-$HOME/.config}"/BraveSoftware/Brave-Browser/NativeMessagingHosts/$HOST.json
rm -rf "${XDG_DATA_HOME:-$HOME/.local/share}/copy-linked-file"
echo "Helper removed. Remove the extension itself in chrome://extensions."
