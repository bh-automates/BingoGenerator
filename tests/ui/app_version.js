// Game Setup's Source line shows the app version (a short id that changes only when the app's code
// changes), so after a merge the caller can see whether a refresh brought the new version.
// sizes: 1300x757
async function test(t) {
  await setup();
  const v = $('appVer');
  t.ok('the Source line shows the app version', !!v && /^[0-9a-f]{7}$/.test(v.textContent) && /app version/.test($('source').textContent), v && v.textContent);
}
