# Human context engineering

Context engineering chooses what a model is given so it can act. This repository holds the same discipline pointed at a person: the least information that completely conveys a system or a change and its effect, arranged so the reader sets the pace.

## Layout

| Path | Holds |
|---|---|
| `plugin/` | What is installed and published: the manifest and the skills, each self-contained |
| `plugin/skills/drawing-sheet/` | A system or decision as one interactive drawing: states, lenses, covers |
| `plugin/skills/change-sheet/` | One change on one screen: intent first, met or not, what to read |
| `knowledge/` | The method, one topic per file. The one source for every skill's `references/` |
| `overlays/` | One author's rules, in their words, dated. `overlays/pat/` is the first |
| `examples/change-sheet/` | Two sheets for public pull requests, as data and as built |
| `study/` | A reader test: the pull requests, the answer key, the protocol. Not yet run |
| `tests/` | `python3 -m unittest discover tests` |
| `tools/sync_references.py` | Copies `knowledge/` into each skill's `references/`; `--check` reports drift |

## Skills

| Skill | Input | Output |
|---|---|---|
| `drawing-sheet` | A repository, doc, deck, recording or decision | A "why" page: headline, scale sheet, one drawing in several states, lenses, notes with links |
| `change-sheet` | A pull request, branch or commit range | One screen: intent, intent met, landed, behaviour, mechanism, shape, read these, obligations, decide |

`change-sheet` is built from JSON by `assets/sheet.py`, which takes line counts, landed status and excerpts from git and refuses a claim whose cited lines, file or test name do not exist. Whether they support the claim, and whether a recorded run happened, is for a person to judge.

Each skill folder holds `SKILL.md` (the procedure), `references/` (generated from `knowledge/`) and `assets/` (styles, scripts, and `check.py`).

## Overlays

An overlay is one author's rules on top of the method. A skill reads, in order, `.claude/hce-overlay.md` in the project, `~/.claude/hce-overlay.md`, and any overlay named in the conversation. It may change wording, colour, layout and sections. It may not loosen the evidence rules. `knowledge/overlays.md` has the format.

## Install

Claude Code, linked so the copy in use is the copy here:

```
ln -s <this repo>/plugin/skills/drawing-sheet ~/.claude/skills/drawing-sheet
ln -s <this repo>/plugin/skills/change-sheet ~/.claude/skills/change-sheet
ln -s <this repo>/overlays/pat/rules.md ~/.claude/hce-overlay.md
```

Claude Desktop: publish `plugin/` to the organization library from Claude Code, then install it from the library. In Desktop the skills cannot read a repository or render a page; each `SKILL.md` says what that changes.

## Changing the method

1. Edit the file in `knowledge/`.
2. Run `python3 tools/sync_references.py`.
3. Run the tests. Build the starter (`assets/starter_build.py`) and run its skill's `assets/check.py` on the result.

A correction from an author goes into their overlay first, dated. A rule that proves general moves to `knowledge/`.

## Status

Started 2026-11-22; restructured 2026-11-26. Two skills. The pages they were developed on are not in this repository. Every citation in `knowledge/prior-art.md` is unverified.
