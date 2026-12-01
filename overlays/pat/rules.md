# Pat's rules

Pat McCarthy's rules and conventions, in his words where quoted, with the date he said them. Lines marked "interpretation" are the recording agent's reading and are open to correction.

## Why this exists

2026-11-21: Pat wants the reverse of context engineering: the least information that completely conveys a change and its impact to a person, with progressive disclosure, visual first. Long prose summaries exhaust him and he misses things.

## The goal

- 2026-11-23: "the goal is maximal human information conveyance"
- 2026-11-23: "visualize the pain - dont explain things as much as show them"
- 2026-11-23: on an early page: "visual the denorm dont just explain it"; he asked for a service diagram and for links to the code
- 2026-11-23: he laughed at two phrases on one page: "The drawing is as drawn" and "everything that waits". Neither tells a reader anything

- 2026-11-23: on a platform drawing: "the clear through line is the boundary", "making it explicit, and what it enables"
- 2026-11-23: "without the boundary that makes you have N problems, with it, it becomes 1 problem with N use cases"
- 2026-11-23, his corrected wording for the headline: "Without an explicit boundary you have N problems. With one you have one problem with N use cases."
- 2026-11-23: the lenses on a platform drawing are domains: connection configuration, Docker image and vulnerability, performance and cost management
- 2026-11-23: a resources list is a plain bulleted list with the link at the end of each line; an "Evidence and limits" section is not wanted; no graph-paper background

- 2026-11-23: on a grid of parts drawn interleaved to look entangled: "right now its like intentionally messy". He wants fixed positions and like kinds clustered; the duplication across apps shows the problem, and disorder inside one app adds nothing

## Intent

- 2026-11-21: intent goes front and centre, stated as the need. His example: "we need to be able to enforce business rules for authorization and access in the application code; we couldn't before, we can now"
- 2026-11-21: "Intent is always the top rung. Purpose is an explanation of intent, but indirectly."
- 2026-11-21: the sheet "is an ack back to the original intent"
- 2026-11-21: the ladder is not a Markov chain: "each step does not follow strictly from the previous"
- 2026-11-21: "we assume the intent is complete at the start, and what really happens is it builds"
- He rejected a first sheet whose headline was the mechanism
- 2026-12-01: rejected a hedged headline ("the title is bad") and a lead that began "The premise:". His: "The PR is not the bottleneck, human attention is". Interpretation: the headline states the claim, and the limits go lower down

## A change as a proof

- 2026-11-21: treat a change like a proof; the goal is to show the change cannot be shown false against the intent. Review does this poorly
- 2026-11-21: a behaviour-preserving change (his example: a Java 17 upgrade) needs validation, and a behaviour-altering one needs review

## Knowledge

- Knowledge is information that has been independently confirmed (his post "How Do You Know That's True?")
- 2026-11-22: "union without intersection is information, not knowledge, and intersection without shared concepts is disjoint"
- 2026-11-21: knowledge travels best normalized; chat interfaces are denormalized

## Diagrams

- 2026-11-21: "the goal of a diagram is to convey information as much as it is to document the world"
- 2026-11-21: one line to a named group "says MORE than all the lines separately"
- 2026-11-21: a system cannot be shown, only projected, "and the projection you choose to show says a lot about what is important"
- 2026-11-21: C4 diagrams "still kinda miss the point"; the record belongs underneath
- 2026-11-21: progressive disclosure with interactive diagrams "puts the pacing into the reader's hands"
- 2026-12-01: "the legend belongs above the diagram"
- 2026-11-21: a grey-on-beige drawing "feels like a diagram designed to shut down an argument rather than inform a reader"

## Colour

- One saturated pastel fill per kind or layer, on a white ground, with dark text
- Red is reserved for the argument: annotations, arrows, a frame around what is to be replaced
- 2026-11-21: "The features map to the machines, they should be the same color"
- A pattern is coloured the same on both sides
- One scheme across all his diagrams
- 2026-12-01: small dark text on lilac-filled boxes "is hard to read". Interpretation: text sits on the page ground, and the kind shows as an outline

## Labels

- The test for a label: could the reader have guessed it?
- Use the plain common word. "does all the I/O" replaced "everything that waits"; "mocks each API locally" replaced "speaks its provider's pinned contract"
- Show shapes as real types from the repository

## Boundaries

- 2026-11-22: "A pattern is a boundary, and a statement of what is opaque to each side."
- 2026-11-22: the platform boundary already exists and is defined, because the code ships on the platform; it is messy and enmeshed in the codebase, so it is not easily separable
- 2026-11-22: microservices normalize, then force denormalization on top
- 2026-11-22: the join belongs close to its consumer, so it can be fitted to the use case
- 2026-11-22: "everything's a log"

## Series and structure

- 2026-11-26: a host gets its own page rather than being folded into the page about the boundary it enforces. One subject per sheet
- 2026-11-26: "overlay should be a standard feature on top"
- 2026-11-26: a thing that does not exist yet is drawn as proposed, not built
- 2026-11-30: a page in a series "needs a full set of backlinks"

## Prose

- No em dashes; no contrast framing; plain names for things
- The full rules are in `~/.claude/agents/writing/AGENT.md`

## Reviewing an assistant's work

- 2026-11-22: prefers restraint to praise; wants prior art and the strongest objection first, and something checkable
