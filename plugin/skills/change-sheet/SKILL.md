---
name: change-sheet
description: "Present one change (a pull request, a branch, a commit range) on one screen so a person who did not write it can judge it: the intent it answers, whether each part of that intent is met, whether it landed, behaviour before and after, a small mechanism drawing, the diff partitioned by kind, the few lines worth reading, and what remains unproven. Use when asked for a change sheet, a Tufte sheet for a PR, a one-screen summary of a change, or to make a PR reviewable. For a whole system or a design decision, use drawing-sheet."
argument-hint: "<PR number or URL | branch | commit range>"
---

# Change Sheet

A change is presented as a proof: the reader can try to show it fails the intent, step by step, and see where it survives and where nothing shows that it does.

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
| Check yourself | Four questions the reader answers from memory, before deciding | The answer shows only after the reader writes one |
| Decide | What is asked of the reader | Verbs: review, record, accept |

Behaviour-preserving change (an upgrade, a port, a refactor) → it needs validation, not review: replace Obligations with the comparison run, old against new on the same inputs.

## Phase 3: Build

The sheet is data; `assets/sheet.py` renders it. Never write or edit the HTML.

1. `python3 assets/sheet.py facts --repo <clone> --base <base> --head <head> [--pr N]`: files, line counts, landed. For a merged change give the base it was opened on.
2. Write `<name>.json`. Required: `change`, `kind`, `intent.text`, `buckets`, `decide`. `alters` also needs `behaviour` and `obligations`, and takes no `validation`; `preserves` takes no `obligations`, and without `validation` the sheet shows it open. Leave out any other key the change has nothing for; an empty value is refused.
3. `python3 assets/sheet.py build <name>.json`. Each PROBLEM is a claim without its support: find the support or lower the status. Never reword a claim to pass.

| Key | Holds |
|---|---|
| `change` | `repo` (path from the JSON), `base`, `head`, `pr`, and `default`, which must be the remote's default branch; needed only when there is no remote to ask |
| `kind` | `alters` or `preserves`; `class` is optional wording for the kicker |
| `intent` | `text`, `why`, `source` {`who`, `date`, `where`}, `parts`. Nothing on record: no `source`, no `parts` |
| `intent.parts[]` | `need`, `before`, `after`, `status` (built, already met, not built), `mark` (checked + `source` as `path:first-last`; tested + `test`; stated) |
| `buckets` | judgment, plumbing, tests, docs, generated: lists of paths or globs. Every changed file in exactly one; an exact path beats a glob |
| `decisions[]` | `choice`, `ruled_out` |
| `behaviour[]` | `case`, `before`, `after`; at least one with before equal to after |
| `mechanism` | `alt`, `svg` (shapes and text only; classes box, boxc, ln, lnc, hd, hdc, mut, acc) |
| `read[]` | `lines` (`path:first-last` at head; the script pulls the excerpt), `why` |
| `surface[]` | `area`, `change` (leave out for unchanged) |
| `obligations[]` | `claim`, `status`: proved + `run`, `reference`; tested + `test`; inspected + `lines`; open + `missing` |
| `test` | `file`, `name`, and `ci` (a check's name) or `ran` (what, when, result) |
| `validation` | for `preserves`: `command`, `inputs`, `old`, `new`, `result`, `differences` |
| `decide[]` | `verb` (review, record, accept), `what` |
| `widens`, `check` | flag text; `check.intent`, `check.break` for the self-check answers |

The script supplies, and the data may not state: line counts, landed, the ack count, reviewers, excerpts.

## Phase 4: Check

`python3 assets/sheet.py verify <name>.json <name>.html`, then `python3 assets/check.py <name>.html`

| Check | Pass |
|---|---|
| Verify | the page matches its data and was not edited |
| First screen | intent, flags, intent met: enough to say what was wanted and whether it was delivered |
| Landed | built today, online; an offline build says so on the sheet |
| Each citation | the lines support the claim. The script checks only that they exist, and that a test's name appears in its file |
| Each `ran`, `proved`, `validation` | you ran it. The script cannot know |
| Render | looked at, desktop and 400 px |

No browser → say the sheet was not rendered.

## Phase 5: Publish and report

Private artifact; sharing is the user's. Report the link, the ack count, whether it landed, every open obligation, and anything the sheet could not establish.

## Pull request description

Asked for one, or opening the pull request: `python3 assets/sheet.py describe <name>.json -o body.md`. Same data, same refusals. Never edit the Markdown; change the data. Post it only when asked (`gh pr edit <n> --body-file body.md`), after showing it and what it would replace. A push after that makes it out of date: rebuild. It links issues and never closes one.

It holds what a reader cannot get from the diff: the need, what is not shown to work, what is asked of them, what changes, where the judgment is. No walk through the diff, and no file-by-file summary.

## What needs Claude Code

Reading a pull request, its diff and its CI needs a shell with `gh`. In Claude Desktop without one: `sheet.py` cannot run. Give the slots as text from the pasted diff, and mark every status the author's statement only.

## Never

- Write the intent on the author's behalf
- Mark a claim tested without naming the test
- Report a change as landed from its badge
- Leave an empty section
- Hand-edit the built page
- Share or post without being asked

## Evidence base

Two sheets built by hand on 2026-11-21. The first found a pull request shown as merged that was not on main.
