#!/usr/bin/env python3
"""Build the GitHub Pages site in docs/ from knowledge/ and examples/.

    python3 tools/build_site.py            write docs/
    python3 tools/build_site.py --check    exit 1 if docs/ is out of date

Only what is listed here is published: no overlay and no study answer key.
"""
import html, json, os, re, runpy, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/patdmc/human-context-engineering"
METHOD = ["intent-ladder", "change-as-proof", "evidence-marks", "disclosure", "diagrams", "boundaries", "sheet-anatomy", "overlays", "prior-art"]
SHEETS = [("click-2728", "A path error stays on one line", "One line of behaviour, and a surface effect the diff does not announce: the translation key changed."),
          ("click-2730", "Help shows the default a flag will use", "One name changed. Nothing on the pull request now shows that its test fails on the old code.")]

CSS = """
/* Layout: the sheet's own instrument style. Label rail on the left, content on the right, the example itself as the hero. */
:root { --bg:#f7f8f6; --panel:#fff; --fg:#1b211f; --muted:#5b6560; --rule:#d9dedb; --changed:#0b6e8a; --soft:#dcecf1; --crit:#b3261e; --ok:#2f6b3c;
  --sans:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif; --mono:"IBM Plex Mono",ui-monospace,Menlo,monospace; }
@media (prefers-color-scheme: dark) { :root { --bg:#121615; --panel:#1a1f1e; --fg:#e6ebe8; --muted:#98a39e; --rule:#2f3735; --changed:#5fc0dc; --soft:#173640; --crit:#ff8a80; --ok:#86c995; color-scheme:dark } }
* { box-sizing:border-box }
body { margin:0; background:var(--bg); color:var(--fg); font:16px/1.55 var(--sans); padding:24px max(16px, env(safe-area-inset-right,0px)) 64px max(16px, env(safe-area-inset-left,0px)); }
main, nav, footer { max-width:1040px; margin:0 auto; }
nav { display:flex; flex-wrap:wrap; gap:4px 20px; font:13px var(--mono); margin-bottom:36px; }
nav b { font-weight:500; margin-right:auto; }
a { color:var(--changed); } a:focus-visible { outline:2px solid var(--changed); outline-offset:2px; }
h1 { font-size:clamp(26px,4.4vw,40px); line-height:1.15; font-weight:600; margin:0 0 14px; max-width:22em; text-wrap:balance; }
.lead { font-size:18px; color:var(--muted); max-width:42em; margin:0 0 28px; }
.row { display:grid; grid-template-columns:128px minmax(0,1fr); gap:6px 24px; border-top:1px solid var(--rule); padding:20px 0; }
.row > h2 { font:500 12px/1.5 var(--mono); letter-spacing:.07em; text-transform:uppercase; color:var(--muted); margin:3px 0 0; }
@media (max-width:700px) { .row { grid-template-columns:minmax(0,1fr) } }
.row > div { min-width:0 } .row p { margin:0 0 10px; max-width:44em } .row > div > :last-child { margin-bottom:0 }
h3 { font-size:17px; margin:22px 0 6px; } h2.t { font-size:24px; margin:36px 0 8px; }
code { font-family:var(--mono); font-size:.9em; } pre { overflow-x:auto; background:var(--panel); border:1px solid var(--rule); padding:12px 14px; font:13px/1.55 var(--mono); margin:0 0 10px; }
.bad { color:var(--crit); } .scroll { overflow-x:auto; margin-bottom:12px; }
table { border-collapse:collapse; width:100%; font-size:15px; } th { text-align:left; font:500 12px var(--mono); color:var(--muted); letter-spacing:.04em; padding:0 14px 5px 0; }
td { border-top:1px solid var(--rule); padding:7px 14px 7px 0; vertical-align:top; } td:first-child { min-width:7em }
iframe { width:100%; height:660px; border:1px solid var(--rule); background:var(--bg); display:block; }
figure { margin:0 0 8px } figcaption { color:var(--muted); font-size:14px; margin-top:8px }
.method { max-width:46em } .toc { columns:2; padding-left:18px } @media (max-width:700px) { .toc { columns:1 } }
footer { border-top:1px solid var(--rule); padding-top:14px; color:var(--muted); font-size:14px; margin-top:12px }
"""


