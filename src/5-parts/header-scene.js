function showScene() {
  // the header shows the scene as a band behind the title
  const top = $('sTop');
  top.querySelectorAll('.scene').forEach(x => x.remove());
  if (T.scenes && T.scenes.length) top.insertAdjacentHTML('afterbegin', T.scenes[sceneIx % T.scenes.length].replace('class="scene"', 'class="scene sl"')
    .replace(/id="([^"]+)"/g, 'id="$1-p"').replace(/url\(#([^)]+)\)/g, 'url(#$1-p)').replace(/href="#([^"]+)"/g, 'href="#$1-p"'));   // own ids: the top bar has the same scene
}

