const HOST = "io.github.ispb88.copylinkedfile";
const pending = new Map(); // downloadId -> true

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "copy-file",
    title: "Copy link contents to clipboard",
    contexts: ["link", "image", "video", "audio"],
  });
});

chrome.contextMenus.onClicked.addListener(async (info) => {
  const url = info.linkUrl || info.srcUrl;
  if (!url) return;
  try {
    const id = await chrome.downloads.download({ url, saveAs: false, conflictAction: "uniquify" });
    pending.set(id, true);
  } catch (e) {
    notifyHost({ error: `Download failed: ${e.message}` });
  }
});

chrome.downloads.onChanged.addListener(async (delta) => {
  if (!pending.has(delta.id) || !delta.state) return;
  const state = delta.state.current;
  if (state === "in_progress") return;
  pending.delete(delta.id);
  if (state === "complete") {
    const [item] = await chrome.downloads.search({ id: delta.id });
    notifyHost({ path: item.filename });
  } else {
    notifyHost({ error: "Download was interrupted" });
  }
});

function notifyHost(msg) {
  chrome.runtime.sendNativeMessage(HOST, msg, () => void chrome.runtime.lastError);
}
