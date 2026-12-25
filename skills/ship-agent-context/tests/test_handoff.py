"""Tests for the hand-off parts of scripts/agent_context.py, run against a small scratch repository built in setUp."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "scripts", "agent_context.py")
FAKE_GH = os.path.join(HERE, "fake_gh.py")
TODAY = "2026-11-09"

HEADINGS = ["## Goal", "## State when written", "## What is done", "## What is left, in order", "## What the user asked for",
            "## Not verified"]
FRONTMATTER = ("---\ntype: status\nstatus: active\ncreated: 2026-11-09\nupdated: 2026-11-09\n"
               "summary: Delimiter option for the export, half done\nbranch: feature/x\ndone_when: pending\n---\n\n"
               "# Delimiter option for the export\n\n")


class Base(unittest.TestCase):
    """A repository with one commit on `origin/main`, docs/agent/ committed on `main`, and `feature/x` checked out."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(self.repo, "src"))
        self.env = {k: v for k, v in os.environ.items() if k not in ("CI", "GITHUB_ACTIONS")}
        self.env.update(AGENT_CONTEXT_GH=FAKE_GH, AGENT_CONTEXT_TODAY=TODAY)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Sam Okafor")
        self.git("config", "user.email", "sam@example.test")
        with open(os.path.join(self.repo, "src", "app.py"), "w") as f:
            f.write("def main():\n    return 0\n")
        self.git("add", "src/app.py")
        self.git("commit", "-qm", "Add the app")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.ok("init")
        self.git("add", "docs/agent")
        self.git("commit", "-qm", "Add docs/agent")
        self.git("checkout", "-q", "-b", "feature/x")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_script(self, *args, env=None, cwd=None):
        e = dict(self.env)
        e.update(env or {})
        return subprocess.run([sys.executable, SCRIPT] + list(args), cwd=cwd or self.repo, capture_output=True, text=True, env=e)

    def ok(self, *args, **kw):
        p = self.run_script(*args, **kw)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout

    def path(self, *parts):
        return os.path.join(self.repo, "docs", "agent", *parts)

    def read(self, *parts):
        with open(self.path(*parts)) as f:
            return f.read()

    def write(self, rel, text):
        full = self.path(rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)

    def git(self, *args, check=True):
        p = subprocess.run(["git"] + list(args), cwd=self.repo, capture_output=True, text=True)
        if check:
            self.assertEqual(p.returncode, 0, "git %s\n%s" % (" ".join(args), p.stdout + p.stderr))
        return p


class Template(Base):
    def test_new_status_without_a_body_writes_the_six_sections(self):
        out = self.ok("new", "status", "x", "--title", "X")
        self.assertIn("docs/agent/status/x.md from the template", out)
        note = self.read("status", "x.md")
        self.assertIn("created: 2026-11-09\n", note)
        self.assertIn("branch: feature/x\ndone_when: pending\n", note)
        sections = [s.splitlines() for s in note.split("\n# X\n\n", 1)[1].rstrip("\n").split("\n\n")]
        self.assertEqual([s[0] for s in sections], HEADINGS)
        goal, state, done, left, asked, unverified = [s[1:] for s in sections]
        for guidance in (goal, done, left, asked, unverified):
            self.assertEqual(len(guidance), 1, guidance)  # one line under the heading
            self.assertFalse(guidance[0].startswith(("#", "<!--")), guidance)
        self.assertIn("in the user's terms", goal[0])
        self.assertIn("evidence", done[0])
        self.assertTrue(left[0].startswith("1. "), left)
        for word in ("the file", "the change", "the command"):
            self.assertIn(word, left[0])
        self.assertIn("facts about the work", asked[0])
        self.assertIn("standing rules", asked[0])
        self.assertIn("not checked", unverified[0])
        self.assertIn("summary of the session", unverified[0])
        self.assertIn("`None.` only if everything was checked", unverified[0])
        self.assertEqual(len(state), 3, state)
        self.assertEqual((state[0], state[2]), ("<!-- state:begin -->", "<!-- state:end -->"))
        placeholder = state[1]
        self.assertNotIn("<!--", placeholder)  # plain text, so `check` still sees it in a note that was never sealed
        self.assertNotIn("-->", placeholder)
        self.assertIn("Not sealed yet", placeholder)
        self.assertIn("`agent_context.py handoff` fills this in from git", placeholder)

    def test_check_warns_that_a_fresh_status_note_still_has_template_text(self):
        self.ok("new", "status", "x", "--title", "X")
        p = self.run_script("check", "x")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("warning: docs/agent/status/x.md: still has template text", p.stdout)
        self.assertIn("Checked 1 note(s) and the index: 0 errors, 1 warnings.", p.stdout)

    def test_a_filled_in_note_that_keeps_the_marker_lines_gets_no_template_warning(self):
        self.write("status/delimiter.md", FRONTMATTER + (
            "## Goal\nA tab-separated export, because the finance import takes tab-separated files.\n\n"
            "## State when written\n<!-- state:begin -->\n- Branch: `feature/x` (default branch `main`)\n<!-- state:end -->\n\n"
            "## What is done\n- `main()` in `src/app.py` returns 0; `python3 -m unittest` ran 3 tests, all passing.\n\n"
            "## What is left, in order\n1. In `src/app.py`, pass `delimiter` to the writer; `python3 -m unittest` shows it worked.\n\n"
            "## What the user asked for\n- No new dependency.\n\n"
            "## Not verified\nNone.\n"))
        self.ok("index")
        out = self.ok("check", "delimiter")
        self.assertNotIn("template text", out)
        self.assertIn("Checked 1 note(s) and the index: 0 errors, 0 warnings.", out)

    def test_a_note_with_only_the_three_old_headings_gets_no_new_warning(self):
        # What `new status` wrote before the six sections, and the same note filled in.
        self.write("status/bare.md", FRONTMATTER + "## What is done\n\n## What is left, in order\n\n## What the next person needs to know\n")
        self.write("status/filled.md", FRONTMATTER + (
            "## What is done\n- `main()` in `src/app.py` returns 0.\n\n"
            "## What is left, in order\n1. Pass `delimiter` to the writer.\n\n"
            "## What the next person needs to know\n- The finance import takes tab-separated files.\n"))
        self.ok("index")
        for name in ("bare", "filled"):
            with self.subTest(note=name):
                self.assertIn("Checked 1 note(s) and the index: 0 errors, 0 warnings.", self.ok("check", name))


if __name__ == "__main__":
    unittest.main()
