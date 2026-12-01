#!/usr/bin/env python3
"""Build a change sheet from data. The agent writes judgment as JSON; git supplies every fact git can.

    sheet.py facts  --repo R --base B --head H [--default D] [--pr N] [--offline]
    sheet.py build  sheet.json [-o page.html] [--offline]
    sheet.py describe sheet.json [-o body.md] [--offline]     the same data as a pull request description
    sheet.py verify sheet.json page.html      was the page edited by hand, or built from other data?

The data may not state: line counts, whether it landed, the ack count, the review count, excerpts.
build exits 1 and writes nothing when a claim lacks what its status requires.
Needs Python 3.9+, git, and gh only when a pull request number is given.
"""
import argparse, datetime, fnmatch, hashlib, html, json, os, re, subprocess, sys
import xml.etree.ElementTree as ET
from urllib.parse import quote

ASSETS = os.path.dirname(os.path.abspath(__file__))
BUCKETS = ("judgment", "plumbing", "tests", "docs", "generated")
NAMES = {"tests": "tests and fixtures", "docs": "decision and docs"}
SVG_CLASSES = {"box", "boxc", "ln", "lnc", "hd", "hdc", "mut", "acc"}
# The type of every field: str, int, [element], {key: type}. A key not listed is refused.
TEST = {"file": str, "name": str, "ci": str, "ran": str}
SHAPE = {
    "change": {"repo": str, "base": str, "head": str, "default": str, "pr": int}, "kind": str, "class": str, "widens": str,
    "intent": {"text": str, "why": str, "source": {"who": str, "date": str, "where": str},
               "parts": [{"need": str, "before": str, "after": str, "status": str, "mark": str, "source": str, "test": TEST}]},
    "buckets": {"judgment": [str], "plumbing": [str], "tests": [str], "docs": [str], "generated": [str]},
    "decisions": [{"choice": str, "ruled_out": str}], "behaviour": [{"case": str, "before": str, "after": str}],
    "mechanism": {"alt": str, "svg": str}, "read": [{"lines": str, "why": str}], "surface": [{"area": str, "change": str}],
    "obligations": [{"claim": str, "status": str, "run": str, "reference": str, "lines": str, "missing": str, "test": TEST}],
    "validation": {"command": str, "inputs": str, "old": str, "new": str, "result": str, "differences": int},
    "decide": [{"verb": str, "what": str}], "check": {"intent": str, "break": str}}
SVG_TAGS = {"svg", "g", "rect", "text", "tspan", "line", "path", "circle", "ellipse", "polyline", "polygon", "title"}
SVG_ATTRS = {"viewBox", "x", "y", "x1", "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry", "dx", "dy", "width", "height",
             "d", "points", "class", "text-anchor", "transform", "role", "aria-label", "stroke-dasharray"}

# An answer is shown only after one is written: recalling tests understanding, reading the answer does not.
ASK = """<script>document.querySelectorAll('.ask').forEach(function (d) {
  var t = d.querySelector('textarea'), b = d.querySelector('button'), a = d.querySelector('p');
  t.addEventListener('input', function () { b.disabled = !t.value.trim(); });
  b.addEventListener('click', function () { a.hidden = false; t.readOnly = true; b.disabled = true; });
});</script>"""


class Bad(Exception):
    pass