def read(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as h:
        return h.read()


def on_disk(path):
    with open(path, "rb") as h:
        return h.read()


def inline(s):
    out = []
    for i, part in enumerate(re.split(r"`([^`]+)`", s)):
        if i % 2:
            out.append("<code>%s</code>" % html.escape(part))
        else:
            part = html.escape(part, quote=False)
            part = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', part)
            part = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", part)
            out.append(re.sub(r"\*([^*]+)\*", r"<em>\1</em>", part))
    return "".join(out)


def markdown(text, down=0):
    """The subset knowledge/ uses: headings, paragraphs, flat lists, pipe tables, fences."""
    out, L, i = [], text.splitlines(), 0
    while i < len(L):
        s = L[i]
        if s.startswith("```"):
            j = i + 1
            while not L[j].startswith("```"):
                j += 1
            out.append("<pre>%s</pre>" % html.escape("\n".join(L[i + 1:j])))
            i = j + 1
        elif s.startswith("#"):
            n = len(s) - len(s.lstrip("#"))
            out.append("<h%d>%s</h%d>" % (n + down, inline(s[n:].strip()), n + down))
            i += 1
        elif s.startswith("|"):
            rows = []
            while i < len(L) and L[i].startswith("|"):
                rows.append([c.strip() for c in L[i].strip().strip("|").split("|")])
                i += 1
            out.append('<div class="scroll"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
                "".join("<th>%s</th>" % inline(c) for c in rows[0]),
                "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in rows[2:])))
        elif re.match(r"- |\d+\. ", s):
            tag, items = ("ul" if s[0] == "-" else "ol"), []
            while i < len(L) and re.match(r"- |\d+\. ", L[i]):
                items.append("<li>%s</li>" % inline(re.sub(r"^(- |\d+\. )", "", L[i])))
                i += 1
            out.append("<%s>%s</%s>" % (tag, "".join(items), tag))
        elif s.strip():
            out.append("<p>%s</p>" % inline(s))
            i += 1
        else:
            i += 1
    return "\n".join(out)


def page(title, body, desc):
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s</title><meta name="description" content="%s">'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">'
            '<style>%s</style></head><body>\n<nav><b>Human context engineering</b><a href="index.html">Overview</a><a href="change-sheet.html">How a change sheet works</a>'
            '<a href="examples.html">Examples</a><a href="readers-context.html">The reader</a><a href="media.html">Eight media</a><a href="method.html">Method</a><a href="%s">Source</a></nav>\n<main>\n%s\n</main>\n</body></html>\n') % (
                html.escape(title), html.escape(desc), CSS, REPO, body)


def row(label, body):
    return '<section class="row"><h2>%s</h2><div>%s</div></section>' % (label, body)


def sheet_frame(name, cap):
    return ('<figure><iframe src="sheets/%s.html" title="Change sheet for %s" loading="lazy"></iframe>'
            '<figcaption>%s <a href="sheets/%s.html">Open it full size</a>.</figcaption></figure>') % (name, name, cap, name)


def build():
    out = {".nojekyll": ""}
    for name, _, _ in SHEETS:
        s = read("examples", "change-sheet", name + ".html")
        out["sheets/%s.html" % name] = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                                        '<style>*{box-sizing:border-box}body{margin:0}</style></head><body>\n%s</body></html>\n') % s
        out["sheets/%s.json" % name] = read("examples", "change-sheet", name + ".json")

    body = runpy.run_path(os.path.join(ROOT, "examples", "readers-context", "build.py"))["PAGE"]
    body = body.replace('<p class="ey">', '<p class="ey"><a href="index.html">Human context engineering</a><br>', 1)
    out["readers-context.html"] = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                                   '<style>body{margin:0}</style></head><body>\n%s</body></html>\n') % body

    out["media.html"] = page("The Same Facts, Eight Ways", runpy.run_path(os.path.join(ROOT, "examples", "media", "build.py"))["BODY"], "The same four facts as a paragraph, table, diagram, video and more. Try one, then compare.")
    with open(os.path.join(ROOT, "examples", "media", "attention.mp4"), "rb") as h:
        out["media/attention.mp4"] = h.read()

    out["index.html"] = page("Human Context Engineering", """
<h1>Someone has to judge a change they did not write</h1>
<p class="lead">Context engineering picks what a model needs in order to act. This points it at the person: the least that lets them see what was wanted, whether it was delivered, and what nothing has shown yet.</p>
%s
<p></p>
%s%s%s%s%s%s""" % (
        sheet_frame("click-2728", "A real pull request to <code>pallets/click</code>, as a sheet. The need is the headline. Two claims are marked open, because nothing was found that shows them."),
        row("Read it", "<p><strong>First line:</strong> the need, and who asked for it, when and where. The mechanism never takes the headline.</p>"
            "<p><strong>Intent met?</strong> The need in parts, each marked built, already met or not built, with the lines or test behind it, or a mark that it is only stated.</p>"
            "<p><strong>Obligations:</strong> what the change must show. <span class=\"bad\">Open</span> is a finding on the sheet, where a pull request description would be silent.</p>"),
        row("Who says so", '<div class="scroll"><table><thead><tr><th>On the sheet</th><th>Comes from</th></tr></thead><tbody>'
            "<tr><td>Line counts, landed or not, the ack count, code excerpts</td><td>git and the script. The author cannot state them</td></tr>"
            "<tr><td>Reviewers, CI result</td><td>GitHub, when a pull request is given</td></tr>"
            "<tr><td>Intent, parts, claims, what to read</td><td>The author's judgment, as data. Citations must exist</td></tr>"
            "<tr><td>Whether a citation supports its claim</td><td>You</td></tr></tbody></table></div>"),
        row("Why", '<p>The PR is not the bottleneck, human attention is. <a href="readers-context.html">What is measured about it</a>, with sources, and which context practices for models carry over to people. <a href="media.html">The same facts in eight media</a>: try one.</p>'),
        row("Two skills", '<p><strong>change-sheet</strong> shows one change. Built from data and checked: <a href="change-sheet.html">how it works</a>, <a href="examples.html">examples</a>.</p>'
            "<p><strong>drawing-sheet</strong> shows why a system exists: one drawing, switched between states and lenses. It has no public example yet, and a page with lenses other than its own needs its script edited by hand.</p>"),
        row("Status", "<p><strong>Not shown to work on readers.</strong> A reader test is designed, with ten pull requests and an answer key, and has not been run. Every citation behind the method is unverified. One author's corrections shaped most of it.</p>"),
        row("Use it", '<pre>git clone %s\ncd human-context-engineering\nln -s "$PWD/plugin/skills/change-sheet" ~/.claude/skills/change-sheet\nln -s "$PWD/plugin/skills/drawing-sheet" ~/.claude/skills/drawing-sheet</pre><p>Then, in Claude Code inside a repository: <code>/change-sheet 1234</code>. Needs Python 3.9, git 2.39 or later, and <code>gh</code> for pull requests.</p>' % REPO)),
        "The least information that lets a person judge a change or a system.")

    excerpt = json.loads(read("examples", "change-sheet", "click-2728.json"))
    part = json.dumps({"obligations": excerpt["obligations"][1:3]}, indent=1, ensure_ascii=False)
    out["change-sheet.html"] = page("How a Change Sheet Works", """
<h1>The author writes judgment; git supplies the facts</h1>
<p class="lead">A sheet is a JSON file. A script renders it, fills in what git knows, and writes nothing when a claim lacks what its status requires.</p>
%s%s%s%s%s%s""" % (
        row("Write", "<p>Two claims from the 2728 sheet. One cites lines. The other has nothing behind it, and says what is missing.</p><pre>%s</pre>" % html.escape(part)),
        row("Refused", '<p>The same sheet with three errors: a changed file in no bucket, a citation past the end of the file, and a test that is not there. Real output:</p><pre class="bad">%s</pre><p>The fix is to find the support or lower the status.</p>' % html.escape(read("examples", "change-sheet", "refused.txt").strip())),
        row("Landed?", '<p>Read from the default branch, never from a badge.</p><div class="scroll"><table><thead><tr><th>What git shows</th><th>The sheet says</th></tr></thead><tbody>'
            "<tr><td>Head is an ancestor, or a commit there carries the same patch, or every commit is there under another id</td><td>Yes</td></tr>"
            "<tr><td>It landed, and every changed file is back as it was</td><td>Landed, then reverted</td></tr>"
            "<tr><td>Some files match and no commit carries the patch</td><td>Not established</td></tr>"
            "<tr><td>Nothing there, while the pull request says MERGED</td><td>No. The pull request says MERGED</td></tr>"
            "<tr><td>Nothing there, and the local copy may be old</td><td>Not established</td></tr></tbody></table></div>"),
        row("Status", '<div class="scroll"><table><thead><tr><th>Word</th><th>Needs</th></tr></thead><tbody>'
            "<tr><td>proved</td><td>a run, and the reference it was compared against</td></tr><tr><td>tested</td><td>a named test in a file, and a green check or a recorded run</td></tr>"
            "<tr><td>inspected</td><td>lines that exist at that commit</td></tr><tr><td>open</td><td>what is missing</td></tr></tbody></table></div>"),
        row("As a pull request", "<p>The same data also makes the pull request description, with the same refusals: what a reader cannot get from the diff, and no walk through it. For 2728:</p><pre>%s</pre><p>No study was found that measured whether this helps a reviewer understand more.</p>" % html.escape(read("examples", "change-sheet", "click-2728.md"))),
        row("Limits", "<p>The script checks that lines, files and test names exist. It cannot tell whether they support the claim, or whether a run recorded by hand took place. The sheet is longer than one screen.</p>")),
        "How a change sheet is built and what it refuses.")

    out["examples.html"] = page("Change Sheet Examples", '<h1>Two pull requests, as sheets</h1>\n<p class="lead">Both are merged changes to <code>pallets/click</code>. Neither test suite was run for the sheet, so both leave that claim open.</p>\n' + "\n".join(
        '<h2 class="t">%s</h2><p>%s</p>%s<p><a href="sheets/%s.json">The data behind it</a></p>' % (html.escape(t), html.escape(d), sheet_frame(n, ""), n) for n, t, d in SHEETS),
        "Worked change sheets for public pull requests.")

    titles = [(n, re.match(r"# (.+)", read("knowledge", n + ".md")).group(1)) for n in METHOD]
    out["method.html"] = page("The Method", '<div class="method"><h1>The method, one topic at a time</h1><p class="lead">Rendered from the repository. Each topic ends with a test. The tests have not been run on readers.</p><ul class="toc">%s</ul>%s</div>' % (
        "".join('<li><a href="#%s">%s</a></li>' % (n, html.escape(t)) for n, t in titles),
        "".join('<section id="%s">%s</section>' % (n, markdown(read("knowledge", n + ".md"), 1).replace("<h2>", '<h2 class="t">', 1)) for n in METHOD)
        ), "The method behind the sheets.")
    return out


def main():
    docs, bad = os.path.join(ROOT, "docs"), 0
    want = build()
    have = {os.path.relpath(os.path.join(d, f), docs).replace(os.sep, "/") for d, _, fs in os.walk(docs) for f in fs}
    for p in sorted(have - set(want)):
        bad += 1
        print("not built from source: docs/" + p)
    for p, s in want.items():
        path = os.path.join(docs, p)
        if "--check" in sys.argv:
            if p not in have or on_disk(path) != (s if isinstance(s, bytes) else s.encode()):
                bad += 1
                print("out of date: docs/" + p)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as h:
            h.write(s if isinstance(s, bytes) else s.encode())
    print("%d files, %d problems" % (len(want), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
