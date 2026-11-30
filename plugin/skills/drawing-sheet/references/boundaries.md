<!-- Generated from knowledge/boundaries.md by tools/sync_references.py. Edit the source, then run the script. -->

# Boundaries

A design pattern is a boundary, and a statement of what is opaque to each side. This file is the lens used to choose a diagram's segments and to explain a design.

## Three questions

| Question | Tells you |
|---|---|
| What does it separate? | The two sides, each named in a few words |
| What becomes opaque to each side? | What the boundary buys |
| What still crosses, and where is it joined? | What the boundary costs |

## Grades of boundary

| Grade | Meaning | Example |
|---|---|---|
| Entangled | The boundary exists and is complete, because the code runs, but its crossings are scattered through the code | JDK internals before modules; Spring configuration |
| Declared | The crossings are gathered and written down in one place | An app's declared dependencies |
| Enforced | Nothing undeclared can cross | A component's imports under a deny-by-default host |

## Rules for facts

- Each fact has one owner, and only the owner changes it
- Copies are views: read-only, derived from the owner, rebuildable
- A join is placed with the consumer that needs it; a join many consumers share moves down once it is common and stable
- A history of changes is the truth, and every bounded reader works from a view of it

## Failure modes

| Failure | Looks like |
|---|---|
| Too early | An interface with one implementation: a file, a name and a jump, and nothing made opaque |
| Unenforced | A boundary in name that callers cross for years; the bill arrives at once |
| Wrong cut | A dependency split across the boundary; both sides must still be read together |
| Derived value frozen | A per-instance setting computed once from fleet-wide facts and never recomputed |

## Use in a diagram

- Segments are the sides of the main boundary
- Joins are what crosses, and each join opens to the real contract
- Colour follows the fact: filled at its owner, outlined at a view

## Sources

Written from memory on 2026-11-22 and unverified: Parnas 1972 (decomposition by likely change), Simon 1962 (near-decomposability), Codd 1970 (normalization), Fowler 2015 (monolith first), Kreps 2013 (the log), Kiczales 1997 (scattering and tangling), Cockburn 2005 (ports and adapters), Hyrum's Law.
