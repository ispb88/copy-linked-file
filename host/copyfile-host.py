#!/usr/bin/env python3
"""Chrome native messaging host for Copy Linked File.

Receives a file from the extension in base64 chunks, saves it under
~/.cache/copy-linked-file/, and puts it on the Wayland clipboard:
images as image data (pastes into chats, docs, editors), everything
else as a file reference (text/uri-list, pastes as a file in file
managers and upload boxes).
"""
import base64, json, mimetypes, os, shutil, struct, subprocess, sys, tempfile, time
from pathlib import Path

CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "copy-linked-file"
KEEP_SECONDS = 2 * 24 * 3600

def read_msg():
    raw = sys.stdin.buffer.read(4)
    if len(raw) < 4:
        return None
    return json.loads(sys.stdin.buffer.read(struct.unpack("=I", raw)[0]))

def notify(summary, body="", urgency="normal"):
    subprocess.run(["notify-send", "-a", "Copy Linked File", "-u", urgency, summary, body],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def clean_cache():
    cutoff = time.time() - KEEP_SECONDS
    for d in CACHE.glob("*"):
        try:
            if d.stat().st_mtime < cutoff:
                shutil.rmtree(d) if d.is_dir() else d.unlink()
        except OSError:
            pass

def safe_name(name):
    name = name.replace("/", "_").replace("\0", "").strip().lstrip(".")
    return name[:200] or "download"

def wl_copy(mime, data):
    # start_new_session so the wl-copy daemon outlives this host process.
    subprocess.run(["wl-copy", "-t", mime], input=data, start_new_session=True, check=True)

def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    clean_cache()
    out = path = mime = None
    while (msg := read_msg()) is not None:
        kind = msg.get("type")
        if kind == "error":
            notify("Copy file failed", msg.get("error", ""), "critical")
            return
        if kind == "start":
            path = Path(tempfile.mkdtemp(dir=CACHE)) / safe_name(msg.get("name", ""))
            mime = msg.get("mime") or ""
            out = open(path, "wb")
        elif kind == "chunk" and out:
            out.write(base64.b64decode(msg["data"]))
        elif kind == "end" and out:
            out.close()
            guessed = mimetypes.guess_type(path.name)[0]
            if not mime.startswith("image/") and guessed and guessed.startswith("image/"):
                mime = guessed
            try:
                if mime.startswith("image/") and mime != "image/svg+xml":
                    wl_copy(mime, path.read_bytes())
                else:
                    wl_copy("text/uri-list", (path.as_uri() + "\r\n").encode())
            except (OSError, subprocess.CalledProcessError) as e:
                notify("Copy file failed", str(e), "critical")
                return
            notify("File copied", path.name)
            return

try:
    main()
except Exception as e:  # never die silently
    notify("Copy file failed", repr(e), "critical")