def run(args, cwd=None, stdin=None):
    return subprocess.run(args, cwd=cwd, input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


class Repo:
    def __init__(self, path):
        self.path = path

    def ok(self, *a):
        return run(("git",) + a, self.path).returncode == 0

    def raw(self, *a, stdin=None):
        p = run(("git",) + a, self.path, stdin)
        if p.returncode:
            raise Bad("git %s: %s" % (" ".join(a), p.stderr.decode(errors="replace").strip()))
        return p.stdout

    def out(self, *a):
        return self.raw(*a).decode(errors="replace").strip()

    def sha(self, ref):
        return self.out("rev-parse", "--verify", "--end-of-options", ref + "^{commit}")

    def blob(self, ref, path):
        """The object id of path at ref, or None when it is absent."""
        line = self.out("--literal-pathspecs", "ls-tree", ref, "--", path)
        return line.split()[2] if line else None

    def lines(self, ref, path):
        return self.raw("show", "%s:%s" % (ref, path)).decode(errors="replace").splitlines()

    def patch_id(self, diff):
        o = self.raw("patch-id", "--verbatim", stdin=diff).decode().split()
        return o[0] if o else None


def numstat(repo, base, head):
    """[(path, added, deleted, binary)]; a rename counts its changed lines, under the new path."""
    f = repo.raw("diff", "--numstat", "-z", "-M", base, head).decode(errors="replace").split("\0")
    rows, i = [], 0
    while i < len(f) and f[i]:
        a, d, p = f[i].split("\t")
        if p:
            i += 1
        else:
            p, i = f[i + 2], i + 3
        binary = a == "-"
        rows.append((p, 0 if binary else int(a), 0 if binary else int(d), binary))
    return rows


def landed(repo, base, head, default):
    """(state, evidence). States: landed, reverted, not-landed, unknown. Reads the default branch, never a badge."""
    tip = repo.sha(default)
    at = "%s at %s" % (default, tip[:9])
    paths = [p for p in repo.raw("diff", "--no-renames", "--name-only", "-z", base, head).decode(errors="replace").split("\0") if p]
    trio = [(repo.blob(base, p), repo.blob(head, p), repo.blob(tip, p)) for p in paths]
    as_head = sum(h == t for b, h, t in trio)
    as_base = sum(b == t for b, h, t in trio)
    how = None
    if repo.ok("merge-base", "--is-ancestor", head, tip):
        how = "the head commit is an ancestor of " + at
    else:
        fork = repo.out("merge-base", head, tip)
        mine = repo.patch_id(repo.raw("diff", base, head))
        there = set()
        for c in repo.out("rev-list", "--no-merges", "%s..%s" % (fork, tip)).split():
            got = repo.patch_id(repo.raw("diff-tree", "-p", "--root", c))
            there.add(got)
            if got and got == mine:
                how = "commit %s on %s carries the same patch" % (c[:9], at)
                break
        if not how:
            mine = [repo.patch_id(repo.raw("diff-tree", "-p", "--root", c)) for c in repo.out("rev-list", "--no-merges", "%s..%s" % (base, head)).split()]
            if mine and all(x and x in there for x in mine):
                how = "each of its %d commits is on %s under another id" % (len(mine), at)
    if how and as_base == len(paths):
        return "reverted", "%s, but every changed file there is back to its content before the change" % how
    if how:
        return "landed", "%s; %d of %d files still match it" % (how, as_head, len(paths))
    if as_head == len(paths):
        return "landed", "all %d files on %s match the change's content" % (len(paths), at)
    if as_head:
        return "unknown", "%d of %d files on %s match, and no commit there carries the whole patch" % (as_head, len(paths), at)
    return "not-landed", "neither its commits, its patch nor its content is on " + at


def remote_fresh(repo, default):
    """None when the local copy of default is the remote's tip, else why that is not known."""
    m = re.match(r"(?:refs/remotes/)?([^/]+)/(.+)$", default)
    if not m or m.group(1) not in repo.out("remote").split():
        return "%s is not a remote branch, so the remote was not consulted" % default
    p = run(["git", "ls-remote", m.group(1), "refs/heads/" + m.group(2)], repo.path)
    if p.returncode or not p.stdout:
        return "the remote could not be read"
    if p.stdout.decode().split()[0] != repo.sha(default):
        return "the local copy of %s is behind the remote; fetch first" % default
    return None


def default_branch(repo, offline):
    """origin's default branch as origin/<name>, or None when that cannot be learned."""
    if not offline:
        p = run(["git", "ls-remote", "--symref", "origin", "HEAD"], repo.path)
        m = re.match(r"ref: refs/heads/(\S+)\s", p.stdout.decode(errors="replace"))
        return "origin/" + m.group(1) if m else None
    p = run(["git", "symbolic-ref", "refs/remotes/origin/HEAD"], repo.path)
    return p.stdout.decode().strip().replace("refs/remotes/", "", 1) or None


def gh_pr(repo, n):
    p = run(["gh", "pr", "view", str(n), "--json", "url,state,headRefOid,reviews,statusCheckRollup,author"], repo.path)
    if p.returncode:
        raise Bad("gh pr view %s: %s" % (n, p.stderr.decode(errors="replace").strip()))
    return json.loads(p.stdout)


def facts(repo, c, offline=False):
    head = repo.sha(c["head"])
    base = repo.out("merge-base", repo.sha(c["base"]), head)
    files = numstat(repo, base, head)
    if not files:
        raise Bad("the diff is empty: base %s contains head. For a merged change give the base it was opened on" % c["base"])
    real = default_branch(repo, offline)
    default = c.get("default") or real
    if not default:
        raise Bad("the default branch is not known; give change.default")
    if real and default != real:
        raise Bad("change.default is %s but the remote's default branch is %s" % (default, real))
    state, why = landed(repo, base, head, default)
    stale = "offline: the remote was not consulted" if offline else remote_fresh(repo, default)
    if stale:
        # A commit found locally is there whatever the remote says; an absence is not established.
        why += " (%s)" % stale
        if state == "not-landed":
            state = "unknown"
    pr = None
    if c.get("pr") and not offline:
        pr = gh_pr(repo, c["pr"])
        if pr["headRefOid"] != head:
            raise Bad("head %s is not the pull request's head %s" % (head[:9], pr["headRefOid"][:9]))
    return {"base": base, "head": head, "default": default, "files": files, "landed": state, "evidence": why,
            "fresh": not stale, "confirmed": bool(real), "total": sum(a + d for _, a, d, _ in files), "pr": pr}


# ---- validation -------------------------------------------------------------

def shaped(v, t, where="data"):
    """Problems with v's type against SHAPE."""
    if isinstance(t, dict):
        if not isinstance(v, dict):
            return ["%s must be an object" % where]
        return [p for k, x in v.items() for p in (
            shaped(x, t[k], "%s.%s" % (where, k)) if k in t else ["unknown key %s in %s (a fact git supplies is never written in the data)" % (k, where)])]
    if isinstance(t, list):
        if not isinstance(v, list):
            return ["%s must be a list" % where]
        return [p for i, x in enumerate(v) for p in shaped(x, t[0], "%s[%d]" % (where, i))]
    return [] if type(v) is t else ["%s must be %s" % (where, "text" if t is str else "a whole number")]


def need(d, key, where, problems):
    v = d.get(key) if isinstance(d, dict) else None
    if not isinstance(v, str) or not v.strip():
        problems.append("%s: needs %s" % (where, key))
        return ""
    return v


def cite(repo, ref, text, where, problems):
    """'path:10-20' or 'path:10' at ref -> (path, first, last, lines)."""
    m = re.match(r"(.+):(\d+)(?:-(\d+))?$", text or "")
    if not m:
        problems.append("%s: %r is not path:line or path:first-last" % (where, text))
        return None
    path, a, b = m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))
    try:
        src = repo.lines(ref, path)
    except Bad:
        problems.append("%s: no file %s at %s" % (where, path, ref[:9]))
        return None
    if not 1 <= a <= b <= len(src):
        problems.append("%s: %s has %d lines at %s" % (where, text, len(src), ref[:9]))
        return None
    return path, a, b, src[a - 1:b]


