---
name: drawing-sheet
description: "Explain why a system, platform or design decision exists as one interactive drawing sheet: a headline claim, the measured size of the problem, and a framed drawing the reader switches between states (today, an existing platform, the proposal) and looks at through lenses, with covers that lift to real files and notes that link to code. Use when asked for a 'why' page, a drawing sheet, an interactive diagram of a system, a Tufte-style sheet for an architecture, or to make an existing architecture doc visual. For one pull request or change, use change-sheet."
argument-hint: "<repo, doc, deck, recording or decision> [--states today,existing,proposal] [--lenses a,b,c]"
---

# Drawing Sheet

Goal: the most a reader can take in per glance. Show the problem; explain only what cannot be drawn.

Rules live in `references/` beside this file. Read `sheet-anatomy.md`, `diagrams.md`, `disclosure.md`, `intent-ladder.md`, `evidence-marks.md` before Phase 2. `boundaries.md` when choosing what the drawing divides. `overlays.md` for Phase 0.

## Phase 0: Overlay

Look for an overlay: `.claude/hce-overlay.md` (project) → `~/.claude/hce-overlay.md` (user) → one the user names. Found → read all, later wins. Overlay governs wording, colour, layout, section list. It never loosens evidence, proposal-vs-built, render-before-done, or ask-before-sharing. None found → proceed on defaults, ask audience and tone once.

## Phase 1: Read

| Source | Take |
|---|---|
| Spec, README status section, ADRs | what it is; what is built, decided, proposed, in the source's words |
| Real files (config, manifests, types) | excerpts for covers; counts |
| A survey, incident corpus, or metrics | the scale sheet |
| A deck | the author's framing, their numbers and each number's stated source |
| A recording or transcript | the pain in the speaker's words; the questions listeners asked |
| Notes or memory | leads only; the repository wins, record each disagreement |

- Record per fact: path or URL, line, date read, what was not checked.
- Find the default branch and the real remote before writing any link. Repositories move.
- A large file → aggregate with a script; never paste it into context.

Stop → ask: sources disagree on what is built and neither is dated; or no source measures the problem.

## Phase 2: Shape

1. **Headline**: the claim, one or two sentences, a need or a consequence. No mechanism. Unconfirmed → say "draft" in the footer.
2. **Rules**: ≤ 3, from the source's wording.
3. **Scale sheet**: one chart from measured data. State the sample, the method, and what it does not show, in one paragraph under it.
4. **The drawing**: what is duplicated or scattered today, drawn as instances side by side (3 real ones, "of N"). Fixed positions. Like kinds clustered. One colour per kind.
5. **States**: today → an existing platform, if one covers part → the proposal. Name each after what it is. Same positions in all.
6. **Lenses**: 3 to 6 domains of concern. Each: one line per state, a note with the pain in a real person's words, links.
7. **Covers**: over text-heavy regions only. What shows the problem stays uncovered.
8. **Count**: a line under the headline that the lens changes ("15 places" → "4, each once").
9. **Asked**: only questions someone asked. None on record → omit the section.
10. **Resources**: bulleted, description then link, one per line.

Label test, every label: could the reader have guessed it → rewrite. Describes the drawing, not the system → rewrite.

A second subject (a request path, a deployment) that does not serve the headline → its own page, linked from Resources.

## Phase 3: Build

1. Folder `<project>/<name>/` with `build.py`; start from `assets/starter_build.py`. Import `assets/sheetlib.py`.
2. Styles: `assets/sheet.css` + a small `extra.css` for this page's kinds (`--c-<kind>`, `.c-<kind>`, `.h-<kind>`) and lens dimming rules.
3. Script: `assets/sheet.js`; set `LIFT`, `MATCH`, `SECTIONS` for this page's states, lenses, section ids.
4. State-specific elements: class `st-<state>`. Parts a lens can light: `dim k-<kind>`.
5. Every `<`, `>`, `&` in drawn text goes through `esc()`.
6. Links only in notes and resources, pinned to a commit when the file differs from the default branch.
7. Regenerate; never hand-edit the built HTML.

Another writer may be editing the same files. Re-read a file before patching it; build on what is there.

## Phase 4: Check

`python3 assets/check.py <page>.html --hash <state> --hash <state>-<lens>`

| Check | Pass |
|---|---|
| Markup | check.py reports no problems |
| Render, each state | looked at; nothing overlaps, overflows, or is clipped |
| Render, one lens per state | the right parts stay lit; the count is right |
| 400 px | text wraps; each drawing scrolls inside its own frame |
| Colour removed | the page loses information |
| Each number | source + date in the note under it |
| Proposed or decided | dashed or labelled; never drawn as built |

No browser available (Claude Desktop, a sandbox) → say the page was not rendered. Never report "done" on an unrendered change; report "built, not looked at".

## Phase 5: Publish and report

1. Publish as a private artifact. Sharing is the user's.
2. Already shared → say an update goes live to those viewers.
3. Report: the link; what is drawn as built, decided, proposed; each disagreement between notes and sources; each guess (headline, choice of instances, which parts count); what was rendered and what was not.
4. The author corrects something → fix it, then record the correction in their overlay with the date.

## What needs Claude Code

Reading repositories, running `build.py`, and rendering need a shell. In Claude Desktop without one: apply the method to pasted or attached material, write the page by hand from `assets/`, and state that sources were not read from a repository and the page was not rendered.

## Never

- Invent a URL, a number, a quotation, or a listener's question
- Put mechanism in the headline
- Draw a proposal as built
- Arrange parts to look messy
- Call a change done without having looked at it rendered
- Share, commit, or push without being asked

## Evidence base

Two pages, 2026-11-22 to 2026-11-23: a connection-configuration registry and an app/platform boundary. Sixteen author corrections in two days shaped the checklist above; the costliest was reporting three list layouts as done without rendering them.
