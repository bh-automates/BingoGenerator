if (DATA.pwa) {
  $('installWrap').hidden = false;
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost'))
    navigator.serviceWorker.register('sw.js', {updateViaCache: 'none'}).catch(() => {});   // notice a new sw.js at once
  let deferred = null;
  const showInstall = on => { $('installBtn').hidden = !on; };
  window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); deferred = e; showInstall(true); });
  window.addEventListener('appinstalled', () => showInstall(false));
  $('installBtn').onclick = async () => { if (!deferred) return; deferred.prompt(); try { await deferred.userChoice; } catch (e) {} deferred = null; showInstall(false); };
}

