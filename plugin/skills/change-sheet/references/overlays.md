<!-- Generated from knowledge/overlays.md by tools/sync_references.py. Edit the source, then run the script. -->

# Overlays

The method is general. An overlay is one author's or one team's rules laid on top of it: their words for things, their colours, what they have rejected before.

## Where a skill looks, in order

1. `.claude/hce-overlay.md` in the current project
2. `~/.claude/hce-overlay.md` for the user
3. An overlay the user names or pastes in the conversation

Every overlay found is read. Where two disagree, the later in this list wins.

## What an overlay may change

| May change | May not change |
|---|---|
| Wording, tone, and banned phrases | Evidence marks and the rule that every number has a source |
| Colours, typefaces, and layout conventions | The rule that a proposal is never drawn as built |
| Which sections a page has | The rule that a page is rendered and looked at before it is called done |
| Names for states and lenses | The rule that nothing is shared or published without being asked |

## Format

A Markdown file of dated rules, in the author's words where they were spoken.

```markdown
# <Name>'s rules

## The goal
- 2026-11-23: "the goal is maximal human information conveyance"

## Colour
- One fill per kind, on a plain ground
- Red is reserved for the argument

## Rejected
- 2026-11-23: a grid of parts interleaved to look entangled: "intentionally messy"
```

## Keeping it current

When the author corrects a page, the correction goes into their overlay the same day, with the date and their words. A rule that proves general is then proposed for the method.

## Without an overlay

The skills work with none. They use the defaults in the references and ask the questions an overlay would have answered: audience, tone, and what has been rejected before.
