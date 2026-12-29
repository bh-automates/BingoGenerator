__QR__
const DATA = __DATA__;
const IC = __ICONS__;
const ic = n => '<svg class="i" viewBox="0 0 24 24" aria-hidden="true">' + IC[n] + '</svg>';
const $ = id => document.getElementById(id);
const WINS = __WINS__;   // the win patterns, one row each (WIN_PATTERNS in caller.py)
const VIEWS = ['board', 'called', 'cards', 'wins'];   // the tabs, in the order ` steps through them

