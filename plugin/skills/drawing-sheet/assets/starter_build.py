#!/usr/bin/env python3
"""Starter for a drawing sheet. Copy this file to <project>/<name>/build.py, set ASSETS, fill the data, run it.

    python3 build.py        writes <name>.html beside this file
    python3 <ASSETS>/check.py <name>.html --hash with --hash with-conn

Everything a reader sees comes from the data below, so a correction is one edit and a rebuild.
Replace every value marked EXAMPLE. Nothing here is real.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.environ.get("SHEET_ASSETS", os.path.join(HERE, "assets"))  # the drawing-sheet skill's assets folder
sys.path.insert(0, ASSETS)
from sheetlib import esc, T, R, chip, cover, frame, title_block, link, bars, page  # noqa: E402

NAME = "example-sheet"                                   # EXAMPLE: the output file's name
TITLE = "Example Sheet"                                  # EXAMPLE: two to four words
HEADLINE = "State the claim here, as a need or a consequence."          # EXAMPLE
RULES = ["A rule the design holds.", "A second.", "A third."]           # EXAMPLE, at most three
FIGURES = [("123", "what this counts, and where"), ("45", "a second figure")]  # EXAMPLE, each sourced in SCALE_NOTE
SCALE = [("a class of problem", 60), ("another", 35), ("a third", 12)]  # EXAMPLE: measured, never estimated
SCALE_NOTE = "Where the figures and the chart come from, the sample, the date, and what they do not show."  # EXAMPLE

INSTANCES = ["instance-one", "instance-two", "instance-three"]          # EXAMPLE: three real ones, "of N"
# What each instance holds today: (label, kind). First row is its own work; like kinds stay together.
PARTS = [("own work", "app"), ("setting A", "conn"), ("setting B", "conn"), ("image", "image")]  # EXAMPLE: labels of 10 characters or fewer fit a chip
# What the shared place holds once, in the proposal: (label, kind, width)
SHARED = [("the settings", "conn", 160), ("the image", "image", 120)]   # EXAMPLE
# Lenses: id (also the kind it lights), title, a line for today, a line for the proposal
LENSES = [("conn", "SETTINGS", "copied into every instance", "held once"),
          ("image", "IMAGE", "one per instance", "one for all")]        # EXAMPLE
NOTES = [("1", "What the lifted cover shows, with its source: " + link("https://example.invalid/file", "path/to/file") + "."),
         ("conn", "The pain this lens is about, in the words of someone who had it, and where the code is."),
         ("image", "The same for the second lens.")]                    # EXAMPLE
RESOURCES = [("What this link is", link("https://example.invalid/doc", "doc/name.md"))]  # EXAMPLE


def drawing():
    o = ['<svg id="main" viewBox="0 0 1600 700" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="%s">' % esc(HEADLINE), frame(700)]
    o.append(T(70, 76, "t-seg", "THE INSTANCES"))
    o.append(T(70, 97, "t-title st-today", "HOW IT IS TODAY") + T(70, 97, "t-title st-with", "WITH THE PROPOSAL"))
    for i, name in enumerate(INSTANCES):
        x = 70 + i * 350
        # today: every instance holds every part
        g = '<g class="st-today">' + R(x, 120, 330, 150, "shell") + T(x + 12, 144, "t-name", esc(name))
        for n, (label, kind) in enumerate(PARTS):
            g += chip(x + 8 + (n % 4) * 80, 160 + (n // 4) * 38, 74, 30, label, kind)
        o.append(g + "</g>")
        # proposal: an instance holds only its own work
        g = '<g class="st-with">' + R(x, 120, 330, 90, "shell") + T(x + 12, 144, "t-name", esc(name))
        g += "".join(chip(x + 8 + n * 80, 160, 74, 30, label, kind) for n, (label, kind) in enumerate(p for p in PARTS if p[1] == "app"))
        o.append(g + "</g>")
    g = '<g class="st-with">' + R(70, 300, 1030, 90, "shell") + T(84, 324, "t-box", "HELD ONCE")
    x = 84
    for label, kind, w in SHARED:
        g += chip(x, 340, w, 30, label, kind)
        x += w + 8
    o.append(g + "</g>")
    o.append(T(585, 470, "t-void st-today", "N PROBLEMS", "middle") + T(585, 470, "t-void st-with", "1 PROBLEM, N USE CASES", "middle"))
    o.append('<text class="t-sm st-today" x="585" y="500" text-anchor="middle" id="tally-today">choose a lens to see its copies</text>')
    o.append('<text class="t-sm st-with" x="585" y="500" text-anchor="middle" id="tally-with">choose a lens to see where it lives now</text>')
    o.append('<text class="t-sm st-existing" x="585" y="500" text-anchor="middle" id="tally-existing"></text>')
    for i, (lid, title, today, after) in enumerate(LENSES):
        y = 120 + i * 112
        o.append('<g class="lensrow" data-lens="%s" role="button" tabindex="0" aria-pressed="false" aria-label="%s">' % (lid, esc(title))
                 + R(1130, y, 410, 100, "lens") + R(1130, y, 8, 100, "c-" + lid) + T(1150, y + 26, "t-box", esc(title))
                 + T(1150, y + 50, "t-sig st-today", esc(today)) + T(1150, y + 50, "t-val st-with", esc(after)) + "</g>")
    o.append(T(84, 560, "t-box", "A REAL FILE") + T(84, 582, "t-val", esc("replace with a short excerpt from the source")))
    o.append('<g id="covers">' + cover("file", 76, 536, 500, 80, "A REAL FILE", ["What the source says, in its own words."], "1") + "</g>")
    return "".join(o) + "</svg>"


def scale():
    top = max(v for _, v in SCALE)
    return ('<svg viewBox="0 0 1600 %d" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="The size of the problem.">' % (150 + 36 * len(SCALE))
            + R(20, 20, 1560, 110 + 36 * len(SCALE), "frame") + T(60, 66, "t-seg", "THE SIZE OF THE PROBLEM")
            + bars(SCALE, 60, 110, 900 / top, row_h=36, bar_h=22, label_w=340, cls="bar-sig") + "</svg>")


EXTRA_CSS = """
:root { --c-app: #a9cdf2; --c-conn: #f8cf9e; --c-image: #a5dccf; }
.c-app { fill: var(--c-app); } .c-conn { fill: var(--c-conn); } .c-image { fill: var(--c-image); } .c-other { fill: var(--fill); }
.lens { fill: var(--paper); stroke: var(--ink); stroke-width: 1.2; } .lensrow { cursor: pointer; }
.lensrow.on .lens { stroke: var(--signal); stroke-width: 2.4; } .sheet[data-lens] .lensrow:not(.on) { opacity: 0.3; }
.sheet[data-state="existing"] .st-today, .sheet[data-state="existing"] .st-with, .sheet:not([data-state="existing"]) .st-existing { display: none; }
.sheet[data-lens="conn"] .dim:not(.k-conn), .sheet[data-lens="image"] .dim:not(.k-image) { opacity: 0.16; }
.jump { margin: 0; display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; }
"""


def build():
    notes = "".join('<li data-n="%s"%s hidden><div>%s</div></li>' % (n, "" if n.isdigit() else ' class="ln"', b) for n, b in NOTES)
    body = ('<div class="sheet" id="sheet" data-state="today">\n<header><div><p class="eyebrow">Why drawing</p><h1>%s</h1></div></header>\n'
            '<p class="intent">%s</p>\n<ul class="rules">%s</ul>\n'
            '<p class="jump"><span>Jump to</span> <a href="#incidents">the size of the problem</a> <a href="#apps">the drawing</a> <a href="#resources">resources</a></p>\n'
            '<div class="stats">%s</div>\n<div class="drawing" id="incidents">%s</div>\n<p class="src">%s</p>\n'
            '<div class="bar" id="apps"><span>State</span><button type="button" data-state-btn="today" aria-pressed="true">today</button>'
            '<button type="button" data-state-btn="with" aria-pressed="false">the proposal</button><span class="sp">Lens</span>%s'
            '<span class="sp">Show</span><button type="button" id="liftall">the whole drawing</button><button type="button" id="coverall">covers on</button>'
            '<span class="count"><span id="count">0</span> of <span id="total">0</span> covers lifted</span></div>\n'
            '<div class="drawing">%s</div>\n'
            '<section class="notes"><h2>Notes for the lens and what is lifted</h2><p class="empty" id="nonotes">Choose a lens or lift a cover.</p><ol id="notes">%s</ol></section>\n'
            '<section class="notes" id="resources"><h2>Resources</h2><ul class="res">%s</ul></section>\n</div>') % (
        esc(TITLE), esc(HEADLINE), "".join("<li>%s</li>" % esc(r) for r in RULES),
        "".join("<div><b>%s</b><span>%s</span></div>" % (esc(a), esc(b)) for a, b in FIGURES), scale(), esc(SCALE_NOTE),
        "".join('<button type="button" data-lens="%s" aria-pressed="false">%s</button>' % (l[0], esc(l[1].lower())) for l in LENSES),
        drawing(), notes, "".join("<li>%s: %s</li>" % (esc(d), l) for d, l in RESOURCES))
    # sheet.js is written for the lenses conn, image, perf, deny, local, port; edit LIFT and MATCH in a copy for others.
    out = os.path.join(HERE, NAME + ".html")
    open(out, "w").write(page(TITLE, body, EXTRA_CSS))
    print("wrote", out)


if __name__ == "__main__":
    build()
