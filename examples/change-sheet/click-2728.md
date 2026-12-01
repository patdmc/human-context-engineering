**An invalid path's error stays on one line when the path holds a newline**

A directory name holding a newline split the message across two lines.

Asked by Nhfiam, 2024-03-30, issue 2697.

### Not shown to work

- **The new test fails on the old code and passes on the new**: no CI check is on the pull request now; not run for this sheet
- **Windows shows the same result**: the test is skipped on Windows

### What I need from you

- **Accept** the changed translation key

### What changes

- directory `my` newline `dir`, `dir_okay=False`: File 'my↵dir' is a directory. (↵ is a real line break) → File 'my\\ndir' is a directory.
- Unchanged: a plain directory name

### Beyond this change

- **translation key**: the translated string itself changed, so a catalog holding the old text no longer matches

### Where the judgment is

- [`src/click/types.py:895`](https://github.com/pallets/click/blob/38c0579d72e42997d78df76abab7d4642ea5239f/src/click/types.py#L895) the whole change to behaviour

<details><summary>What supports the rest: 2 inspected</summary>

- The message uses the same `!r` form as its siblings: inspected, [`src/click/types.py:878-922`](https://github.com/pallets/click/blob/38c0579d72e42997d78df76abab7d4642ea5239f/src/click/types.py#L878-L922)
- The new test asserts the escaped newline: inspected, [`tests/test_types.py:241-246`](https://github.com/pallets/click/blob/38c0579d72e42997d78df76abab7d4642ea5239f/tests/test_types.py#L241-L246)

</details>

<sub>17 changed lines: 2 judgment, 12 tests and fixtures, 3 decision and docs. Counted from git at 38c0579d7; a later push makes this out of date. Cited lines and test names exist; whether they support a claim is yours to judge.</sub>
