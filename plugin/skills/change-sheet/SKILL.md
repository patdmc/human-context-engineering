---
name: change-sheet
description: "Present one change (a pull request, a branch, a commit range) on one screen so a person who did not write it can judge it: the intent it answers, whether each part of that intent is met, whether it landed, behaviour before and after, a small mechanism drawing, the diff partitioned by kind, the few lines worth reading, and what remains unproven. Use when asked for a change sheet, a Tufte sheet for a PR, a one-screen summary of a change, or to make a PR reviewable. For a whole system or a design decision, use drawing-sheet."
argument-hint: "<PR number or URL | branch | commit range>"
---

# Change Sheet

A change is presented as a proof: the reader can try to show it failows the intent, step by step, and see where it survives and where nothing shows that it does.

Rules live in `references/` beside this file. Read `intent-ladder.md`, `change-as-proof.md`, `evidence-marks.md`, `disclosure.md` before Phase 2. `overlays.md` for Phase 0.

## Phase 0: Overlay

`.claude/hce-overlay.md` (project) → `~/.claude/hce-overlay.md` (user) → one the user names. Found → read all, later wins. It governs wording and layout; it never loosens evidence marks, the landed check, or ask-before-sharing.

## Phase 1: Read

1. The change: diff, files, commits, CI results. `gh pr view`, `gh pr diff`, `gh pr checks`.
2. The intent: the issue, the ADR, the request in a thread. Quote it with its date and author.
   - None on record → the sheet says so in the kicker. Do not write one for the author.
3. Landed: compare against the default branch, not the PR's badge. A merge into a branch that was already squash-merged shows MERGED and is not on main.
4. Reviews recorded, by whom.
5. A diff over about 200 KB → partition and count with a script; read only the judgment files in full.

## Phase 2: Shape, in this order

| Slot | Content | Rule |
|---|---|---|
| Headline | The intent, as the need | Never the mechanism |
| Flags | Ack n of m · landed or not · what it widens · reviews · needs you | Signal colour for what blocks |
| Intent met? | The need split into parts; before, with this change, status | Each part: built, already met, not built |
| Decisions | Choices the intent did not dictate | Each names the alternative it ruled out |
| Landed? | Yes or not yet, with the evidence | Checked against the default branch today |
| Behaviour | Cases before and after | Include the cases that must not change |
| Mechanism | One small drawing | Changed parts in the changed colour |
| Shape | The diff by kind: judgment, plumbing, tests, docs, generated | Counts sum to the whole diff; say so |
| Read these | The few places worth a person's time, with the lines | Total lines stated; pinned to a commit |
| Surface | What the change touches outside itself | "Unchanged" stated for the rest |
| Obligations | Each claim: proved, tested, inspected, open | Open is a finding, not a failure to hide |
| Decide | What is asked of the reader | Verbs: review, record, accept |
| Check yourself | Four questions answered from the sheet | Is the intent right, did it land, what could break, what must I do |

Behaviour-preserving change (an upgrade, a port, a refactor) → it needs validation, not review: replace Obligations with the comparison run, old against new on the same inputs.

## Phase 3: Build

1. Copy `assets/change-sheet.html` → `<name>.html`. Fill every `{{slot}}`.
2. Delete a section the change has nothing for. Never leave one empty.
3. Code excerpts: escape `<`, `>`, `&`. Keep them short; the reader can open the file.
4. Shape bar widths are percentages of the total; check they sum to 100.

## Phase 4: Check

`python3 assets/check.py <name>.html`

| Check | Pass |
|---|---|
| Markup | no problems; no unfilled slot |
| First screen | intent, flags, intent met: enough to say what was wanted and whether it was delivered |
| Shape | bucket counts sum to the diff's total |
| Landed | re-checked against the default branch at build time |
| Each mark | ● only where a primary source was read today |
| Render | looked at, desktop and 400 px |

No browser → say the sheet was not rendered.

## Phase 5: Publish and report

Private artifact; sharing is the user's. Report the link, the ack count, whether it landed, every open obligation, and anything the sheet could not establish.

## What needs Claude Code

Reading a pull request, its diff and its CI needs a shell with `gh`. In Claude Desktop without one: build the sheet from a pasted diff and description, and mark every status the author's statement only.

## Never

- Write the intent on the author's behalf
- Mark a claim tested without naming the test
- Report a change as landed from its badge
- Leave an empty section
- Share or post without being asked

## Evidence base

Two sheets built by hand on 2026-11-21. The first found a pull request shown as merged that was not on main.
