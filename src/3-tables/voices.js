// Read aloud: the letter's name, a half-second pause, then the picture's name.
// Letters are spelled the way they sound so voices don't say "capital B";
// the picture name is lowercased so it's read as normal words.
const SPOKEN = {B: 'bee', I: 'eye', N: 'en', G: 'gee', O: 'oh'};
// 4. Voice settings (remembered): which voice, speed, and the pause after the letter.
// Bingo needs a crisp, clear voice, so the list is curated:
//   * Device Default (the device's own voice) is first and the default: it always plays,
//   * RECOMMENDED voices come next, when they're on the device,
//   * novelty / character / sound-effect voices are hidden,
//   * other English voices and other languages are kept below, and streamed voices come last.
const RECOMMENDED = ['Google US English', 'Samantha', 'Tessa', 'Daniel'];
const HIDDEN = ['Albert', 'Bad News', 'Bahh', 'Bells', 'Boing', 'Bubbles', 'Cellos', 'Deranged', 'Eddy', 'Flo', 'Fred',
  'Good News', 'Grandma', 'Grandpa', 'Hysterical', 'Jester', 'Junior', 'Kathy', 'Organ', 'Pipe Organ', 'Ralph', 'Reed',
  'Rocko', 'Sandy', 'Shelley', 'Superstar', 'Trinoids', 'Whisper', 'Wobble', 'Zarvox'];
const baseName = v => v.name.replace(/\s*\(.*$/, '').trim();          // "Flo (English (US))" -> "Flo"
const recRank = v => { const i = RECOMMENDED.findIndex(r => baseName(v).toLowerCase() === r.toLowerCase()); return i < 0 ? 99 : i; };
const isHidden = v => HIDDEN.some(h => baseName(v).toLowerCase() === h.toLowerCase());
