<!-- Generated from knowledge/change-as-proof.md by tools/sync_references.py. Edit the source, then run the script. -->

# A change as a proof

A change is presented so a reader can try to show it fails the intent, step by step, and find that it survives.

## Rules

- State the intent the change answers before anything else
- Split the intent into parts and mark each part delivered, partly delivered, or not delivered
- Show behaviour before and after in the reader's terms
- Show the mechanism as a picture
- Partition the diff into named groups whose line counts sum to the whole
- Name the few places a reader should read in full
- List what is not shown to hold, in plain words
- End with the decision asked of the reader and a way to check it themselves
- Remove ambiguity at each step; an ambiguous step cannot be checked

## Which changes need review

| Change | Needs |
|---|---|
| Alters behaviour | Review against the intent |
| Preserves behaviour (an upgrade, a port, a refactor) | Validation: run old and new on the same inputs and compare |

## Wording

"Survives every attempt to show it fails the intent" is the claim. "Unfalsifiable" means untestable and is avoided.

## Test

A reader who was not the author can state the intent, point to the step most likely to be wrong, and say how they would test it.

## Sources

- Refinement, proof-carrying code, and assurance cases are the closest established forms (unverified citations; see `prior-art.md`)
- The proof framing and the review and validation split are from the author's overlay
