// No speech engine (Android apps that open a downloaded caller.html in their own viewer, a WebView,
// have none): Read Calls Aloud says it isn't available here and links to the online caller, its
// switch is off and can't be turned on (by tap or the V key), and calling still works.
// before: delete Window.prototype.speechSynthesis; delete window.speechSynthesis; delete window.SpeechSynthesisUtterance;
// sizes: 390x844 1300x757
async function test(t) {
  t.ok('(setup) the page has no speech engine', !('speechSynthesis' in window));
  await wait(300); $('info').hidden = true;
  const hint = $('speakHint');
  t.ok('the hint says read-aloud is not available here', /Not available in this viewer/.test(hint.textContent), hint.textContent);
  const a = hint.querySelector('a');
  t.ok('it links to the online caller', !!a && /^https:\/\/[^/]+\.github\.io\/[^?#]*\/$/.test(a.href) && a.target === '_blank', a && a.href);
  t.ok('the switch is off and disabled', !$('speak').checked && $('speak').disabled);
  t.ok('the Voice button stays hidden', $('voiceBtn').hidden);
  key('v'); await wait(50);
  t.ok('V does not turn it on, and says why', !$('speak').checked && /isn.t available/.test($('snackText').textContent), $('snackText').textContent);
  const before = count();
  key(' '); await wait(300);
  t.ok('calling still works', count() === before + 1, count());
}
