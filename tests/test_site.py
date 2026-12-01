import os, subprocess, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Site(unittest.TestCase):
    def test_generated_files_are_in_step(self):
        for t in ("build_site.py", "sync_references.py"):
            p = subprocess.run([sys.executable, os.path.join(ROOT, "tools", t), "--check"], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stdout)

    def test_no_answer_key_or_overlay_is_published(self):
        for d, _, fs in os.walk(os.path.join(ROOT, "docs")):
            for f in fs:
                self.assertNotIn(f, ("key.json", "rules.md"))
