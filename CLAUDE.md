# BingoGenerator: start here

Before changing code, load the **bingo-dev** skill. Its newest copy is `skill/bingo-dev/SKILL.md`.
It has the routine, the code map, a checklist of the rules learned so far, recipes for common
changes, and which calls to make yourself versus ask about; the long explanations are in
`skill/bingo-dev/references/`, read only for the area you're working in. Current behavior is described in `README.md` (for users) and
`docs/WALKTHROUGH.md` (internals), so a new chat needs no long handoff, only what to do next.

**Where things are:** `AGENTS.md` is the map. The caller page's styles, markup and script are in
`src/`, one folder per stage, joined by the build in the order `src/order.txt` gives.

## How the owner works

- **Branches:** a fresh branch from the latest `origin/main` for each change; never commit to main.
  If a change depends on an unmerged branch, branch from that one and say so.
- **Pushing:** push the branch and give the compare link,
  `https://github.com/bh-automates/BingoGenerator/compare/main...<branch>?expand=1`. The owner merges.
- **Commit messages** end with the `Co-Authored-By:` line for the model in use and the
  `Claude-Session:` line for the current chat.
- **Checks:** `python3 tests/check.py` (fast) after each edit; `python3 tests/check.py full` must
  pass before pushing. Both print one line when everything passes. On main,
  `python3 generate.py status` says whether the built files still match the source.
- **Screenshots:** only at the sizes and modes a change touches (phone portrait 390x844, phone
  landscape 844x390, laptop 1600x900; light and Dark). `python3 tests/run_ui.py --shots <test>`
  shoots at the sizes the test lists; `python3 tests/snapshot.py capture DIR` shoots every tab and
  pop-up at exactly those three. Review them yourself first; send visual changes.
- **Generated files** (`index.html`, `caller.html`, `game.json`, `sw.js`, `manifest.webmanifest`,
  `library/index.json`, `library/*/svg/`, `skill/*.zip`): never hand-edit them, and don't commit
  them from a branch (CI rebuilds them after a merge). A new saved set's own `settings.json`,
  `cards.json` (the record of its printed cards) and PDFs are committed.
- **Docs:** keep README, `docs/WALKTHROUGH.md`, `CONTRIBUTING.md` and both skills current.
- **Real devices:** say what only a real phone, laptop or TV can confirm (real full screen, speech,
  wake lock, touch hover, QR scanning).

## Fewer rounds

- Make the small calls yourself and list them under **Calls I made** in the report and commit body.
- Ask only about what the skill's **Ask first** list covers, all questions at once, before building.
- Do a whole batch on one branch, with one test-and-screenshot pass at the end.
- The owner may brief with `docs/BRIEF.md`. Fill any blank field from the skill.
