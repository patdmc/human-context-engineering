"""Shared helpers for a drawing sheet's build.py. Import from a build script that sits anywhere:

    import sys; sys.path.insert(0, "<path to this assets folder>")
    from sheetlib import *

A drawing is a 1600-wide SVG assembled from strings. Every helper returns a string.
"""
import html
import os

ASSETS = os.path.dirname(os.path.abspath(__file__))


def esc(s):
    """Escape text for SVG or HTML. Every label that could contain < or & goes through this."""
    return html.escape(s, quote=True)


def T(x, y, cls, s, anchor=None, extra=""):
    """A text element. s must already be escaped (use esc) unless it is a plain literal."""
    a = ' text-anchor="%s"' % anchor if anchor else ""
    return '<text class="%s" x="%s" y="%s"%s%s>%s</text>' % (cls, x, y, a, extra, s)


def R(x, y, w, h, cls, extra=""):
    return '<rect class="%s" x="%s" y="%s" width="%s" height="%s"%s/>' % (cls, x, y, w, h, extra)


def chip(x, y, w, h, label, kinds, hollow=False, lib=False):
    """One part of the system, coloured by kind.

    kinds: space-separated kind names; the first sets the colour (class c-<kind>), all of them
           become k-<kind> classes so a lens can light the part.
    hollow: not built yet, or a read-only view (dashed outline, class h-<kind>).
    lib:    a shared library already does this work (a dark edge on the left).
    """
    ks = kinds.split()
    cls = "dim " + " ".join("k-" + k for k in ks)
    band = R(x, y, 6, h, "libband") if lib else ""
    return ('<g class="%s">' % cls + R(x, y, w, h, "card %s-%s" % ("h" if hollow else "c", ks[0])) + band
            + T(x + w / 2 + (3 if lib else 0), y + h / 2 + 4, "t-chip", esc(label)) + "</g>")


def cover(cid, x, y, w, h, title, lines, notes, state=""):
    """A cover over a text-heavy region. Lifting it shows the region and the notes it names."""
    st = (" " + state) if state else ""
    g = '<g class="cover%s" data-cover="%s" data-notes="%s" role="button" tabindex="0" aria-pressed="false" aria-label="%s">' % (
        st, cid, notes, esc(title + ": " + " ".join(lines)))
    g += R(x, y, w, h, "cv") + '<g class="cl">' + T(x + 14, y + 24, "t-box", esc(title))
    for i, ln in enumerate(lines):
        g += T(x + 14, y + 44 + i * 16, "t-sm", esc(ln))
    return g + T(x + w - 12, y + 24, "t-sig", "+ lift", "end") + "</g></g>"


def frame(height, zones=True):
    """The sheet border for a 1600-wide drawing of the given height, with the numbered edge zones."""
    o = [R(20, 20, 1560, height - 40, "frame")]
    if zones:
        o.append(R(40, 40, 1520, height - 80, "frame-in"))
        for x in (230, 420, 610, 800, 990, 1180, 1370):
            o.append('<line class="rule" x1="%d" y1="20" x2="%d" y2="40"/>' % (x, x))
        for i, x in enumerate((135, 325, 515, 705, 895, 1085, 1275, 1465)):
            o.append(T(x, 30, "t-zone", str(8 - i)))
    return "".join(o)


def title_block(x, y, rows):
    """A drafting title block. rows: [(label, value), ...], two per line."""
    o = []
    for i, (lab, val) in enumerate(rows):
        cx = x + (i % 2) * 190
        cy = y + (i // 2) * 48
        o.append(T(cx + 12, cy + 16, "t-tb", esc(lab)) + T(cx + 12, cy + 36, "t-tbv", esc(val)))
    return "".join(o)


def link(href, text, code=True):
    """An HTML link for notes and resources. Links never go inside the SVG."""
    return '<a href="%s">%s</a>' % (href, ("<code>%s</code>" % esc(text)) if code else esc(text))


def bars(rows, x, y, scale, row_h=30, bar_h=18, label_w=240, cls="bar-ink"):
    """Horizontal bars. rows: [(label, value) or (label, value, cls)]. scale: pixels per unit."""
    o = []
    for i, r in enumerate(rows):
        label, value = r[0], r[1]
        c = r[2] if len(r) > 2 else cls
        yy = y + i * row_h
        w = round(value * scale)
        o.append(T(x, yy + bar_h - 4, "t-sm", esc(label)) + R(x + label_w, yy, w, bar_h, c)
                 + T(x + label_w + w + 8, yy + bar_h - 4, "t-val", "{:,}".format(value)))
    return "".join(o)


def read_asset(name):
    return open(os.path.join(ASSETS, name)).read()


def page(title, body, extra_css="", js=None):
    """Wrap the body in what an artifact page needs: title, viewport tag, fonts, styles, script.
    The publish step adds the doctype, head and body, so none appear here."""
    return ('<title>%s</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Jost:wght@400;500;600&display=swap">\n'
            "<style>\n%s\n%s\n</style>\n\n%s\n\n<script>\n%s\n</script>\n") % (
        esc(title), read_asset("sheet.css"), extra_css, body, js if js is not None else read_asset("sheet.js"))
