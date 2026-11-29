// Full screen on a laptop: Esc closes the top pop-up first and only leaves full screen when nothing
// is open. (Chrome/Edge hand Esc to the page via Keyboard Lock; here full screen is faked, since
// headless Chrome can't enter it.) Plus the ` / ~ key that steps through the tabs.
async function test(t) {
  await setup();
  let exits = 0;
  Object.defineProperty(document, 'fullscreenElement', {configurable: true, get: () => $('stage')});
  document.exitFullscreen = () => { exits++; return Promise.resolve(); };
  const esc = () => document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true, cancelable: true}));
  for (const [name, open, isOpen] of [
    ['Controls', () => $('sCtl').click(), () => !$('sDrawer').hidden],
    ['Game Setup', () => key('e'), () => !$('info').hidden],
    ['the shortcuts list', () => key('?'), () => !$('help').hidden],
    ['Clear the Boards?', () => { $('sNext').click(); key('q'); }, () => !$('clearAsk').hidden],
    ['the big QR code', () => key('r'), () => !$('qrBig').hidden]]) {
    open(); await wait(30);
    const was = isOpen(); esc(); await wait(30);
    t.ok('in full screen, Esc closes ' + name + ' and stays in full screen', was && !isOpen() && exits === 0, [was, isOpen(), exits].join());
  }
  key('e'); await wait(20); key('?'); await wait(20); esc(); await wait(20);
  t.ok('two layers: Esc closes only the top one', $('help').hidden && !$('info').hidden && exits === 0);
  esc(); await wait(20);
  t.ok('then the next', $('info').hidden && exits === 0);
  esc(); await wait(20);
  t.ok('with nothing open, Esc leaves full screen', exits === 1, exits);
  delete document.fullscreenElement;
  // ` and ~ step through the tabs: Master, Called, Cards, Winners, hidden, Master...
  const state = () => $('sStatus').hidden ? 'hidden' : ['sViewBoard', 'sViewCalled', 'sViewCards', 'sViewWins'].find(id => $(id).getAttribute('aria-pressed') === 'true');
  key('1'); const seq = [state()];
  for (let i = 0; i < 5; i++) { key(i % 2 ? '~' : '`'); await wait(20); seq.push(state()); }
  t.ok('` and ~ cycle Master, Called, Cards, Winners, hidden, Master', seq.join() === 'sViewBoard,sViewCalled,sViewCards,sViewWins,hidden,sViewBoard', seq.join());
  key('e'); await wait(20); const before = state(); key('`'); await wait(20);
  t.ok('` waits while Game Setup is open, like the tab keys', state() === before);
  key('e');
  // the ? list: groups in order, Z wording, ` row under Tabs
  const groups = [...document.querySelectorAll('#help .kgrp th')].map(th => th.textContent);
  t.ok('groups: Game and Menus, Screen, Calling, Tabs', groups.join('|') === 'Game and Menus|Screen|Calling|Tabs', groups.join('|'));
  const rows = [...document.querySelectorAll('#help tr')].map(r => r.textContent);
  t.ok('Z row says to hold the button 3s to clear all', rows.some(r => /^Z\s*Undo the last call \(hold button 3s to clear all\)$/.test(r.trim())));
  const ti = rows.findIndex(r => r.trim() === 'Tabs'), bi = rows.findIndex(r => /` or ~/.test(r));
  t.ok('` or ~ is listed under Tabs', ti > 0 && bi > ti, bi + ' > ' + ti);
}
