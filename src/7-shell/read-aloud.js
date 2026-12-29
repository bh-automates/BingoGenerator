// Saved under a new key so everyone starts on Device Default again (speed and pause carry over).
const oldVs = Object.assign({}, store.get('voiceV1'), store.get('voiceV2'));
const vs = Object.assign({voice: '', rate: oldVs.rate || 0.9, gap: oldVs.gap || 0.5}, store.get('voice'));   // '' = Device Default
let voices = [];
// The list: Device Default first (the device's own voice: always plays, offline too), then the
// voices on this device, then streamed voices (Chrome's "Google …" voices come from Google's
// servers; when that fails the browser quietly plays its own voice instead, and the page can't tell).
const streamed = v => v.localService === false;
function fillVoices() {
  if (!('speechSynthesis' in window)) { $('voiceBtn').hidden = true; return; }
  const seen = new Set();
  const got = speechSynthesis.getVoices().filter(v => !isHidden(v) && !seen.has(v.voiceURI) && seen.add(v.voiceURI));
  // Phones hand the list over a bit at a time (iPhones often fire no "voiceschanged" at all), so
  // the list is read again until it settles; a refill never shrinks a list that already loaded.
  if (got.length < voices.length && $('voiceSel').options.length > 1) return;
  // Nothing new: leave the list alone, so an open dropdown isn't rebuilt under the caller's finger.
  const ids = got.map(v => v.voiceURI).join('|');
  if (ids === fillVoices.ids && $('voiceSel').options.length > 1) { voices = got; return; }
  fillVoices.ids = ids;
  voices = got;
  const opt = v => '<option value="' + esc(v.voiceURI) + '">' + esc(baseName(v)) + (v.lang ? ' (' + esc(v.lang) + ')' : '') + '</option>';
  const byName = (a, b) => a.name.localeCompare(b.name), byLang = (a, b) => a.lang.localeCompare(b.lang) || byName(a, b);
  const local = voices.filter(v => !streamed(v)), remote = voices.filter(streamed).sort(byLang);
  const rec = local.filter(v => recRank(v) < 99).sort((a, b) => recRank(a) - recRank(b));
  const en = local.filter(v => !rec.includes(v) && /^en/i.test(v.lang)).sort(byName);
  const other = local.filter(v => !rec.includes(v) && !/^en/i.test(v.lang)).sort(byLang);
  const remoteLabel = (remote.every(v => /^Google/i.test(v.name)) ? 'Google Streamed Voices' : 'Streamed Voices') + ' (not always available)';
  const group = (label, list) => list.length ? '<optgroup label="' + label + '">' + list.map(opt).join('') + '</optgroup>' : '';
  $('voiceSel').innerHTML = '<option value="">Device Default (always works)</option>' +
    group('Recommended (clear)', rec) + group('Other English voices', en) + group('Other languages', other) + group(remoteLabel, remote);
  $('voiceSel').value = voices.some(v => v.voiceURI === vs.voice) ? vs.voice : '';
  $('voiceNote').textContent = !voices.length ? 'Using the device\'s own voice' :
    local.length + ' on this device' + (remote.length ? ' · ' + remote.length + ' streamed' : '');
}
// The voice to speak with, taken from a fresh list (some browsers ignore a voice object from an older
// list). A voice that's gone falls back to Device Default.
// Device Default: the calls are English words, and Android's Chrome often marks the first voice in its
// list (any language) as the default. So it's an English voice on the device, in this order: the
// device's own English (navigator.language, e.g. en-US; en-US when the device isn't set to English),
// then any English; within each, the voice marked default first, then the recommended ones. With no
// English voice at all it's the voice the browser marks default, or none, so the browser uses its own.
const normLang = l => String(l || '').replace('_', '-').toLowerCase();
const wantLang = () => normLang([...(navigator.languages || []), navigator.language].find(l => /^en/i.test(l || '')) || 'en-US');
function deviceVoice(all) {
  const local = all.filter(x => !streamed(x)), want = wantLang();
  const best = list => list.slice().sort((a, b) => (b.default ? 1 : 0) - (a.default ? 1 : 0) || recRank(a) - recRank(b))[0];
  return best(local.filter(x => normLang(x.lang) === want)) || best(local.filter(x => normLang(x.lang).startsWith('en'))) ||
    local.find(x => x.default) || null;
}
function currentVoice() {
  const val = $('voiceSel').value, all = speechSynthesis.getVoices();
  const v = val && all.find(x => x.voiceURI === val);
  return v || deviceVoice(all);
}
function saveVoice() { store.set('voice', vs); }
$('rate').value = vs.rate; $('rateV').textContent = (+vs.rate).toFixed(2).replace(/0$/, '') + '×';
$('gap').value = vs.gap; $('gapV').textContent = (+vs.gap).toFixed(1) + ' s';
$('rate').oninput = () => { vs.rate = +$('rate').value; $('rateV').textContent = vs.rate.toFixed(2).replace(/0$/, '') + '×'; saveVoice(); };
$('gap').oninput = () => { vs.gap = +$('gap').value; $('gapV').textContent = vs.gap.toFixed(1) + ' s'; saveVoice(); };
$('voiceSel').onchange = () => { vs.voice = $('voiceSel').value; saveVoice(); };
$('voiceBtn').onclick = () => { const open = $('voice').hidden; if (open) fillVoices(); $('voice').hidden = !open; $('voiceBtn').setAttribute('aria-expanded', open); };
$('speak').addEventListener('change', () => { if (!$('speak').checked) { try { speechSynthesis.cancel(); } catch (e) {} } });   // off stops a call mid-sentence
$('voiceTest').onclick = () => { fillVoices(); const was = $('speak').checked; $('speak').checked = true; say('B', 'Bells'); $('speak').checked = was; };
if ('speechSynthesis' in window) {
  fillVoices();
  try { speechSynthesis.addEventListener('voiceschanged', fillVoices); } catch (e) { speechSynthesis.onvoiceschanged = fillVoices; }
  let tries = 0;
  const poll = setInterval(() => { fillVoices(); if (++tries >= 40) clearInterval(poll); }, 250);   // 10 seconds
  document.addEventListener('pointerdown', fillVoices, {once: true});   // iPhones load voices after the first tap
} else {
  // No speech engine at all (Android apps that show a downloaded page in their own viewer, such as
  // WebView): say so and point to a browser, rather than leave a switch that does nothing.
  $('voiceBtn').hidden = true; $('speak').checked = false; $('speak').disabled = true;
  const online = tourHref((DATA.source || {}).repo, 'https:', true).replace(/tour\.html$/, '');
  $('speakHint').innerHTML = 'Not available in this viewer. Open the file in Chrome, or use the <a href="' + online +
    '" target="_blank" rel="noopener">online caller</a>.';
}

function say(L, name) {
  if (!$('speak').checked || !('speechSynthesis' in window)) return;
  try {
    speechSynthesis.cancel();
    const a = new SpeechSynthesisUtterance(SPOKEN[L] || L.toLowerCase()),
          b = new SpeechSynthesisUtterance(name.replace(/&/g, ' and ').toLowerCase());
    const v = currentVoice();
    if (v) { a.voice = b.voice = v; a.lang = b.lang = v.lang.replace('_', '-'); }
    a.rate = vs.rate * 0.95; b.rate = vs.rate;
    let done = false;
    const second = () => { if (!done) { done = true; setTimeout(() => speechSynthesis.speak(b), vs.gap * 1000); } };
    a.onend = second; a.onerror = second;
    setTimeout(second, 1500);          // fallback if a browser never fires onend
    speechSynthesis.speak(a);
  } catch (e) {}
}

