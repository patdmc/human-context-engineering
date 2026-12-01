"""python3 -m unittest discover tests"""
import contextlib, copy, importlib.util, io, json, os, subprocess, tempfile, unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sheet", os.path.join(HERE, "../plugin/skills/change-sheet/assets/sheet.py"))
sheet = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sheet)


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = t.name
        self.git("init", "-q", "-b", "main")
        self.write("app.py", "def f():\n    return 1\n")
        self.write("other.py", "a = 1\nb = 2\nc = 3\n")
        self.base = self.commit("base")
        self.git("checkout", "-q", "-b", "work")
        self.write("app.py", "def f():\n    return 2 < 3\n")
        self.write("test_app.py", "def test_f():\n    assert True\n")
        self.head = self.commit("change")

    def git(self, *a):
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
        return subprocess.run(("git", "-c", "user.name=t", "-c", "user.email=t@example.invalid") + a, cwd=self.d,
                              check=True, capture_output=True, text=True, env=env).stdout.strip()

    def write(self, p, s):
        with open(os.path.join(self.d, p), "w") as h:
            h.write(s)

    def commit(self, m):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", m)
        return self.git("rev-parse", "HEAD")

    def state(self):
        r = sheet.Repo(self.d)
        return sheet.landed(r, self.base, self.head, "main")[0]

    def on_main(self):
        self.git("checkout", "-q", "main")


class Landed(Base):
    def test_not_landed(self):
        self.assertEqual(self.state(), "not-landed")

    def test_merge(self):
        self.on_main(); self.git("merge", "-q", "--no-ff", "work", "-m", "m")
        self.assertEqual(self.state(), "landed")

    def test_squash(self):
        self.on_main(); self.git("merge", "-q", "--squash", "work"); self.commit("squashed")
        self.assertEqual(self.state(), "landed")

    def test_squash_of_two_commits_then_files_edited(self):
        self.write("app.py", "def f():\n    return 22\n"); self.head = self.commit("second")
        self.on_main(); self.git("merge", "-q", "--squash", "work"); self.commit("squashed")
        self.write("app.py", "def f():\n    return 99\n"); self.write("test_app.py", "x = 1\n"); self.commit("later")
        self.assertEqual(self.state(), "landed")

    def test_rebase(self):
        self.write("other.py", "a = 9\nb = 2\nc = 3\n"); self.head = self.commit("second")
        self.on_main(); self.write("new.py", "1\n"); self.commit("unrelated")
        self.git("cherry-pick", "work~1", "work")
        self.write("app.py", "later\n"); self.commit("later")
        self.assertEqual(self.state(), "landed")

    def test_reverted(self):
        self.on_main(); self.git("merge", "-q", "--no-ff", "work", "-m", "m"); self.git("revert", "--no-edit", "-m", "1", "HEAD")
        self.assertEqual(self.state(), "reverted")

    def test_partial_is_unknown(self):
        self.on_main(); self.git("checkout", "work", "--", "app.py"); self.commit("half")
        self.assertEqual(self.state(), "unknown")

    def test_same_words_at_another_indent_is_not_the_patch(self):
        self.on_main()
        self.write("app.py", "def f():\n    if c:\n        x = 1\n    y = 2\n"); self.base = self.commit("b")
        self.git("checkout", "-q", "-b", "w2")
        self.write("app.py", "def f():\n    if c:\n        x = 1\n        z = 3\n    y = 2\n"); self.head = self.commit("in")
        self.on_main(); self.write("app.py", "def f():\n    if c:\n        x = 1\n    z = 3\n    y = 2\n"); self.commit("out")
        self.assertEqual(self.state(), "not-landed")

    def test_default_cannot_be_the_branch_itself(self):
        r = sheet.Repo(self.d)
        with mock.patch.object(sheet, "default_branch", return_value="main"), self.assertRaises(sheet.Bad):
            sheet.facts(r, {"base": self.base, "head": self.head, "default": "work"}, True)

    def test_stale_remote_turns_absence_into_unknown(self):
        f = sheet.facts(sheet.Repo(self.d), {"base": self.base, "head": self.head, "default": "main"})
        self.assertEqual((f["landed"], f["fresh"]), ("unknown", False))

    def test_empty_diff_refused(self):
        with self.assertRaises(sheet.Bad):
            sheet.facts(sheet.Repo(self.d), {"base": self.head, "head": self.head, "default": "main"}, True)


