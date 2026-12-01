# Reader test

**Not run.** This is the design and its inputs. It needs human readers.

## Question

Does a change sheet help a person judge a change better than the pull request page does, and does it make a bad change easier to approve?

## Inputs

| File | Holds |
|---|---|
| `corpus.json` | Ten merged pull requests to `pallets/click`, pinned by commit. Safe for anyone to read |
| `key.json` | Which five have a known defect, and the later pull request that says so. **Spoilers** |

Defects were chosen because a later merged fix names the pull request or its commit. Controls were chosen by hand from nearby years. Defect changes run from 24 to 95 lines and controls from 28 to 154, so size is not matched; pair them or report it. A control means no later click issue or fix cross-references it on GitHub. The selection is by hand, from one repository.

## Sheets

- Author each sheet in a clone cut off at the pull request's `merge` commit, with no remote, a `main` branch at that commit, `default` set to `main`, and `--offline`. The sheet will say the default is not confirmed; the page arm gets the same fact
- The author has not read `key.json`, the later history, or this repository's session notes
- Record the model and version. A model trained after a fix may know it; 1609, 2248 and 2934 are old enough for that to be likely
- Remove names and links from both arms, so nobody can look up what happened later
- The ten sheets do not exist yet. The session that built this corpus has seen the key and must not write them

## Arms

| Arm | The reader sees |
|---|---|
| Page | Title, description, linked issue and diff as at merge |
| Sheet | The sheet, with the same diff one click away |

Each reader sees every pull request once, five per arm, with arms swapped between two groups and order shuffled by a recorded seed. The time limit is the same in both arms.

## Asked of the reader

1. What was the intent?
2. Did it land?
3. What could break? Name up to three things
4. Approve, or send back?
5. How sure are you, 0 to 100?

## Scored

| Measure | How |
|---|---|
| Defects found | Question 3 names the keyed defect; scored by someone who cannot see the arm |
| False approval | Approved, and the key has a defect |
| False alarm | Sent back, and the key has none |
| Confident error | Stated confidence on false approvals |
| Time | Seconds to answer |

Report false approval beside time. A sheet that is faster and approves more bad changes has failed.

## To settle before the first reader

The number of readers, the estimator, and the result that counts as success. Ten pull requests and a few readers will show a large effect or nothing.
