#!/usr/bin/env python3
"""Chrome native messaging host: put a downloaded file on the Wayland clipboard."""
import json, os, struct, subprocess, sys
from pathlib import Path

def reply(obj):
    data = json.dumps(obj).encode()
    sys.stdout.buffer.write(struct.pack("=I", len(data)) + data)
    sys.stdout.buffer.flush()

def notify(summary, body="", urgency="normal"):
    subprocess.run(["notify-send", "-a", "Copy Linked File", "-u", urgency, summary, body],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

raw = sys.stdin.buffer.read(4)
msg = json.loads(sys.stdin.buffer.read(struct.unpack("=I", raw)[0])) if len(raw) == 4 else {}

if "error" in msg:
    notify("Copy file failed", msg["error"], "critical")
    reply({"ok": False})
    sys.exit(0)

path = Path(msg.get("path", ""))
if not path.is_absolute() or not path.is_file():
    notify("Copy file failed", f"Not a file: {path}", "critical")
    reply({"ok": False})
    sys.exit(0)

# text/uri-list is what Dolphin, Chrome and other apps read as "copied file".
# start_new_session so the wl-copy daemon outlives this host process.
subprocess.run(["wl-copy", "-t", "text/uri-list"], input=(path.as_uri() + "\r\n").encode(),
               start_new_session=True, check=False)
notify("File copied", path.name)
reply({"ok": True})