def check_test(repo, f, t, where, problems):
    """A test is named by file and name, both present at head, plus a green CI check or a recorded run."""
    if not isinstance(t, dict):
        problems.append(where + ": tested needs test {file, name, ci or ran}")
        return ""
    path, name = need(t, "file", where, problems), need(t, "name", where, problems)
    if not (path and name):
        return ""
    try:
        if not re.search(r"(?<!\w)%s(?!\w)" % re.escape(name), "\n".join(repo.lines(f["head"], path))):
            problems.append("%s: %s does not contain %s" % (where, path, name))
    except Bad:
        problems.append("%s: no test file %s at head" % (where, path))
    by = "`%s` in `%s`" % (name, path)
    if t.get("ci"):
        if not f["pr"]:
            problems.append(where + ": ci cannot be confirmed without a pull request, online; use ran")
        else:
            hits = [x for x in f["pr"]["statusCheckRollup"] or [] if (x.get("name") or x.get("context")) == t["ci"]]
            if not hits:
                problems.append("%s: the pull request has no check named %s" % (where, t["ci"]))
            elif any((x.get("conclusion") or x.get("state")) != "SUCCESS" for x in hits):
                problems.append("%s: check %s is not green" % (where, t["ci"]))
        return by + ", CI check %s green" % t["ci"]
    if t.get("ran"):
        return by + ", run by the sheet's author: " + t["ran"]
    problems.append(where + ": tested needs ci (a check name) or ran (what was run, when, the result)")
    return by


def partition(files, buckets, problems):
    counts = {b: [0, []] for b in BUCKETS}
    used = set()
    for path, a, d, _ in files:
        exact = [(b, g) for b in BUCKETS for g in buckets.get(b, []) if g == path]
        hit = exact or [(b, g) for b in BUCKETS for g in buckets.get(b, []) if fnmatch.fnmatchcase(path, g)]
        used.update(hit)
        owners = {b for b, _ in hit}
        if len(owners) != 1:
            problems.append("buckets: %s is in %s" % (path, " and ".join(sorted(owners)) if owners else "no bucket"))
            continue
        b = owners.pop()
        counts[b][0] += a + d
        counts[b][1].append(path)
    for b in BUCKETS:
        for g in buckets.get(b, []):
            if (b, g) not in used:
                problems.append("buckets: %s in %s matches no changed file" % (g, b))
    return counts


