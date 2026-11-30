<!-- Generated from knowledge/sheet-anatomy.md by tools/sync_references.py. Edit the source, then run the script. -->

# Anatomy of a drawing sheet

A drawing sheet explains why a system or a decision exists. It is one page: a claim, the size of the problem, and one drawing the reader can switch between states and look at through lenses.

## Parts, top to bottom

| Part | Holds | Rule |
|---|---|---|
| Header | Name, the decision it answers, status, the date it was read | Status is the source's own, in its words |
| Headline | The claim, in one or two sentences | A need or a consequence; no mechanism |
| Rules | Up to three constraints the design holds | From the source's wording |
| Jump row | A link to each section | Every section has an id |
| Figures | Four to six large numbers | Each has its source in the note below |
| Scale sheet | A chart of how big the problem is | Drawn from measured data; the sample and its limits are stated beneath |
| Bar | State buttons, lens buttons, show and hide | The page's link follows what is showing |
| The drawing | The system, on a framed sheet | Same positions in every state |
| Further drawings | One subject each: a request path, a deployment | Split into its own page when it stops serving the headline |
| Notes | What the chosen lens and lifted covers refer to | Notes carry the links; the drawing carries none |
| Asked | Questions real listeners asked, each answered in two sentences | Taken from a recording or thread, never invented |
| Resources | A plain bulleted list, each line a description then its link | One entry per line |

## States

A state is the same drawing under a different arrangement of ownership: how it is today, how it is with an existing platform, how it is with the proposal. Positions and colours stay fixed, so the eye sees only what moved.

- Name a state after what it is (the product's own name), never after an abstraction ("explicit")
- Each state has a title that makes its claim
- A state shows what exists; what could be built is drawn dashed and labelled

## Lenses

A lens is a domain of concern: connection configuration, image and vulnerabilities, performance and cost. Choosing one dims everything outside it, in every drawing on the page, and counts what is left.

- A lens appears as a button and as a row on the drawing with one line per state
- The count under the headline changes with the lens: many places before, few after
- The lens's note states the pain in the words of someone who had it, and links to the code

## Marks on the drawing

| Mark | Means |
|---|---|
| Filled | Owned and editable where it sits |
| Dashed outline | A read-only view, or not built yet; the legend says which |
| Dark left edge | A shared library already does this work |
| Signal colour | The argument: a disagreement, a missing owner, a refusal |
| Cover | A text-heavy region the reader lifts |

## A series of sheets

- One subject per sheet. When a sheet starts to hold a second subject (a boundary and the host that enforces it), split it and link the two
- Every sheet in a series carries the same series row in its header: every page in reading order, the current one unlinked. A page added later is added to every earlier page in the same pass
- The series row and the Resources list both link back; the lens note that another sheet draws in full links to that sheet
- Keep the page list in one file the builds read, so a new page is one row and a rebuild
- A page with no build script is still kept in the repository as its published HTML, so it can be edited and republished
- A linked page that is still private is a dead link for every other reader. Say so when publishing

## Things that do not belong

- A background grid or other decoration
- An "evidence and limits" section; limits go in the one-paragraph source note under the figure they limit
- A numbered list of steps beside a drawing that could show them
- Text that describes the drawing ("the blue cards") where it should describe the system
- A grid of parts arranged to look disordered; duplication across instances shows the problem

## Sources

Settled over four pages built between 2026-11-22 and 2026-11-30. The author's corrections are in the author's overlay.
