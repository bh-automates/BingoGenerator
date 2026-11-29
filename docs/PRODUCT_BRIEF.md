# Product brief (template)

Use this to start a whole new app or a big redesign in one go. (For a batch of changes to an app that
already exists, use [BRIEF.md](BRIEF.md) instead.) Spell out the screens, elements and data yourself (AI can't guess them); steer
the visual language with a few words and references and let the mockup propose the details. Leave
anything else blank and Claude lists its open questions once, before building. [PRODUCT_BRIEF_BINGO.md](PRODUCT_BRIEF_BINGO.md)
is this template filled in for the bingo caller as it ended up.

```
WHAT & WHERE
Purpose:            one line
Who runs it:        (one person? what device?)
Who watches / uses: (an audience? players on their own phones?)
Context:            (party, classroom, TV across a room, noisy, offline?)
Devices:            phone upright · phone sideways (with the browser bar showing) · laptop · TV
Looks:              light and Dark Mode from day one

INTERACTION MODEL
Screens:            one screen or several? which layouts, by screen shape?
Always visible:     what's on screen the whole time
Layers on top:      menus, pop-ups, setup pages, and where each one opens
Primary action:     (exactly one)
Destructive:        (list; each takes two steps)
Keyboard:           full parity with touch? which keys, grouped how?
Touch:              any hold / swipe gestures, and how they're signposted
Sound / screen:     read aloud? keep the screen awake?

SCREENS AND ELEMENTS (you spell this out: AI can't guess it)
For each screen and sub-screen (pop-ups, menus, setup pages, other people's views):
  Regions:          what areas it has, and where they sit on each screen shape
  Elements:         what each one shows (text, picture, number, state) and what tapping it does
  Empty / busy:     what it shows before anything happens, and when it's full

DATA AND TRACKING (you spell this out)
Domain rules:       the things that are true in this world (letters, categories, scoring, winning)
Recorded:           what the app writes down as it's used, and in what order
Worked out:         what it calculates from that (totals, winners, ties)
Remembered:         what survives a refresh / a new visit, and per what (per set? per device?)
Shared:             what reaches other devices, and what deliberately doesn't

VISUAL LANGUAGE (you steer; the mockup proposes the details)
Mood:               3–5 words
References:         apps or screens it should feel like
Color roles:        what colors mean (not exact values), and what the theme controls
Pictures / icons:   art style for content pictures; style for interface icons
Type:               display face vs. body face, and how quiet or loud the body text is
Dark Mode:          what changes, what stays
(After the mockup is approved, the exact tokens, sizes and component styles get written down as a
design system, so they stop being re-decided.)

PRINCIPLES
Top rules:          (paste a design-principles list, or your top 5)
When they conflict: 1… 2… 3…
States:             collapsed (space given back) / invisible (space kept) / off (shown, dimmed).
                    Default: collapsed.

PROCESS
Round 1:  one design canvas showing every screen shape × light/dark × the key states
          (first open, mid-use, the big moment, menus open, panels hidden). All open questions
          listed once.
Round 2:  build to the approved mock. Small calls made and listed ("Calls I made").
Round 3:  I test on real devices against a checklist you give me and send one numbered list back.
Done when: (acceptance checks)
```