def safe_svg(text, problems):
    if "<!" in text:
        problems.append("mechanism.svg: no doctype, comment or CDATA")
        return ""
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        problems.append("mechanism.svg: %s" % e)
        return ""
    for e in root.iter():
        tag = e.tag.split("}")[-1] if isinstance(e.tag, str) else "?"
        if tag not in SVG_TAGS:
            problems.append("mechanism.svg: <%s> is not allowed" % tag)
        e.tag = tag
        for k in e.attrib:
            if k not in SVG_ATTRS:
                problems.append("mechanism.svg: attribute %s is not allowed" % k)
        for c in set(e.get("class", "").split()) - SVG_CLASSES:
            problems.append("mechanism.svg: class %s is not allowed (have %s)" % (c, ", ".join(sorted(SVG_CLASSES))))
    if root.tag != "svg" or not root.get("viewBox"):
        problems.append("mechanism.svg: needs an <svg> with a viewBox")
    return ET.tostring(root, encoding="unicode")


# ---- rendering --------------------------------------------------------------

def E(s):
    """Escape, then `code`."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(str(s), quote=True))


def slot(label, body, scroll=False):
    return '<section class="slot"><div class="label">%s</div><div class="body%s">%s</div></section>' % (E(label), " scroll" if scroll else "", body)


def table(heads, rows):
    return "<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % ("".join("<th>%s</th>" % E(h) for h in heads), "".join(rows))


def flag(text, cls=""):
    return '<span class="flag%s">%s</span>' % (" " + cls if cls else "", E(text))


MARK = {"checked": ("g1", "●"), "tested": ("g2", "◐"), "stated": ("g3q", "○")}
LAND = {"landed": ("Yes.", "ok", "landed"), "reverted": ("Landed, then reverted.", "", "landed, then reverted"),
        "not-landed": ("Not yet.", "quiet", "not landed"), "unknown": ("Not established.", "", "landing not established")}


def build(data, repo, f, today):
    """(html, problems). The html is meaningless when there are problems."""
    P, out = [], []
    P += shaped(data, SHAPE)
    if P:
        return "", P
    for k, v in data.items():
        if v in ([], {}, "") and k != "buckets":
            P.append("%s is empty: leave it out" % k)
    kind = data.get("kind")
    if kind not in ("alters", "preserves"):
        P.append("kind must be alters or preserves")
    pr = f["pr"]
    head = f["head"]

    # intent
    intent = data.get("intent") or {}
    src = intent.get("source")
    if src:
        ack = "Acknowledges %s, %s, %s" % tuple(need(src, k, "intent.source", P) for k in ("who", "date", "where"))
    else:
        ack = "No intent is on record"
    text = need(intent, "text", "intent", P)
    parts, rows, met = intent.get("parts") or [], [], 0
    if src and not parts:
        P.append("intent.parts: an intent on record is split into at least one part")
    if not src and parts:
        P.append("intent.parts: with no intent on record there is nothing to acknowledge; leave parts out")
    for i, p in enumerate(parts):
        w = "intent.parts[%d]" % i
        st, mark, note = p.get("status"), p.get("mark"), ""
        if st not in ("built", "already met", "not built"):
            P.append(w + ": status must be built, already met or not built")
        if mark not in MARK:
            P.append(w + ": mark must be checked, tested or stated")
            mark = "stated"
        if mark == "checked":
            c = cite(repo, head, p.get("source"), w + ".source", P)
            note = p.get("source") if c else ""
        elif mark == "tested":
            note = check_test(repo, f, p.get("test"), w, P)
        met += st in ("built", "already met")
        g, dot = MARK[mark]
        rows.append('<tr><td>%s</td><td>%s</td><td class="after%s">%s</td><td><span class="st %s">%s</span> <span class="ev %s">%s</span>%s</td></tr>' % (
            E(need(p, "need", w, P)), E(need(p, "before", w, P)), " chg" if st == "built" else "", E(need(p, "after", w, P)),
            "o" if st == "not built" else "p", E(st), g, dot, '<div class="note">%s</div>' % E(note) if note else ""))

    counts = partition(f["files"], data.get("buckets") or {}, P)
    decide = data.get("decide") or []
    if not decide:
        P.append("decide: say what is asked of the reader")
    for i, d in enumerate(decide):
        if d.get("verb") not in ("review", "record", "accept"):
            P.append("decide[%d]: verb must be review, record or accept" % i)

    # header
    state = f["landed"]
    lead, lcls, lflag = LAND[state]
    merged = pr and pr["state"] == "MERGED"
    if state == "landed" and not f["confirmed"]:
        lead, lcls, lflag = "On %s." % f["default"], "quiet", "on %s, not confirmed as default" % f["default"]
    alarm = state in ("reverted", "unknown") or (state == "not-landed" and merged)
    if state == "not-landed" and merged:
        lead, lcls, lflag = "No. The pull request says MERGED.", "", "MERGED, not on default"
    flags = [flag("ACK: %d of %d met" % (met, len(parts)), "ok" if met == len(parts) else "crit") if parts else flag("no intent on record", "crit"),
             flag(lflag, "crit" if alarm else "ok" if state == "landed" and f["confirmed"] else "")]
    if data.get("widens"):
        flags.append(flag(data["widens"], "chg"))
    if pr:
        who = {r["author"]["login"] for r in pr["reviews"] if r.get("author") and r["author"]["login"] != (pr.get("author") or {}).get("login")
               and not r["author"]["login"].endswith("[bot]") and r.get("state") != "PENDING"}
        flags.append(flag("reviewers on record: %d" % len(who)))
    else:
        flags.append(flag("reviews not checked"))
    flags.append(flag("needs you: %d" % len(decide), "crit" if decide else ""))
    kicker = E(ack) + " · " + E(data.get("class") or ("behaviour-preserving" if kind == "preserves" else "behaviour-altering"))
    if pr:
        kicker += ' · <a href="%s">PR %s</a>' % (E(pr["url"]), E(data["change"]["pr"]))
    how = '<p class="how">Why: %s</p>' % E(intent["why"]) if intent.get("why") else ""
    out.append('<header><div class="kicker">%s</div><h1>%s</h1>%s<div class="flags">%s</div></header>' % (kicker, E(text), how, "".join(flags)))
    if rows:
        out.append(slot("Intent met?", table(("The intent needs", "Before", "With this change", ""), rows), True))
    if data.get("decisions"):
        out.append(slot("Decisions", '<p class="note" style="margin:0 0 4px">Choices the intent did not dictate.</p><ul class="tight">%s</ul>' % "".join(
            "<li>%s <span class=\"note\">Ruled out: %s</span></li>" % (E(need(d, "choice", "decisions[%d]" % i, P)), E(need(d, "ruled_out", "decisions[%d]" % i, P)))
            for i, d in enumerate(data["decisions"]))))
    out.append(slot("Landed?", '<div class="landed %s"><strong>%s</strong> %s <span class="ev %s">%s</span></div>' % (
        lcls, E(lead), E(f["evidence"]), *(("g1", "●") if f["fresh"] else ("g3q", "○")))))

    if data.get("behaviour"):
        rows = []
        for i, b in enumerate(data["behaviour"]):
            w = "behaviour[%d]" % i
            x, y = need(b, "before", w, P), need(b, "after", w, P)
            rows.append('<tr%s><td>%s</td><td>%s</td><td class="after%s">%s</td></tr>' % (
                ' class="same"' if x == y else "", E(need(b, "case", w, P)), E(x), "" if x == y else " chg", E(y)))
        if all(b.get("before") != b.get("after") for b in data["behaviour"]):
            P.append("behaviour: include a case that must not change (before equal to after)")
        out.append(slot("Behaviour", table(("Case", "Before", "After"), rows), True))
    elif kind == "alters":
        P.append("behaviour: a change that alters behaviour shows cases before and after")

    if data.get("mechanism"):
        m = data["mechanism"]
        alt = need(m, "alt", "mechanism", P)
        out.append(slot("Mechanism", '<div role="img" aria-label="%s">%s</div>' % (E(alt), safe_svg(m.get("svg") or "", P)), True))

    total = f["total"]
    s = sum(n for n, _ in counts.values())
    if s != total and not P:
        P.append("buckets: %d lines of %d" % (s, total))
    bar = "".join('<span class="seg-%s" style="width:%.3f%%"></span>' % (b[0], 100.0 * n / total) for b, (n, _) in counts.items() if n)
    legend = "".join("<span><b>%d</b> %s%s</span>" % (n, E(NAMES.get(b, b)), ", %d file%s" % (len(fs), "s" * (len(fs) != 1)))
                     for b, (n, fs) in counts.items() if fs)
    binary = sum(x[3] for x in f["files"])
    out.append(slot("Shape", '<div class="bar" role="img" aria-label="%d changed lines by kind">%s</div><div class="legend">%s<span class="note">sum %d of %d changed lines%s</span></div>' % (
        total, bar, legend, s, total, "; %d binary files, no line count" % binary if binary else "")))

    if data.get("read"):
        items, n = [], 0
        for i, r in enumerate(data["read"]):
            w = "read[%d]" % i
            c = cite(repo, head, r.get("lines"), w, P)
            why = need(r, "why", w, P)
            if c:
                n += len(c[3])
                items.append('<details><summary><span class="where">%s</span> <span class="why">%s</span></summary><pre>%s</pre></details>' % (
                    E(r["lines"]), E(why), html.escape("\n".join(c[3]))))
        out.append(slot("Read these", "".join(items) + '<p class="note">%d line%s to read, as at <code>%s</code>.</p>' % (n, "s" * (n != 1), head[:9])))
    if data.get("surface"):
        out.append('<section class="slot"><div class="label">Surface</div><div class="body surface">%s</div></section>' % "".join(
            '<div class="%s"><span class="k">%s</span>%s</div>' % ("hit" if a.get("change") else "none", E(need(a, "area", "surface[%d]" % i, P)), E(a.get("change") or "unchanged"))
            for i, a in enumerate(data["surface"])))

    # obligations, or the comparison run
    opens = []
    if kind == "preserves":
        v = data.get("validation")
        if data.get("obligations"):
            P.append("obligations: a behaviour-preserving change has validation instead")
        if not v:
            opens.append("no comparison run of old against new is on record")
            body = '<span class="st o">open</span> ' + E(opens[0])
        else:
            vals = [need(v, k, "validation", P) for k in ("command", "inputs", "old", "new", "result")]
            if type(v.get("differences")) is not int:
                P.append("validation: differences must be a count")
            elif v["differences"]:
                opens.append("%d differences between old and new" % v["differences"])
            body = table(("Run", "Inputs", "Old", "New", "Result"), ["<tr>%s</tr>" % "".join("<td>%s</td>" % E(x) for x in vals)])
            body += '<p class="note"><span class="st %s">%s differences</span>, as reported by the sheet\'s author</p>' % ("o" if opens else "i", E(v.get("differences")))
        out.append(slot("Validation", body, True))
    else:
        if data.get("validation"):
            P.append("validation: for a behaviour-preserving change only")
        rows = []
        if not data.get("obligations"):
            P.append("obligations: state at least one claim")
        for i, o in enumerate(data.get("obligations") or []):
            w, st, by = "obligations[%d]" % i, o.get("status"), ""
            claim = need(o, "claim", w, P)
            if st == "proved":
                by = "%s; compared against %s" % (need(o, "run", w, P), need(o, "reference", w, P))
            elif st == "tested":
                by = check_test(repo, f, o.get("test"), w, P)
            elif st == "inspected":
                by = o.get("lines") if cite(repo, head, o.get("lines"), w, P) else ""
            elif st == "open":
                by = need(o, "missing", w, P)
                opens.append(claim)
            else:
                P.append(w + ": status must be proved, tested, inspected or open")
            rows.append('<tr><td>%s</td><td><span class="st %s">%s</span></td><td>%s</td></tr>' % (E(claim), (st or "o")[0], E(st), E(by)))
        out.append(slot("Obligations", table(("The change must show that", "Status", "By"), rows) +
            '<p class="note" style="margin:6px 0 0"><span class="st p">proved</span>: a machine compared against a reference, as reported · <span class="st t">tested</span>: a named test and a green check or a recorded run; test body not read · <span class="st i">inspected</span>: the lines were read · <span class="st o">open</span>: not shown by anything</p>', True))
    if opens:
        out[0] = out[0].replace("</div></header>", flag("open: %d" % len(opens), "crit") + "</div></header>")
    ck = data.get("check") or {}
    qa = [("Is the intent right?", ck.get("intent") or (ack + ".")), ("Did it land?", "%s %s" % (lead, f["evidence"])),
          ("What could break?", "; ".join(filter(None, [ck.get("break"), "open: " + "; ".join(opens) if opens else ""])) or "Nothing is recorded as open."),
          ("What must I do?", "; ".join("%s %s" % (d.get("verb"), d.get("what")) for d in decide))]
    out.append(slot("Check yourself", '<p class="note" style="margin:0 0 4px">From memory, before you decide. Write an answer to compare it. Nothing you write is saved or sent.</p>' +
                    "".join('<div class="ask"><label for="q%d">%s</label><textarea id="q%d" rows="2"></textarea><button type="button" disabled aria-controls="a%d">Compare</button><p id="a%d" hidden>%s</p></div>' % (
                        i, E(q), i, i, i, E(a)) for i, (q, a) in enumerate(qa)) + ASK))
    out.append(slot("Decide", '<ul class="tight">%s</ul>' % "".join("<li><strong>%s</strong> %s</li>" % (
        E(str(d.get("verb")).capitalize()), E(need(d, "what", "decide[%d]" % i, P))) for i, d in enumerate(decide))))
    out.append('<footer class="note"><span class="ev g1">●</span> cited lines exist, or git was asked · <span class="ev g2">◐</span> a named test, with a green check or a recorded run · '
               '<span class="ev g3q">○</span> the author\'s statement only. Whether a citation supports its claim is the reader\'s to judge. Built %s from <code>%s</code>..<code>%s</code>.</footer>' % (
                   today, f["base"][:9], head[:9]))
    title = "Change Sheet PR %s" % data["change"]["pr"] if data["change"].get("pr") else "Change Sheet " + head[:9]
    with open(os.path.join(ASSETS, "change-sheet.css"), encoding="utf-8") as h:
        css = h.read()
    page = ('<title>%s</title>\n<meta charset="utf-8"><meta name="claude:viewport-fit-sides" content="cover">\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">\n'
            '<style>\n%s</style>\n<div class="sheet">\n%s\n</div>\n') % (E(title), css, "\n".join(out))
    return page, P


# ---- pull request description ------------------------------------------------

def M(s):
    """Escape for GitHub Markdown on one line, keeping `code`. It must not notify anyone, close an issue, or add an image."""
    out = []
    for i, part in enumerate(re.split(r"`([^`]+)`", " ".join(str(s).split()))):
        if i % 2:
            out.append("`%s`" % part)
        else:
            part = re.sub(r"([\\*_\[\]~|`])", r"\\\1", part)
            part = part.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            # "fixes #1" in a pull request body closes the issue on merge; the text should only link it.
            part = re.sub(r"(?i)\b(cl|fi|re)(?=(?:ose[sd]?|x(?:es|ed)?|solve[sd]?):?\s+\S*(?:#\d|GH-\d|/issues/\d))", "\\1\u200b", part)
            part = part.replace("$", "<span>$</span>")
            part = re.sub(r"^([#+\-]|\d+[.)])", r"\\\1", part)
            out.append(re.sub(r"@(?=\w)", "@\u200b", part))
    return "".join(out)


def blob_url(repo, sha, cite_text):
    """A GitHub permalink to path:first-last, or None when origin is not GitHub."""
    p = run(["git", "remote", "get-url", "origin"], repo.path)
    m = re.match(r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)([\w.-]+/[\w.-]+?)(?:\.git)?/?$", p.stdout.decode().strip())
    c = re.match(r"(.+):(\d+)(?:-(\d+))?$", cite_text)
    if not m or not c:
        return None
    return "https://github.com/%s/blob/%s/%s#L%s%s" % (m.group(1), sha, quote(c.group(1)), c.group(2), "-L" + c.group(3) if c.group(3) else "")


def describe(data, repo, f):
    """Markdown for a pull request body. Call only when build() found no problems."""
    L, head, intent = [], f["head"], data["intent"]
    src = intent.get("source")

    def at(text):
        u = blob_url(repo, head, text)
        return "[`%s`](%s)" % (text, u) if u else "`%s`" % text

    L += ["**%s**" % M(intent["text"]), ""]
    if intent.get("why"):
        L += [M(intent["why"]) + ".", ""] if not intent["why"].rstrip().endswith((".", "?", "!")) else [M(intent["why"]), ""]
    L += ["Asked by %s, %s, %s." % (M(src["who"]), M(src["date"]), M(src["where"])) if src else "No request for this is on record.", ""]
    missing = [p for p in intent.get("parts") or [] if p["status"] == "not built"]
    if missing:
        L += ["### Not built", ""] + ["- " + M(p["need"]) for p in missing] + [""]

    claims = data.get("obligations") or []
    opens = [(o["claim"], o["missing"]) for o in claims if o["status"] == "open"]
    v = data.get("validation")
    if data["kind"] == "preserves":
        if not v:
            opens.append(("Old and new behave the same", "no comparison run is on record"))
        elif v["differences"]:
            opens.append(("Old and new behave the same", "%d differences" % v["differences"]))
    L += ["### Not shown to work", ""] + (["- **%s**: %s" % (M(a), M(b)) for a, b in opens] or ["Nothing is recorded as open."]) + [""]
    L += ["### What I need from you", ""] + ["- **%s** %s" % (d["verb"].capitalize(), M(d["what"])) for d in data["decide"]] + [""]

    if data.get("behaviour"):
        L += ["### What changes", ""]
        L += ["- %s: %s → %s" % (M(b["case"]), M(b["before"]), M(b["after"])) for b in data["behaviour"] if b["before"] != b["after"]]
        L += ["- Unchanged: %s" % M(b["case"]) for b in data["behaviour"] if b["before"] == b["after"]] + [""]
    hits = [a for a in data.get("surface") or [] if a.get("change")]
    if data.get("widens") or hits:
        L += ["### Beyond this change", ""] + (["- " + M(data["widens"])] if data.get("widens") else []) + ["- **%s**: %s" % (M(a["area"]), M(a["change"])) for a in hits] + [""]
    if data.get("read"):
        L += ["### Where the judgment is", ""] + ["- %s %s" % (at(r["lines"]), M(r["why"])) for r in data["read"]] + [""]

    held = [o for o in claims if o["status"] != "open"]
    if held or v:
        n = {s: sum(o["status"] == s for o in held) for s in ("proved", "tested", "inspected")}
        what = ", ".join("%d %s" % (k, s) for s, k in n.items() if k) or "one comparison run"
        L += ["<details><summary>What supports the rest: %s</summary>" % what, ""]
        for o in held:
            by = at(o["lines"]) if o["status"] == "inspected" else "%s in `%s`%s" % (
                "`%s`" % o["test"]["name"], o["test"]["file"], ", CI check %s green when written" % M(o["test"]["ci"]) if o["test"].get("ci") else ", run by the author: " + M(o["test"]["ran"])) if o["status"] == "tested" else "%s, against %s" % (M(o["run"]), M(o["reference"]))
            L.append("- %s: %s, %s" % (M(o["claim"]), o["status"], by))
        if v:
            L.append("- Ran %s on %s, %s against %s: %s, %d differences, as reported by the author" % tuple([M(v[k]) for k in ("command", "inputs", "old", "new", "result")] + [v["differences"]]))
        L += ["", "</details>", ""]
    counts = partition(f["files"], data["buckets"], [])
    L.append("<sub>%d changed lines: %s. Counted from git at %s; a later push makes this out of date. Cited lines and test names exist; whether they support a claim is yours to judge.</sub>" % (
        f["total"], ", ".join("%d %s" % (k, NAMES.get(b, b)) for b, (k, fs) in counts.items() if fs), head[:9]))
    return "\n".join(L) + "\n"


def stamp(page, raw):
    return page + "<!-- change-sheet data %s page %s -->\n" % (hashlib.sha256(raw).hexdigest(), hashlib.sha256(page.encode()).hexdigest())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("facts")
    a.add_argument("--repo", default=".")
    for k in ("base", "head"):
        a.add_argument("--" + k, required=True)
    a.add_argument("--default")
    a.add_argument("--pr")
    b = sub.add_parser("build")
    b.add_argument("data")
    b.add_argument("-o", "--out")
    b.add_argument("--repo", help="override change.repo, when the clone is somewhere else")
    d = sub.add_parser("describe")
    d.add_argument("data")
    d.add_argument("-o", "--out")
    d.add_argument("--repo", help="override change.repo")
    for x in (a, b, d):
        x.add_argument("--offline", action="store_true", help="do not consult the remote or gh; the sheet says so")
    v = sub.add_parser("verify")
    v.add_argument("data")
    v.add_argument("page")
    n = ap.parse_args(argv)
    try:
        if n.cmd == "facts":
            f = facts(Repo(n.repo), {"base": n.base, "head": n.head, "default": n.default, "pr": n.pr}, n.offline)
            f["files"] = [{"path": p, "added": x, "deleted": y, "binary": z} for p, x, y, z in f["files"]]
            print(json.dumps(f, indent=1))
            return 0
        with open(n.data, "rb") as h:
            raw = h.read()
        if n.cmd == "verify":
            with open(n.page, encoding="utf-8", newline="") as h:
                page = h.read()
            m = re.search(r"<!-- change-sheet data (\w+) page (\w+) -->\n\Z", page)
            bad = []
            if not m:
                bad.append("the page has no stamp")
            else:
                if m.group(1) != hashlib.sha256(raw).hexdigest():
                    bad.append("the page was built from other data")
                if m.group(2) != hashlib.sha256(page[:m.start()].encode()).hexdigest():
                    bad.append("the page was edited after it was built")
            print("\n".join("PROBLEM: " + x for x in bad) or "page matches its data")
            return 1 if bad else 0
        data = json.loads(raw)
        bad = shaped(data, SHAPE)
        if bad:
            raise Bad("\nPROBLEM: ".join(bad))
        if not {"base", "head"} <= set(data.get("change", {})):
            raise Bad("change needs base and head")
        c = data["change"]
        path = n.repo or os.path.join(os.path.dirname(os.path.abspath(n.data)), c.get("repo", "."))
        repo = Repo(path)
        f = facts(repo, c, n.offline)
        page, problems = build(data, repo, f, datetime.date.today().isoformat())
    except (Bad, OSError, ValueError) as e:
        print("PROBLEM: %s" % e)
        return 1
    if problems:
        print("\n".join("PROBLEM: " + p for p in problems))
        print("nothing written: %d problems" % len(problems))
        return 1
    if n.cmd == "describe":
        body = describe(data, repo, f)
        if not n.out:
            sys.stdout.write(body)
            return 0
        with open(n.out, "w", encoding="utf-8", newline="") as h:
            h.write(body)
        print("wrote %s; %d words; %d lines changed" % (n.out, len(body.split()), f["total"]))
        return 0
    out = n.out or os.path.splitext(n.data)[0] + ".html"
    with open(out, "w", encoding="utf-8", newline="") as h:
        h.write(stamp(page, raw))
    print("wrote %s; %s; %d lines changed" % (out, f["landed"], f["total"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
