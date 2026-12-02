const HOST = "io.github.ispb88.copylinkedfile";
const CHUNK = 8 * 1024 * 1024; // bytes per native message (base64 keeps it under Chrome's limit)

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({
      id: "copy-file",
      title: "Copy file to clipboard",
      contexts: ["link", "image", "video", "audio"],
    });
  });
});

chrome.contextMenus.onClicked.addListener((info) => {
  const url = info.linkUrl || info.srcUrl;
  if (url) copyFile(url);
});

async function copyFile(url) {
  const port = chrome.runtime.connectNative(HOST);
  port.onDisconnect.addListener(() => void chrome.runtime.lastError);
  try {
    const res = await fetch(url, { credentials: "include" });
    if (!res.ok) throw new Error(`HTTP ${res.status} ${res.statusText}`);
    const buf = new Uint8Array(await res.arrayBuffer());
    const name = fileName(res, url);
    const mime = (res.headers.get("content-type") || "").split(";")[0].trim();
    port.postMessage({ type: "start", name, mime, size: buf.length });
    for (let i = 0; i < buf.length; i += CHUNK) {
      port.postMessage({ type: "chunk", data: toBase64(buf.subarray(i, i + CHUNK)) });
    }
    port.postMessage({ type: "end" });
  } catch (e) {
    port.postMessage({ type: "error", error: `${e.message} (${url})` });
  }
}

function fileName(res, url) {
  const cd = res.headers.get("content-disposition") || "";
  let m = cd.match(/filename\*\s*=\s*[^']*''([^;]+)/i);
  if (m) return decode(m[1]);
  m = cd.match(/filename\s*=\s*"([^"]+)"/i) || cd.match(/filename\s*=\s*([^;]+)/i);
  if (m) return decode(m[1]);
  try {
    const last = new URL(res.url || url).pathname.split("/").filter(Boolean).pop();
    if (last) return decode(last);
  } catch {}
  return "download";
}

// Many servers percent-encode the name even in plain filename="…" (Chrome's own
// downloader decodes it too), so always try to decode; keep it as-is if invalid.
function decode(name) {
  name = name.trim().replace(/^"|"$/g, "");
  try { return decodeURIComponent(name); } catch { return name; }
}

function toBase64(bytes) {
  let s = "";
  for (let i = 0; i < bytes.length; i += 0x8000) {
    s += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  }
  return btoa(s);
}
