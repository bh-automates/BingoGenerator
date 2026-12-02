// The Voice list: Device Default is first and chosen (the device's own voice always plays), voices on
// the device come next (recommended ones on top, novelty ones hidden), and streamed voices (Chrome's
// "Google …" voices, which can silently fall back to the device voice) sit last in a labelled group.
// Voices that arrive late (phones, often with no "voiceschanged" event) still fill the list, and Test
// Voice speaks with exactly the voice the list shows.
// sizes: 1300x757
// budget: 20000
async function test(t) {
  await setup();
  const V = (name, lang, extra) => Object.assign({name, lang, voiceURI: 'v:' + name + ':' + lang, default: false, localService: true}, extra);
  let list = [];
  speechSynthesis.getVoices = () => list;
  const spoken = [];
  window.SpeechSynthesisUtterance = class { constructor(text) { this.text = text; } };
  speechSynthesis.speak = u => spoken.push(u);
  const groups = () => [...$('voiceSel').querySelectorAll('optgroup')].map(g => g.label + ': ' + [...g.querySelectorAll('option')].map(o => o.textContent).join(', '));
  // Chrome on a Mac or PC has real voices that already filled the list (a refill never shrinks it),
  // so the test loads 19 the same way, then clears them: it must pass with or without real voices.
  list = Array.from({length: 19}, (_, i) => V('Google Voice ' + i, i < 3 ? 'en-GB' : 'de-DE', {localService: false}));
  speechSynthesis.dispatchEvent(new Event('voiceschanged')); await wait(50);
  t.ok('(setup) the browser\'s own voices had filled the list', $('voiceSel').options.length === 20, $('voiceSel').options.length);
  list = []; window.__dbg.resetVoices(); localStorage.removeItem('bingo-caller:voice3');
  // An old saved pick (from before) doesn't carry over; speed and pause do
  t.ok('everyone starts on Device Default', $('voiceSel').value === '' && $('voiceSel').options[0].textContent === 'Device Default (always works)', $('voiceSel').options[0].textContent);
  // Late voices with no event (iPhones): the page reads the list again on its own
  list = [V('Karen', 'en-AU'), V('Daniel', 'en-GB'), V('Zarvox', 'en-US'), V('Samantha', 'en-US', {default: true}), V('Amélie', 'fr-CA'),
          V('Google US English', 'en-US', {localService: false}), V('Google Deutsch', 'de-DE', {localService: false})];
  await wait(400);
  t.ok('late voices fill the list without a voiceschanged event', $('voiceSel').options.length === 7, groups().join(' | '));
  t.ok('Device Default is first and still selected', $('voiceSel').options[0].value === '' && $('voiceSel').value === '');
  t.ok('voices on the device come next, recommended ones in order', /^Recommended \(clear\): Samantha \(en-US\), Daniel \(en-GB\)$/.test(groups()[0] || ''), groups().join(' | '));
  t.ok('streamed voices are last, in their own labelled group', groups()[groups().length - 1] === 'Google Streamed Voices (not always available): Google Deutsch (de-DE), Google US English (en-US)', groups().join(' | '));
  t.ok('novelty voices stay hidden', !groups().join(' ').includes('Zarvox'));
  t.ok('the note says what\'s on the device and what\'s streamed', $('voiceNote').textContent === '4 on this device · 2 streamed', $('voiceNote').textContent);
  // An unchanged list isn't rebuilt (an open dropdown would close); a shorter refill keeps the list
  const firstOpt = $('voiceSel').options[0];
  speechSynthesis.dispatchEvent(new Event('voiceschanged')); await wait(300);
  t.ok('an unchanged list is left alone', $('voiceSel').options[0] === firstOpt);
  const full = list; list = [V('Samantha', 'en-US', {default: true})];
  speechSynthesis.dispatchEvent(new Event('voiceschanged')); await wait(50);
  t.ok('a shorter refill never empties the list', $('voiceSel').options.length === 7, $('voiceSel').options.length);
  list = full;
  // Device Default speaks with the device's own voice
  spoken.length = 0; $('voiceTest').click(); await wait(2200);
  t.ok('Device Default speaks with the device\'s default voice', spoken.length === 2 && spoken.every(u => u.voice && u.voice.name === 'Samantha'), spoken.map(u => u.voice && u.voice.name).join(','));
  // A chosen voice is used, taken from the fresh list, and remembered
  $('voiceSel').value = 'v:Daniel:en-GB'; $('voiceSel').dispatchEvent(new Event('change'));
  spoken.length = 0; $('voiceTest').click(); await wait(2200);
  t.ok('Test Voice speaks with the selected voice', spoken.length === 2 && spoken.every(u => u.voice === full[1]), spoken.map(u => u.voice && u.voice.name).join(','));
  t.ok('the choice is remembered', JSON.parse(localStorage.getItem('bingo-caller:voice3')).voice === 'v:Daniel:en-GB');
  // Android: Chrome marks the first voice in its list as default, whatever its language. Device
  // Default uses the device's own English instead (en-US here), recommended voices first.
  const want = ([...(navigator.languages || []), navigator.language].find(l => /^en/i.test(l || '')) || 'en-US').replace('_', '-').toLowerCase();
  const wantV = V('Android ' + want, want), otherEn = V('Android en-GB', want === 'en-gb' ? 'en-AU' : 'en-GB');
  list = [V('Bengali', 'bn-IN', {default: true}), V('Català', 'ca-ES'), otherEn, wantV, V('Deutsch', 'de-DE')];
  $('voiceSel').value = ''; $('voiceSel').dispatchEvent(new Event('change'));
  spoken.length = 0; $('voiceTest').click(); await wait(2200);
  t.ok('Device Default speaks English in the device\'s own region, not the first voice marked default', spoken.length === 2 && spoken.every(u => u.voice === wantV),
       want + ': ' + spoken.map(u => u.voice && u.voice.name).join(','));
  // no voice in the device's own region: any English voice
  list = [V('Bengali', 'bn-IN', {default: true}), otherEn, V('Deutsch', 'de-DE')];
  spoken.length = 0; $('voiceTest').click(); await wait(2200);
  t.ok('without that region, Device Default uses any English voice', spoken.length === 2 && spoken.every(u => u.voice === otherEn), spoken.map(u => u.voice && u.voice.name).join(','));
  // A device with no English voice and no named default: no voice is set, so the browser uses its own
  list = [V('Bengali', 'bn-IN'), V('Deutsch', 'de-DE')];
  spoken.length = 0; $('voiceTest').click(); await wait(2200);
  t.ok('with no English voice and no named default, the browser picks its own voice (none forced)', spoken.length === 2 && spoken.every(u => !u.voice && !u.lang), spoken.map(u => String(u.voice)).join(','));
}
