# Copy Linked File

A Chrome extension for Linux (Wayland). Right-click a link, image, video or audio element
and choose **Copy file to clipboard**: the file is fetched in the background (no
download pop-up, nothing added to your Downloads folder) and put on the clipboard.

- **Images** are copied as image data, so they paste into chats, documents and editors.
- **Other files** are copied as a file reference (`text/uri-list`), so they paste as a
  file into file managers and upload boxes, just as if you had copied them there.

Chrome extensions can only put text and images on the clipboard, so a small native
helper (`host/copyfile-host.py`) saves the file under `~/.cache/copy-linked-file/`
(cleared after 2 days) and sets the clipboard with `wl-copy`. You get a desktop
notification when it's done or if it fails.

## Requirements
- Linux with a Wayland session
- `wl-clipboard`, `python3`, and optionally `notify-send` (libnotify) for notifications
- Chrome, Chromium, Brave, Vivaldi or Edge

## Install
```sh
git clone https://github.com/ispb88/copy-linked-file
cd copy-linked-file
./install.sh
```
Then open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and
choose the `extension/` folder. The extension has a fixed ID
(`macfjdgnlmafdghdfogoceamaobpakob`) so the helper recognises it.

## Uninstall
Remove the extension in `chrome://extensions`, then run `./uninstall.sh`.

## Notes
- The extension fetches the file with your browser cookies, so links on sites you're
  logged in to usually work; a few sites that block such requests won't.
- Nothing is uploaded anywhere.
- Some apps accept only pasted text or images, not pasted files.
- X11 is not supported yet (it would need `xclip -t text/uri-list`).

## License
MIT