class Build(Base):
    def setUp(self):
        super().setUp()
        self.data = {
            "change": {"base": self.base, "head": self.head, "default": "main"}, "kind": "alters",
            "intent": {"text": "f tells <small> from large", "source": {"who": "A", "date": "2026-01-01", "where": "issue 1"},
                       "parts": [{"need": "n", "before": "b", "after": "a", "status": "built", "mark": "checked", "source": "app.py:2"},
                                 {"need": "n2", "before": "b", "after": "b", "status": "not built", "mark": "stated"}]},
            "buckets": {"judgment": ["app.py"], "tests": ["test_*.py"]},
            "behaviour": [{"case": "x", "before": "1", "after": "2"}, {"case": "y", "before": "1", "after": "1"}],
            "read": [{"lines": "app.py:1-2", "why": "w"}],
            "obligations": [{"claim": "c", "status": "tested", "test": {"file": "test_app.py", "name": "test_f", "ran": "unittest, passed"}},
                            {"claim": "d", "status": "open", "missing": "m"}],
            "decide": [{"verb": "review", "what": "it"}]}

    def go(self, d=None, f=None):
        r = sheet.Repo(self.d)
        d = d or self.data
        return sheet.build(d, r, f or sheet.facts(r, d["change"], True), "2026-01-01")

    def bad(self, text, change):
        d = copy.deepcopy(self.data)
        change(d)
        probs = self.go(d)[1]
        self.assertTrue(any(text in p for p in probs), probs)

    def test_good(self):
        page, p = self.go()
        self.assertEqual(p, [])
        self.assertIn("ACK: 1 of 2 met", page)
        self.assertIn("sum 4 of 4", page)
        self.assertIn("return 2 &lt; 3", page)
        self.assertIn("&lt;small&gt;", page)
        self.assertIn("open: 1", page)

    def test_the_reader_answers_before_the_answer_shows_and_before_deciding(self):
        page, _ = self.go()
        self.assertEqual(page.count('<button type="button" disabled'), 4)
        self.assertEqual(page.count(" hidden>"), 4)
        self.assertLess(page.index(">Check yourself<"), page.index(">Decide<"))

    def body(self, f=None):
        r = sheet.Repo(self.d)
        f = f or sheet.facts(r, self.data["change"], True)
        self.assertEqual(sheet.build(self.data, r, f, "x")[1], [])
        return sheet.describe(self.data, r, f)

    def test_description_puts_what_is_open_and_asked_before_the_rest(self):
        b = self.body()
        order = [b.index(x) for x in ("f tells", "### Not built", "### Not shown to work", "### What I need from you", "### What changes", "### Where the judgment is", "<details>")]
        self.assertEqual(order, sorted(order))
        self.assertIn("- **d**: m", b)
        self.assertIn("What supports the rest: 1 tested", b)
        self.assertIn("4 changed lines: 2 judgment, 2 tests and fixtures", b)
        self.assertNotIn("**d**", b[b.index("<details>"):])

    def test_description_neutralises_markdown_html_and_mentions(self):
        self.data["intent"]["text"] = "x\n# head <img src=q> @someone [a](http://b) **bold** `@kept`"
        self.data["decide"][0]["what"] = "![p](http://t/x.png)</details>"
        b = self.body()
        for bad in ("\n# head", "<img", "@someone", "[a](", "![p](", "**bold**", "what</details>"):
            self.assertNotIn(bad, b)
        self.assertIn("`@kept`", b)
        self.assertEqual(b.count("</details>"), 1)

    def test_description_cannot_close_an_issue(self):
        for t in ("fixes #1", "Fix: #1", "closed o/r#1", "Resolves https://github.com/o/r/issues/1", "close #1", "fixes GH-1"):
            self.assertNotRegex(sheet.M(t), r"(?i)\b(close[sd]?|fix(e[sd])?|resolve[sd]?)\b")
            self.assertIn("1", sheet.M(t))
        self.assertEqual(sheet.M("fixes the bug"), "fixes the bug")

    def test_description_says_so_when_nothing_is_open_or_asked_for(self):
        self.data["obligations"].pop()
        self.data["intent"] = {"text": "t"}
        b = self.body()
        self.assertIn("Nothing is recorded as open.", b)
        self.assertIn("No request for this is on record.", b)

    def test_description_of_a_preserving_change(self):
        self.data["kind"] = "preserves"
        del self.data["obligations"], self.data["behaviour"]
        self.assertIn("no comparison run is on record", self.body())
        self.data["validation"] = {"command": "c", "inputs": "i", "old": "1", "new": "2", "result": "r", "differences": 0}
        b = self.body()
        self.assertIn("Nothing is recorded as open.", b)
        self.assertIn("0 differences, as reported by the author", b)

    def test_description_links_to_the_commit_on_github_only(self):
        self.assertIn("`app.py:1-2` w", self.body())
        self.git("remote", "add", "origin", "git@github.com:o/r.git")
        r = sheet.Repo(self.d)
        self.assertEqual(sheet.blob_url(r, "abc", "a b.py:1-2"), "https://github.com/o/r/blob/abc/a%20b.py#L1-L2")

    def test_description_is_refused_like_the_sheet(self):
        j, o = os.path.join(self.d, "s.json"), os.path.join(self.d, "b.md")
        self.data["read"][0]["lines"] = "app.py:99"
        with open(j, "w") as h:
            json.dump(self.data, h)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sheet.main(["describe", j, "-o", o, "--offline"]), 1)
        self.assertFalse(os.path.exists(o))

    def test_refusals(self):
        for text, change in [
            ("in no bucket", lambda d: d["buckets"].pop("tests")),
            ("judgment and tests", lambda d: d["buckets"].update(judgment=["*.py"])),
            ("matches no changed file", lambda d: d["buckets"].update(docs=["*.md"])),
            ("unknown key misc", lambda d: d["buckets"].update(misc=["*"])),
            ("has 2 lines", lambda d: d["read"][0].update(lines="app.py:1-9")),
            ("no file", lambda d: d["read"][0].update(lines="gone.py:1")),
            ("does not contain", lambda d: d["obligations"][0]["test"].update(name="test_")),
            ("needs test", lambda d: d["obligations"][0].pop("test")),
            ("tested needs ci", lambda d: d["obligations"][0]["test"].pop("ran")),
            ("cannot be confirmed", lambda d: d["obligations"][0]["test"].update(ci="build")),
            ("needs missing", lambda d: d["obligations"][1].pop("missing")),
            ("status must be", lambda d: d["obligations"][1].update(status="fine")),
            ("is not path:line", lambda d: d["intent"]["parts"][0].pop("source")),
            ("must not change", lambda d: d["behaviour"].pop()),
            ("unknown key landed", lambda d: d.update(landed=True)),
            ("is empty", lambda d: d.update(surface=[])),
            ("nothing to acknowledge", lambda d: d["intent"].pop("source")),
            ("verb must be", lambda d: d["decide"][0].update(verb="consider")),
            ("<script> is not allowed", lambda d: d.update(mechanism={"alt": "a", "svg": "<svg viewBox='0 0 1 1'><script/></svg>"})),
            ("attribute onload", lambda d: d.update(mechanism={"alt": "a", "svg": "<svg viewBox='0 0 1 1' onload='x'/>"})),
        ]:
            with self.subTest(text):
                self.bad(text, change)

    def test_unconfirmed_default_never_says_yes(self):
        self.data["change"]["default"] = "work"
        page, p = self.go()
        self.assertEqual(p, [])
        self.assertNotIn("Yes.", page)
        self.assertIn("not confirmed as default", page)

    def test_wrong_types_are_problems_never_crashes(self):
        def walk(v, path=()):
            yield path
            for k, x in (v.items() if isinstance(v, dict) else enumerate(v) if isinstance(v, list) else ()):
                yield from walk(x, path + (k,))
        f = sheet.facts(sheet.Repo(self.d), self.data["change"], True)
        for path in list(walk(self.data))[1:]:
            for junk in (5.5, True, None, ["a", 5], "", {"a": 1}):
                d = copy.deepcopy(self.data)
                o = d
                for k in path[:-1]:
                    o = o[k]
                if o[path[-1]] == junk:
                    continue
                o[path[-1]] = junk
                with self.subTest(path=path, junk=junk):
                    if path == ("change", "default") or path == ("change", "base") or path == ("change", "head"):
                        sheet.build(d, sheet.Repo(self.d), f, "x")
                    else:
                        self.assertTrue(sheet.build(d, sheet.Repo(self.d), f, "x")[1])

    def test_svg_cannot_borrow_the_sheets_signals_or_declare_entities(self):
        for svg, text in (("<svg viewBox='0 0 1 1'><rect class='flag crit'/></svg>", "class crit"),
                          ("<!DOCTYPE s [<!ENTITY a 'b'>]><svg viewBox='0 0 1 1'><text>&a;</text></svg>", "no doctype")):
            self.bad(text, lambda d: d.update(mechanism={"alt": "a", "svg": svg}))

    def pr(self, state="OPEN", conclusion="SUCCESS"):
        f = sheet.facts(sheet.Repo(self.d), self.data["change"], True)
        f.update(landed="not-landed", fresh=True, confirmed=True, pr={"url": "https://example.invalid/1", "state": state, "author": {"login": "me"},
                 "reviews": [{"author": {"login": "me"}, "state": "COMMENTED"}, {"author": {"login": "you"}, "state": "APPROVED"},
                             {"author": {"login": "you"}, "state": "COMMENTED"}],
                 "statusCheckRollup": [{"name": "build", "conclusion": conclusion}]})
        self.data["change"]["pr"] = 1
        return f

    def test_merged_badge_but_not_on_default_alarms(self):
        page, p = self.go(f=self.pr("MERGED"))
        self.assertEqual(p, [])
        self.assertIn("The pull request says MERGED", page)
        self.assertIn("reviewers on record: 1", page)

    def test_red_ci_is_not_tested(self):
        f = self.pr(conclusion="FAILURE")
        self.data["obligations"][0]["test"] = {"file": "test_app.py", "name": "test_f", "ci": "build"}
        self.assertTrue(any("not green" in x for x in self.go(f=f)[1]))

    def test_pr_head_mismatch(self):
        with mock.patch.object(sheet, "gh_pr", return_value={"headRefOid": "0" * 40}), self.assertRaises(sheet.Bad):
            sheet.facts(sheet.Repo(self.d), {**self.data["change"], "pr": 1})

    def test_no_intent(self):
        self.data["intent"] = {"text": "t"}
        page, p = self.go()
        self.assertEqual(p, [])
        self.assertIn("No intent is on record", page)
        self.assertNotIn("ACK:", page)

    def test_preserving_without_comparison_is_open(self):
        self.data["kind"] = "preserves"
        del self.data["obligations"], self.data["behaviour"]
        page, p = self.go()
        self.assertEqual(p, [])
        self.assertIn("open: 1", page)

    def test_cli_writes_nothing_on_a_problem_and_verify_catches_edits(self):
        j, h = os.path.join(self.d, "s.json"), os.path.join(self.d, "s.html")
        def cli(*a):
            with contextlib.redirect_stdout(io.StringIO()):
                return sheet.main(list(a))
        def save(d):
            with open(j, "w") as o:
                json.dump(d, o)
        save({**self.data, "ack": "2 of 2"})
        self.assertEqual(cli("build", j, "--offline"), 1)
        self.assertFalse(os.path.exists(h))
        for junk in ([], "x", {"change": ["base", "head"]}, {"change": {"base": 5, "head": "x"}}):
            save(junk)
            self.assertEqual(cli("build", j, "--offline"), 1)
        self.data["intent"]["text"] = "a\rb"
        save(self.data)
        self.assertEqual(cli("build", j, "--offline"), 0)
        self.assertEqual(cli("verify", j, h), 0)
        with open(h) as o:
            s = o.read()
        with open(h, "w") as o:
            o.write(s.replace("1 of 2 met", "2 of 2 met"))
        self.assertEqual(cli("verify", j, h), 1)

    def test_rename_and_binary(self):
        self.git("checkout", "-q", "work"); self.git("mv", "other.py", "moved.py")
        with open(os.path.join(self.d, "i.bin"), "wb") as o:
            o.write(b"\0\1\2")
        self.head = self.commit("r")
        rows = {r[0]: r for r in sheet.numstat(sheet.Repo(self.d), self.base, self.head)}
        self.assertEqual(rows["moved.py"], ("moved.py", 0, 0, False))
        self.assertTrue(rows["i.bin"][3])


if __name__ == "__main__":
    unittest.main()
