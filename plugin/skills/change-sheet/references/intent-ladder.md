<!-- Generated from knowledge/intent-ladder.md by tools/sync_references.py. Edit the source, then run the script. -->

# The intent ladder

A reader checks a system or a change against what it was for. The page gives them that first.

## The rungs

| Rung | Answers | Example |
|---|---|---|
| Intent | What need does this meet, stated as the need | "Each fact about a connection has one owner who can see it and change it" |
| Purpose | Why this approach meets the need | One catalog, keyed on the caller, joined with one address per callee |
| Function | What it does | Resolves defaults, edge, tier and override into one document per app |
| Form | How it is built | TOML files, a resolver crate, a ConfigMap per app |

## Rules

- Intent is the top rung and is stated in words, as a need
- Purpose explains intent indirectly; a reader given only purpose has to infer the intent, which is costly for anyone but the author
- Each rung is checked against the intent directly, since a rung does not follow strictly from the one above it
- The page names the recorded request it answers and says whether the request is met, partly met, or not met
- Where no request is on record, the page says so
- Intent builds: each acknowledgement can add to it, and the page shows the intent as it stands now
- Mechanism never takes the headline

## Test

Cover everything below the first screen. A reader who sees only what remains can say what was needed and whether it was delivered.

## Sources

- Rasmussen's abstraction hierarchy supplies the idea of rungs from purpose down to physical form (unverified citation; see `prior-art.md`)
- The naming of the top rung as intent, and the acknowledgement rule, are from the author's overlay
