"""Caller app: one self-contained HTML file per saved set.

Everything it needs is embedded as JSON (pictures as SVG, the column plan,
every card), so it works offline, from a USB stick, or on GitHub Pages.

Features
  - Call next (button or SPACE): random pick from what's left (crypto-strength shuffle)
  - Auto-call with an adjustable timer; optional read-aloud ("B ... Bells")
  - Master board: every picture by letter; called ones are marked. Click a
    tile to mark/unmark it by hand (for when you draw paper calling cards).
  - Call history, undo, new game. The game survives a page refresh.
  - Card checker: type a card number -> see that card with its marks and
    whether it has a bingo (any row, column or diagonal; FREE counts).
"""
import json

from .planner import LETTERS, card_rows


def game_data(cfg, theme, groups, cards):
    """The 'database' record for one saved set (also written as game.json)."""
    look = theme.look()
    return {
        "theme": theme.slug, "theme_name": theme.meta.get("name", theme.slug),
        "title": cfg["title"], "subtitle": cfg["subtitle"],
        "free_space": cfg["free_space"], "free_top": cfg["free_top"], "free_bottom": cfg["free_bottom"],
        "letters": list(LETTERS), "letter_colors": look["letter_colors"],
        "colors": {k: look[k] for k in ("frame_outer", "frame_inner", "title_color", "subtitle_color")},
        "columns": groups,
        "cards": [[cell for row in card_rows(c, cfg["free_space"]) for cell in row] for c in cards],
    }


