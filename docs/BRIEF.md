# Change brief

(Starting a whole new app instead? Use [PRODUCT_BRIEF.md](PRODUCT_BRIEF.md).)

Copy this into a new chat to hand Claude a batch of changes in one go. Leave any line blank and
Claude fills it from the bingo-dev skill's rules and Design principles. Its decisions come back
as a "Calls I made" list you can veto in one reply.

```
Goal:        what the caller or players should be able to do, and why
Batch:       1. ...
             2. ...
Must:        things that are non-negotiable
Your call:   things I don't mind either way (use the Design principles)
Don't touch: things to leave exactly as they are
Done when:   how we'll know it's right ("works one-handed in portrait", "no layout shift")
Checkpoint:  "just build it" / "mock up 2–3 options first" / "ask me about X before building"
```

## Example

```
Goal:        Make the Winners tab useful from across the room at a party.
Batch:       1. Bigger card numbers on the Winners tab on TVs.
             2. Show which pattern each card won with, as a small icon.
             3. Tapping a winner opens that card's map (like the Cards tab).
Must:        Phone portrait still fits with no scrollbar.
Your call:   Icon style, sizes, sort order for ties.
Don't touch: Tab order, the Bingo Pop-Up.
Done when:   Readable at 3 m on a 1600-wide screen; all three layouts pass.
Checkpoint:  Just build it.
```

## Tips

- **Batch related changes.** Ten tweaks in one brief cost far less than ten separate messages,
  because each round re-reads the chat, re-runs the tests and retakes the screenshots.
- **Ask for options side by side** ("show 3 versions in one canvas") rather than one at a time.
- **Send feedback as one numbered list** after looking at all the screenshots.
- **Start a fresh chat** when the topic changes. `CLAUDE.md` and the skill carry everything over.
- **When you correct the same kind of thing twice,** ask Claude to add it to the skill's Design
  principles so it never comes up again.
