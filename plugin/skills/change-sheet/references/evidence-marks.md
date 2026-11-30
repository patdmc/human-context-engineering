<!-- Generated from knowledge/evidence-marks.md by tools/sync_references.py. Edit the source, then run the script. -->

# Evidence marks

Knowledge is information that has been confirmed by something independent of its author. A page says, for each claim, which kind of support it has.

## The marks

| Mark | Means | Example |
|---|---|---|
| Checked | Read from a primary source by the page's author: a file, a commit, a live schema, traffic | "31 entries, 16 files (README, Status, with the date read)" |
| Machine-confirmed | A test, a validator, or a build asserts it | "`ccs validate catalog` passes" |
| Stated | The source's author says so and nothing else confirms it | "Sized at 800 requests a second per pod" |
| Proposed | A draft that binds nothing yet | "Derived pool size (dimensions draft)" |
| Inferred | The page's author's own pairing or reading | A dashed line between two names that the source lists and does not join |

## Rules

- Every number carries its source and date
- A claim with no mark is treated as Stated
- A copy is not a confirmation: two documents that descend from one source count once
- A search that found nothing is provisional until indirect paths are checked
- Uncertainty is stated once, beside the claim
- Where the page's sources disagree, the page shows both and says which is newer

## Test

Pick any claim on the page. A reader can name the file or run that would show it false.

## Sources

- Whewell's consilience of inductions (unverified citation; see `prior-art.md`)
- The definition of knowledge and the verification rules are from the author's overlay
