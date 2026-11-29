# BingoGenerator: start here

Before changing code, load the **bingo-dev** skill. Its newest copy is `skill/bingo-dev/SKILL.md`.
It has the routine, the code map, the rules learned so far, the Design principles, and which calls
to make yourself versus ask about. Current behavior is described in `README.md` (for users) and
`docs/WALKTHROUGH.md` (internals), so a new chat needs no long handoff, only what to do next.

## How the owner works

- **Branches:** a fresh branch from the latest `origin/main` for each change; never commit to main.
  If a change depends on an unmerged branch, branch from that one and say so.
- **Pushing:** push the branch and give the compare link,
  `https://github.com/bh-automates/BingoGenerator/compare/main...<branch>?expand=1`. The owner merges.
- **Commit messages** end with the `Co-Authored-By:` line for the model in use and the
  `Claude-Session:` line for the current chat.
- **Before pushing,** these must all pass:
  `python3 generate.py index`, `python3 tests/check_library.py`, `python3 tests/run_ui.py`.
- **Screenshots:** `python3 tests/run_ui.py --shots <test>` at phone portrait (390x844), phone
  landscape (844x390) and laptop (1600x900). Review them yourself first; send visual changes.
- **Never hand-edit generated files:** `index.html`, `caller.html`, `game.json`, `sw.js`,
  `manifest.webmanifest`, `library/index.json`, `skill/*.zip`.
- **Docs:** keep README, `docs/WALKTHROUGH.md`, `CONTRIBUTING.md` and both skills current.
- **Real devices:** say what only a real phone, laptop or TV can confirm (real full screen, speech,
  wake lock, touch hover, QR scanning).

## Fewer rounds

- Make the small calls yourself and list them under **Calls I made** in the report and commit body.
- Ask only about what the skill's **Ask first** list covers, all questions at once, before building.
- Do a whole batch on one branch, with one test-and-screenshot pass at the end.
- The owner may brief with `docs/BRIEF.md`. Fill any blank field from the skill.
