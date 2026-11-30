#!/usr/bin/env python3
"""Check a built sheet before saying it is done.

    python3 check.py page.html                 markup checks, then renders if a browser is found
    python3 check.py page.html --hash with     also render with a #hash (a state, a lens, a section)
    python3 check.py page.html --no-render     markup checks only

Markup checks: balanced tags, no unfilled %(slots)s or {{slots}}, every aria-controls resolves,
every cover's notes exist, no text inside the drawing that looks like an eaten tag.
Render: full-width screenshots per hash and one at a true 400 px, written beside the page under
.check/. Look at them. A check that passes here is not a page that looks right.
"""
import argparse, os, re, shutil, subprocess, sys

CHROMES = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "google-chrome", "chromium", "chromium-browser"]
WRAP = ('<!doctype html><html><head><meta charset="utf8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<style>:root{color-scheme:light;box-sizing:border-box}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;'
        'background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>')


def markup(s):
    problems = []
    for t in ("div", "section", "button", "span", "table", "p", "ol", "ul", "li", "g", "svg", "a", "text", "tspan", "header", "b"):
        o, c = len(re.findall(r"<%s[\s>]" % t, s)), len(re.findall(r"</%s>" % t, s))
        if o != c:
            problems.append("unbalanced <%s>: %d open, %d closed" % (t, o, c))
    for m in set(re.findall(r"%\([a-z_0-9]+\)s|\{\{[^}]+\}\}", s)):
        problems.append("unfilled slot: " + m)
    ids = set(re.findall(r'\bid="([^"]+)"', s))
    for c in set(re.findall(r'aria-controls="([^"]+)"', s)):
        if c not in ids and "'" not in c:
            problems.append("aria-controls points at a missing id: " + c)
    notes = set(re.findall(r'<li data-n="([^"]+)"', s))
    for group in re.findall(r'data-notes="([^"]*)"', s):
        for n in group.split():
            if n not in notes:
                problems.append("a cover names note %s, which does not exist" % n)
    # Inside the drawing only: a label that stops at "edge." or "tier." usually lost an unescaped <tag>.
    for m in set(re.findall(r"<text[^>]*>([^<]*\b(?:edge|tier|callee|services)\.)\s*</text>", s)):
        problems.append("drawn text ends in a dangling word, possibly an unescaped <tag>: " + m[:60])
    links = re.findall(r'<a href="([^"]+)"', s)
    return problems, links


def find_chrome():
    for c in CHROMES:
        if os.path.exists(c) or shutil.which(c):
            return c if os.path.exists(c) else shutil.which(c)
    return None


def render(path, hashes):
    chrome = find_chrome()
    if not chrome:
        print("no browser found: the page was NOT rendered. Say so; do not call it checked.")
        return
    out = os.path.join(os.path.dirname(os.path.abspath(path)), ".check")
    os.makedirs(out, exist_ok=True)
    wrapped = os.path.join(out, "page.html")
    open(wrapped, "w").write(WRAP + open(path).read() + "</body></html>")
    frame = os.path.join(out, "phone.html")
    open(frame, "w").write('<!doctype html><html><body style="margin:0;background:#888"><iframe src="page.html" style="width:400px;height:5000px;border:0;display:block;background:#fff"></iframe></body></html>')
    base = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", "--virtual-time-budget=4000"]
    shots = []
    for h in hashes:
        png = os.path.join(out, "desktop-%s.png" % (h or "default"))
        subprocess.run(base + ["--window-size=1560,4200", "--screenshot=" + png, "file://" + wrapped + ("#" + h if h else "")],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shots.append(png)
    png = os.path.join(out, "phone-400.png")
    subprocess.run(base + ["--allow-file-access-from-files", "--window-size=700,5000", "--screenshot=" + png, "file://" + frame],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shots.append(png)
    print("rendered; now look at each one (crop tall images before reading them):")
    for p in shots:
        print("  " + p)
    print("a headless screenshot of a scrolled page can come out blank; test a #section link by its scroll position, not its picture")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--hash", action="append", default=[], help="a #hash to render with; repeatable")
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args()
    s = open(a.page).read()
    problems, links = markup(s)
    print("%d bytes, %d links" % (len(s), len(links)))
    for p in problems:
        print("PROBLEM: " + p)
    if not problems:
        print("markup: no problems found")
    if not a.no_render:
        render(a.page, [""] + a.hash)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