def caller_html(data, theme, finish="color"):
    icons = {n: theme.icon_svg(n, finish) for L in data["letters"] for n in data["columns"][L]}
    payload = json.dumps({**data, "icons": icons}).replace("</", "<\\/")
    return TEMPLATE.replace("__DATA__", payload).replace("__TITLE__", f'{data["title"]} {data["subtitle"]} — Caller')


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--ink:#2b2b2b;--muted:#6b6b76;--line:#e3e3ea;--bg:#fafafb}
*{box-sizing:border-box}
body{margin:0;font-family:Poppins,"Segoe UI",system-ui,sans-serif;color:var(--ink);background:var(--bg)}
header{display:flex;align-items:baseline;gap:12px;padding:14px 22px;border-bottom:3px solid var(--outer);background:#fff}
header h1{margin:0;font-family:Lora,Georgia,serif;font-size:26px;color:var(--title)}
header .sub{font-family:Lora,Georgia,serif;font-size:20px;color:var(--subtitle);font-weight:700}
header .count{margin-left:auto;font-size:15px;color:var(--muted)}
main{display:grid;grid-template-columns:minmax(300px,380px) 1fr;gap:18px;padding:18px 22px;align-items:start}
.panel{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px}
.current{text-align:center}
.current .big{width:220px;height:220px;margin:4px auto 0;display:block}
.current .call{font-size:30px;font-weight:700;margin-top:4px;min-height:44px}
.current .call b{font-family:Bitter,Georgia,serif;font-weight:900;font-size:40px;margin-right:8px}
.current .hint{color:var(--muted);font-size:14px;min-height:20px}
.btn{font:inherit;border:2px solid var(--ink);background:#fff;border-radius:10px;padding:10px 14px;cursor:pointer;font-weight:600}
.btn.primary{background:var(--inner);border-color:var(--inner);color:#fff;font-size:19px;width:100%;padding:14px}
.btn:disabled{opacity:.45;cursor:default}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:12px}
.row label{font-size:14px;display:flex;align-items:center;gap:6px}
input[type=range]{width:110px}
.history{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;max-height:150px;overflow:auto}
.history span{font-size:13px;border-radius:999px;padding:3px 9px;background:#f1f1f5}
.history span b{font-family:Bitter,Georgia,serif}
h2{font-size:15px;margin:16px 0 4px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.board{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}
.col{border:2px solid var(--c);border-radius:12px;overflow:hidden;background:#fff}
.col .h{background:var(--c);color:#fff;font-family:Bitter,Georgia,serif;font-weight:900;font-size:30px;text-align:center;line-height:1.3}
.tile{display:flex;align-items:center;gap:8px;padding:6px 30px 6px 8px;border-top:1px solid var(--line);cursor:pointer;position:relative;user-select:none}
.tile svg{width:46px;height:46px;flex:0 0 auto}
.tile .n{font-size:14px;font-weight:500;line-height:1.15}
.tile.on{background:color-mix(in srgb,var(--c) 16%,white)}
.tile.on::after{content:"✓";position:absolute;right:8px;top:50%;transform:translateY(-50%);font-weight:800;color:var(--c);font-size:20px}
.tile.last{outline:3px solid var(--c);outline-offset:-3px}
.checker input{font:inherit;width:90px;padding:8px;border:2px solid var(--ink);border-radius:8px}
.mini{display:grid;grid-template-columns:repeat(5,1fr);gap:0;margin-top:10px;border:2px solid var(--ink);max-width:340px}
.mini div{aspect-ratio:1;border:1px solid #bbb;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:9px;text-align:center;position:relative;padding:2px}
.mini div svg{width:62%;height:62%}
.mini .lh{aspect-ratio:auto;font-family:Bitter,Georgia,serif;font-weight:900;font-size:18px;color:#fff;border:none;padding:2px 0}
.mini .hit{background:color-mix(in srgb,var(--inner) 22%,white)}
.mini .win{background:color-mix(in srgb,var(--outer) 30%,white)}
.mini .free{font-weight:800;color:var(--inner);font-size:12px}
.verdict{font-weight:700;margin-top:8px;min-height:22px}
@keyframes pop{from{transform:scale(.6);opacity:0}to{transform:scale(1);opacity:1}}
.pop{animation:pop .35s ease-out}
@media (max-width:900px){main{grid-template-columns:1fr}.board{grid-template-columns:repeat(5,minmax(0,1fr))}.tile .n{font-size:11px}.tile svg{width:32px;height:32px}}
</style></head>
<body>
<header><h1 id="t"></h1><span class="sub" id="st"></span><span class="count" id="count"></span></header>
<main>
  <section>
    <div class="panel current">
      <div id="bigwrap"></div>
      <div class="call" id="call">Press <b style="font-size:26px">Call</b> to start</div>
      <div class="hint" id="hint">Spacebar also calls the next picture</div>
      <div class="row"><button class="btn primary" id="next">Call next</button></div>
      <div class="row">
        <label><input type="checkbox" id="auto"> Auto-call every</label>
        <input type="range" id="secs" min="3" max="30" value="10"><span id="secsv">10s</span>
      </div>
      <div class="row">
        <label><input type="checkbox" id="speak" checked> Read calls aloud</label>
        <button class="btn" id="undo">Undo</button>
        <button class="btn" id="reset">New game</button>
      </div>
      <h2>Called so far</h2>
      <div class="history" id="history"></div>
    </div>
    <div class="panel checker" style="margin-top:16px">
      <h2 style="margin-top:0">Check a card</h2>
      <div class="row" style="margin-top:4px"><label>Card #</label><input id="cardno" type="number" min="1"><button class="btn" id="check">Check</button></div>
      <div id="mini"></div><div class="verdict" id="verdict"></div>
    </div>
  </section>
  <section class="panel">
    <h2 style="margin-top:0">Master board <span style="text-transform:none;letter-spacing:0;font-weight:400">— click a picture to mark or unmark it by hand</span></h2>
    <div class="board" id="board"></div>
  </section>
</main>
<script>
const D = __DATA__;
const $ = id => document.getElementById(id);
const root = document.documentElement.style;
root.setProperty('--outer', D.colors.frame_outer); root.setProperty('--inner', D.colors.frame_inner);
root.setProperty('--title', D.colors.title_color); root.setProperty('--subtitle', D.colors.subtitle_color);
$('t').textContent = D.title; $('st').textContent = D.subtitle;
const letterOf = {}; D.letters.forEach(L => D.columns[L].forEach(n => letterOf[n] = L));
const ALL = Object.keys(letterOf);
const KEY = 'bingo-caller:' + D.theme + ':' + D.title + ':' + ALL.length + ':' + D.cards.length;

let called = [];
try { called = JSON.parse(localStorage.getItem(KEY) || '[]').filter(n => letterOf[n]); } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(called)); } catch (e) {} };

function rand(n) { const a = new Uint32Array(1); crypto.getRandomValues(a); return a[0] % n; }

// master board
const tiles = {};
D.letters.forEach(L => {
  const col = document.createElement('div'); col.className = 'col'; col.style.setProperty('--c', D.letter_colors[L]);
  col.innerHTML = '<div class="h">' + L + '</div>';
  D.columns[L].forEach(n => {
    const t = document.createElement('div'); t.className = 'tile'; t.style.setProperty('--c', D.letter_colors[L]);
    t.innerHTML = D.icons[n] + '<span class="n">' + n + '</span>';
    t.onclick = () => { called.includes(n) ? called.splice(called.indexOf(n), 1) : called.push(n); save(); render(false); };
    tiles[n] = t; col.appendChild(t);
  });
  $('board').appendChild(col);
});

function say(text) {
  if (!$('speak').checked || !('speechSynthesis' in window)) return;
  try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(text); u.rate = 0.9; speechSynthesis.speak(u); } catch (e) {}
}

function render(announce) {
  const last = called[called.length - 1];
  ALL.forEach(n => { tiles[n].classList.toggle('on', called.includes(n)); tiles[n].classList.toggle('last', n === last); });
  $('count').textContent = called.length + ' of ' + ALL.length + ' called';
  if (last) {
    const L = letterOf[last];
    $('bigwrap').innerHTML = D.icons[last].replace('class="ico"', 'class="big pop"');
    $('call').innerHTML = '<b style="color:' + D.letter_colors[L] + '">' + L + '</b>' + last;
    $('hint').textContent = called.length === ALL.length ? 'Every picture has been called!' : '';
    if (announce) say(L + '. ' + last.replace('&', 'and'));
  } else {
    $('bigwrap').innerHTML = ''; $('call').innerHTML = 'Press <b style="font-size:26px">Call</b> to start';
    $('hint').textContent = 'Spacebar also calls the next picture';
  }
  $('history').innerHTML = called.map((n, i) => '<span><b style="color:' + D.letter_colors[letterOf[n]] + '">' + letterOf[n] + '</b> ' + n + '</span>').reverse().join('');
  $('next').disabled = called.length === ALL.length; $('undo').disabled = !called.length;
  if ($('cardno').value) check(false);
}

function next() {
  const left = ALL.filter(n => !called.includes(n));
  if (!left.length) { stopAuto(); return; }
  called.push(left[rand(left.length)]); save(); render(true);
}

let timer = null;
function stopAuto() { clearInterval(timer); timer = null; $('auto').checked = false; }
function startAuto() { clearInterval(timer); timer = setInterval(next, $('secs').value * 1000); }
$('auto').onchange = () => $('auto').checked ? (next(), startAuto()) : stopAuto();
$('secs').oninput = () => { $('secsv').textContent = $('secs').value + 's'; if (timer) startAuto(); };
$('next').onclick = next;
$('undo').onclick = () => { called.pop(); save(); render(false); };
let armed = null;   // two-tap confirm (pop-up dialogs are blocked in some viewers)
$('reset').onclick = () => {
  if (!armed) { $('reset').textContent = 'Tap again to clear'; armed = setTimeout(() => { armed = null; $('reset').textContent = 'New game'; }, 3000); return; }
  clearTimeout(armed); armed = null; $('reset').textContent = 'New game';
  stopAuto(); called = []; save(); $('mini').innerHTML = ''; $('verdict').textContent = ''; $('cardno').value = ''; render(false);
};
document.addEventListener('keydown', e => { if (e.code === 'Space' && e.target.tagName !== 'INPUT') { e.preventDefault(); next(); } });

// card checker
const LINES = [];
for (let i = 0; i < 5; i++) { LINES.push([0,1,2,3,4].map(c => i * 5 + c)); LINES.push([0,1,2,3,4].map(r => r * 5 + i)); }
LINES.push([0,6,12,18,24]); LINES.push([4,8,12,16,20]);
function check(scroll) {
  const no = parseInt($('cardno').value, 10), card = D.cards[no - 1];
  if (!card) { $('mini').innerHTML = ''; $('verdict').textContent = 'Card #' + ($('cardno').value || '?') + " isn't in this set (1–" + D.cards.length + ').'; return; }
  const hit = card.map(n => n === null || called.includes(n));
  const wins = LINES.filter(l => l.every(i => hit[i]));
  const winCells = new Set(wins.flat());
  let html = '<div class="mini">' + D.letters.map(L => '<div class="lh" style="background:' + D.letter_colors[L] + '">' + L + '</div>').join('');
  card.forEach((n, i) => {
    const cls = (winCells.has(i) ? 'win' : hit[i] ? 'hit' : '') + (n === null ? ' free' : '');
    html += '<div class="' + cls + '">' + (n === null ? D.free_top : D.icons[n] + n) + '</div>';
  });
  $('mini').innerHTML = html + '</div>';
  $('verdict').textContent = wins.length ? '✅ BINGO! Card #' + no + ' has ' + wins.length + ' winning line' + (wins.length > 1 ? 's' : '') + '.'
                                         : 'No bingo yet — ' + hit.filter(Boolean).length + ' of 25 squares marked.';
  $('verdict').style.color = wins.length ? D.colors.frame_outer : '';
}
$('check').onclick = () => check(true);
$('cardno').addEventListener('keydown', e => { if (e.key === 'Enter') check(true); });
render(false);
</script>
</body></html>
"""
