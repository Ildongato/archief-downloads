'use strict';
// No download is shown until an explicitly published release is present.
function safeDownload(item, extension) {
  if (!item || item.ready !== true || !/^\d+\.\d+\.\d+$/.test(item.version || '')) return null;
  if (item.channel && item.channel !== 'test') return null;
  const tag = item.tag || 'v' + item.version;
  if (item.channel === 'test' ? !new RegExp('^v' + item.version.replaceAll('.', '\\.') + '-test\\.[1-9]\\d*$').test(tag) : tag !== 'v' + item.version) return null;
  try {
    const url = new URL(item.url);
    if (url.protocol !== 'https:' || url.hostname !== 'github.com' || url.search || url.hash ||
        !url.pathname.startsWith('/Ildongato/archief-downloads/releases/download/' + tag + '/') ||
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
      if (!url) {
        const status = document.createElement('p');
        status.className = 'availability'; status.textContent = 'Publieke download in voorbereiding';
        document.getElementById(platform+'-download').replaceChildren(status);
        continue;
      }
      const link = document.createElement('a');
      link.className = 'download-link'; link.href = url;
      if (document.getElementById(platform+'-status')) link.setAttribute('aria-describedby', platform+'-status');
      link.textContent = (data[platform].channel === 'test' ? 'Download ' + (platform === 'windows' ? 'Windows' : 'Mac') + '-testversie' : label);
      document.getElementById(platform+'-download').replaceChildren(link);
      const status = document.getElementById(platform+'-status');
      if (status) {
        const item = data[platform], version = document.createElement('strong');
        version.textContent = (item.channel === 'test' ? 'Testversie ' : 'Versie ') + item.version;
        const size = Number.isSafeInteger(item.size) && item.size > 0 ? ' · ' + Math.round(item.size / 1e6) + ' MB.' : '.';
        const warning = platform === 'mac'
          ? ' Nog niet met Developer ID ondertekend of door Apple genotariseerd. macOS kan de eerste opening blokkeren.'
          : ' Nog niet ondertekend: Windows kan een beveiligingswaarschuwing tonen.';
        status.replaceChildren(version, document.createTextNode(size + (item.channel === 'test' ? warning + ' Er kunnen nog fouten voorkomen. Test bij voorkeur met een apart archief.' : '')));
      }
      const details = document.getElementById(platform+'-details');
      if (details) {
        let release = details.querySelector('[data-release-link]');
        if (!release) { release = document.createElement('a'); release.dataset.releaseLink = ''; details.append(document.createTextNode(' '), release); }
        release.href = 'https://github.com/Ildongato/archief-downloads/releases/tag/' + (data[platform].tag || 'v' + data[platform].version);
        release.textContent = 'Versie-informatie en licenties';
      }

    }
  } catch { /* Honest static availability remains visible offline. */ }
}
if (typeof document !== 'undefined') loadDownloads();
if (typeof module !== 'undefined') module.exports = {safeDownload};
