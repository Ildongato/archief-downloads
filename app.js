'use strict';
// No download is shown until an explicitly published release is present.
function safeDownload(item, extension) {
  if (!item || item.ready !== true || !/^\d+\.\d+\.\d+$/.test(item.version || '')) return null;
  try {
    const url = new URL(item.url);
    if (url.protocol !== 'https:' || url.hostname !== 'github.com' || url.search || url.hash ||
        !url.pathname.startsWith('/Ildongato/archief-downloads/releases/download/v' + item.version + '/') ||
        !url.pathname.endsWith(extension)) return null;
    return url.href;
  } catch { return null; }
}
async function loadDownloads() {
  try {
    const response = await fetch('downloads.json', {cache:'no-store'});
    if (!response.ok) return;
    const data = await response.json();
    for (const [platform, extension, label] of [['mac','.dmg','Download voor Mac'],['windows','.exe','Download voor Windows']]) {
      const url = safeDownload(data[platform], extension);
      if (!url) continue;
      const link = document.createElement('a');
      link.className = 'download-link'; link.href = url;
      link.textContent = label + ' · ' + data[platform].version;
      document.getElementById(platform+'-download').replaceChildren(link);
    }
  } catch { /* Honest static availability remains visible offline. */ }
}
if (typeof document !== 'undefined') loadDownloads();
if (typeof module !== 'undefined') module.exports = {safeDownload};
