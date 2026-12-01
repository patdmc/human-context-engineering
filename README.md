# Human context engineering

**Someone has to judge a change they did not write.** Context engineering picks what a model needs in order to act. This points it at the person: the least that lets them see what was wanted, whether it was delivered, and what nothing has shown yet.

[![A change sheet for a pull request to pallets/click](examples/change-sheet/click-2728.png)](https://patdmc.github.io/human-context-engineering/sheets/click-2728.html)

A real pull request, as a sheet. [Open it](https://patdmc.github.io/human-context-engineering/sheets/click-2728.html), or read [the site](https://patdmc.github.io/human-context-engineering/): explanations, examples and the method.

**Why:** the PR is not the bottleneck, human attention is. [What is measured about it](https://patdmc.github.io/human-context-engineering/readers-context.html), with sources. [The same four facts in eight media](https://patdmc.github.io/human-context-engineering/media.html): try one.

## Two skills

| Skill | Input | Output | State |
|---|---|---|---|
| `change-sheet` | A pull request, branch or commit range | The intent, whether each part is met, whether it landed, what to read, what is unproven, what is asked of you | Built from data; tested; two public examples |
| `drawing-sheet` | A repository, doc, deck or decision | One drawing of why a system exists, switched between states and lenses | Early: no public example, and new lenses need a script edit |

## What keeps a change sheet honest

The author writes judgment as JSON. `sheet.py` takes the facts from git and GitHub, and writes nothing when a claim lacks what its status requires:

```
PROBLEM: buckets: CHANGES.rst is in no bucket
PROBLEM: read[0]: src/click/types.py:8950 has 1090 lines at 38c0579d7
PROBLEM: obligations[2]: tests/test_types.py does not contain test_newline_in_path
nothing written: 3 problems
```

The same data makes a pull request description: `sheet.py describe` ([example](examples/change-sheet/click-2728.md)).

It checks that cited lines, files and test names exist. Whether they support the claim, and whether a run recorded by hand took place, is for a person to judge.

## Install

```
git clone https://github.com/patdmc/human-context-engineering
cd human-context-engineering
ln -s "$PWD/plugin/skills/change-sheet" ~/.claude/skills/change-sheet
ln -s "$PWD/plugin/skills/drawing-sheet" ~/.claude/skills/drawing-sheet
```

Then, in Claude Code inside a repository: `/change-sheet 1234`. Needs Python 3.9, git 2.39 or later, and `gh` for pull requests.

In Claude Desktop, publish `plugin/` to the organization library from Claude Code and install it from there. Without a shell the skills cannot read a repository or run the script; each `SKILL.md` says what that changes.

To add your own rules, write `~/.claude/hce-overlay.md`. An overlay may change wording, colour, layout and sections, and may not loosen the evidence rules. `knowledge/overlays.md` has the format; `overlays/pat/` is one author's.

## Status

- **Not shown to work on readers.** A reader test is designed in `study/` and has not been run
- Every citation in `knowledge/prior-art.md` is unverified
- A change sheet is longer than one screen
- Started 2026-11-22. The first pages it was developed on are not in this repository

## Working on it

| Path | Holds |
|---|---|
| `plugin/skills/` | The two skills, each self-contained: `SKILL.md`, `references/`, `assets/` |
| `knowledge/` | The method, one topic per file; the source for `references/` and the site |
| `examples/` | Worked change sheets, as data and as built, one the script refuses, the reader's-context sheet, and the eight media |
| `study/` | The reader test. `key.json` is the answer key: **do not read it if you will author or read sheets for the test** |
| `docs/` | The site, generated |
| `overlays/` | Authors' rules, dated |

After a change:

```
python3 tools/sync_references.py      # knowledge/ into each skill
python3 tools/build_site.py           # knowledge/ and examples/ into docs/
python3 -m unittest discover tests
```

Both tools take `--check`. After changing a drawing-sheet asset, build `assets/starter_build.py` and run `assets/check.py` on the result. An author's correction goes into their overlay first, dated; a rule that proves general moves to `knowledge/`.
