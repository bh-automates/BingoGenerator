// The Voice list: voices that arrive late (phones, often with no "voiceschanged" event) still fill
// the list, recommended voices stay on top, phones with none of them get their own default voice
// recommended, and Test Voice speaks with exactly the voice the list shows.
// sizes: 1300x900
// budget: 20000
async function test(t) {
  await setup();
  const V = (name, lang, extra) => Object.assign({name, lang, voiceURI: 'v:' + name + ':' + lang, default: false, localService: true}, extra);
  let list = [];
  speechSynthesis.getVoices = () => list;
  // Start from an empty list: a browser with real voices (Chrome on a Mac or PC) has already filled
  // it, and a refill never shrinks a list, so the fake lists below would otherwise be ignored.
  // (Recreated here: 19 "real" voices load first, as in Chrome on a Mac.)
  list = Array.from({length: 19}, (_, i) => V('Google Voice ' + i, i < 3 ? 'en-GB' : 'de-DE'));
  speechSynthesis.dispatchEvent(new Event('voiceschanged')); await wait(50);
  t.ok('(setup) the browser\'s own voices had filled the list', $('voiceSel').options.length === 20, $('voiceSel').options.length);
  list = [];
  window.__dbg.resetVoices();
  const spoken = [];
  window.SpeechSynthesisUtterance = class { constructor(text) { this.text = text; } };
  speechSynthesis.speak = u => spoken.push(u);
  const groups = () => [...$('voiceSel').querySelectorAll('optgroup')].map(g => g.label + ': ' + [...g.querySelectorAll('option')].map(o => o.textContent).join(', '));
  // Android-style names: nothing from the recommended list
  list = [V('English United States', 'en_US', {default: true}), V('English United Kingdom', 'en_GB'), V('Deutsch Deutschland', 'de_DE')];
  await wait(400);   // no event fired: the page reads the list again on its own
  t.ok('late voices fill the list without a voiceschanged event', $('voiceSel').options.length === 4, groups().join(' | '));
  t.ok('with no recommended voice, the device default is recommended and selected',
    /^Recommended \(clear\): English United States/.test(groups()[0] || '') && $('voiceSel').value === 'v:English United States:en_US', groups().join(' | '));
  // iPhone-style list arrives (bigger): recommended voices on top, novelty voices hidden
  list = [V('Karen', 'en-AU'), V('Daniel', 'en-GB'), V('Zarvox', 'en-US'), V('Samantha', 'en-US', {default: true}), V('Amélie', 'fr-CA'), V('Fred', 'en-US')];
  speechSynthesis.dispatchEvent(new Event('voiceschanged')); await wait(50);
  t.ok('recommended voices come first, in order', /^Recommended \(clear\): Samantha \(en-US\), Daniel \(en-GB\)$/.test(groups()[0] || ''), groups().join(' | '));
  t.ok('novelty voices stay hidden', !groups().join(' ').includes('Zarvox') && !groups().join(' ').includes('Fred'));
  t.ok('the note counts the voices on this device', $('voiceNote').textContent === '4 voices on this device', $('voiceNote').textContent);
  // nothing new: the list is not rebuilt (an open dropdown would close)
  const firstOpt = $('voiceSel').options[0];
  speechSynthesis.dispatchEvent(new Event('voiceschanged')); await wait(300);
  t.ok('an unchanged list is left alone', $('voiceSel').options[0] === firstOpt);
  // a refill that comes back short (a partial list) keeps the full list
  list = [V('Samantha', 'en-US', {default: true})];
  speechSynthesis.dispatchEvent(new Event('voiceschanged')); await wait(50);
  t.ok('a shorter refill never empties the list', $('voiceSel').options.length === 5, $('voiceSel').options.length);
  list = [V('Karen', 'en-AU'), V('Daniel', 'en-GB'), V('Samantha', 'en-US', {default: true}), V('Amélie', 'fr-CA')];
  // Test Voice uses the voice shown, taken from the fresh list
  $('voiceSel').value = 'v:Daniel:en-GB'; $('voiceSel').dispatchEvent(new Event('change'));
  spoken.length = 0; $('voiceTest').click(); await wait(2200);
  t.ok('Test Voice speaks with the selected voice', spoken.length === 2 && spoken.every(u => u.voice && u.voice.name === 'Daniel' && u.voice === list[1]), spoken.map(u => u.voice && u.voice.name).join(','));
  $('voiceSel').value = ''; $('voiceSel').dispatchEvent(new Event('change'));
  spoken.length = 0; $('voiceTest').click(); await wait(2200);
  t.ok('Browser default speaks with the device default voice, not the last one used', spoken.length === 2 && spoken[0].voice && spoken[0].voice.name === 'Samantha', spoken.map(u => u.voice && u.voice.name).join(','));
  list = [V('Anna', 'de-DE', {default: true}), V('Daniel', 'en-GB'), V('Samantha', 'en-US')];
  spoken.length = 0; $('voiceTest').click(); await wait(2200);
  t.ok('a non-English system default is passed over for an English voice', spoken[0] && spoken[0].voice && /^en/.test(spoken[0].voice.lang), spoken.map(u => u.voice && u.voice.name).join(','));
  t.ok('the choice is remembered', JSON.parse(localStorage.getItem('bingo-caller:voice2')).voice === '');
}
