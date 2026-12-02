# Copy Linked File

A Chrome extension for Linux (Wayland). Right-click a link, image, video or audio element
and choose **Copy file to clipboard**: the file is downloaded, then the *file itself*
(not its URL) is put on the clipboard. Paste it into a file manager, a chat or mail
composer, an upload box, etc., just as if you had copied it in your file manager.

Chrome extensions can only put text and images on the clipboard, so a small native
helper (`host/copyfile-host.py`) does the last step with `wl-copy`, offering the file
as `text/uri-list`. You get a desktop notification when it's done or if it fails.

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
- Files are saved to your normal download folder; nothing is uploaded anywhere.
- Some apps accept only pasted text or images, not pasted files.
- X11 is not supported yet (it would need `xclip -t text/uri-list`).

## License
MIT
