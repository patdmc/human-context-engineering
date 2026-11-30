#!/usr/bin/env python3
"""Copy the knowledge files each skill needs into that skill's references/ folder.

knowledge/ is the one source. A skill has to carry its own copy to work once it is installed
somewhere this repository is not, so the copies are generated and never edited by hand.

    python3 tools/sync_references.py           write the copies
    python3 tools/sync_references.py --check   exit 1 if any copy has drifted
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEEDS = {
    "drawing-sheet": ["sheet-anatomy", "intent-ladder", "disclosure", "diagrams", "evidence-marks", "boundaries", "overlays"],
    "change-sheet": ["intent-ladder", "change-as-proof", "evidence-marks", "disclosure", "overlays"],
}
HEADER = "<!-- Generated from knowledge/%s.md by tools/sync_references.py. Edit the source, then run the script. -->\n\n"


def rewrite(text):
    # Inside a skill the knowledge files are siblings, and the author overlay is found at run time.
    return text.replace("`../overlays/pat/rules.md`", "the author's overlay").replace("(see `prior-art.md`)", "(unverified)")


def main():
    check = "--check" in sys.argv
    drift = 0
    for skill, names in NEEDS.items():
        out = os.path.join(ROOT, "plugin", "skills", skill, "references")
        os.makedirs(out, exist_ok=True)
        for n in names:
            want = HEADER % n + rewrite(open(os.path.join(ROOT, "knowledge", n + ".md")).read())
            path = os.path.join(out, n + ".md")
            have = open(path).read() if os.path.exists(path) else None
            if have != want:
                drift += 1
                if check:
                    print("drift: " + os.path.relpath(path, ROOT))
                else:
                    open(path, "w").write(want)
                    print("wrote " + os.path.relpath(path, ROOT))
    # check.py is shared: drawing-sheet holds the source, change-sheet a copy.
    src = open(os.path.join(ROOT, "plugin", "skills", "drawing-sheet", "assets", "check.py")).read()
    dst = os.path.join(ROOT, "plugin", "skills", "change-sheet", "assets", "check.py")
    if not os.path.exists(dst) or open(dst).read() != src:
        drift += 1
        if check:
            print("drift: plugin/skills/change-sheet/assets/check.py")
        else:
            open(dst, "w").write(src)
            print("wrote plugin/skills/change-sheet/assets/check.py")
    if check and drift:
        sys.exit(1)
    print("references %s" % ("in step" if not drift or not check else "written"))


if __name__ == "__main__":
    main()
