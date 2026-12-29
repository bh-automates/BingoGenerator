# Fonts

The fonts the printed sheets are set in, plus Inter for the caller app's tests. Printed sheets
carry these files inside the page, so a set prints in the same fonts on any computer. The table that says
which file is which face is `engine/fonts.py`. A look or picture whose first-choice font has no
row there stops the build, and `tests/check_library.py` fails the theme.

The live caller app loads its fonts from Google Fonts instead (the one outside service it uses).

| File | Font | Used for | Licence | From |
| --- | --- | --- | --- | --- |
| `ArchivoBlack-Regular.ttf` | Archivo Black | FREE, some titles | SIL Open Font License 1.1 (`licenses/OFL-ArchivoBlack.txt`) | github.com/google/fonts, `ofl/archivoblack` |
| `Bitter-Variable.ttf` | Bitter (all weights) | the B-I-N-G-O letters | SIL Open Font License 1.1 (`licenses/OFL-Bitter.txt`) | github.com/google/fonts, `ofl/bitter/Bitter[wght].ttf` |
| `FiraSans-Medium.ttf`, `FiraSans-ExtraBold.ttf` | Fira Sans | picture names, words inside pictures | SIL Open Font License 1.1 (`licenses/OFL-FiraSans.txt`) | github.com/google/fonts, `ofl/firasans` |
| `Inter-Variable.ttf` | Inter (all weights) | the caller app's text, in the tests | SIL Open Font License 1.1 (`licenses/OFL-Inter.txt`) | github.com/google/fonts, `ofl/inter/Inter[opsz,wght].ttf` |
| `Lora-Variable.ttf`, `Lora-Italic-Variable.ttf` | Lora (regular to bold) | titles | SIL Open Font License 1.1 (`licenses/OFL-Lora.txt`) | github.com/google/fonts, `ofl/lora` |
| `Poppins-Regular.ttf` | Poppins | small print on the sheets | SIL Open Font License 1.1 (`licenses/OFL-Poppins.txt`) | github.com/google/fonts, `ofl/poppins` |
| `TeXGyreChorus-MediumItalic.otf` | TeX Gyre Chorus | the script line under FREE | GUST Font License (`licenses/GUST-Font-License-TeXGyreChorus.txt`) | the TeX Gyre project (gust.org.pl), as packaged by Debian `fonts-texgyre` |
| `DejaVuSans.ttf` | DejaVu Sans | symbols the others lack (the scissors on the cut line) | Bitstream Vera and Arev Fonts licences, DejaVu changes public domain (`licenses/LICENSE-DejaVuSans.txt`, DejaVu's own LICENSE file) | DejaVu 2.37 (dejavu-fonts.github.io), as packaged by Debian `fonts-dejavu-core` |

The Google Fonts files were copied unchanged from github.com/google/fonts at commit `d50d12f`
(2026-12-25). Only file names were simplified: the four variable fonts (`Bitter[wght].ttf`,
`Inter[opsz,wght].ttf`, `Lora[wght].ttf`, `Lora-Italic[wght].ttf`) and the TeX Gyre file
(`texgyrechorus-mediumitalic.otf`). None of the fonts is modified.

To add a font: put its file and its licence here, add a row to `engine/fonts.py` and a line above.
