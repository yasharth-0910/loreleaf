"""Offline tests for the course tool. Standard library only: python -m unittest discover -s tests"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "loreleaf"
TOOL = SKILL / "scripts" / "learn.py"
sys.path.insert(0, str(TOOL.parent))
sys.dont_write_bytecode = True
import learn  # noqa: E402


def run(*args, stdin=None):
    r = subprocess.run([sys.executable, "-B", str(TOOL), *map(str, args)], capture_output=True, text=True, encoding="utf-8", input=stdin, timeout=300)
    return r.returncode, r.stdout + r.stderr


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t.t", "-c", "core.autocrlf=false", *args], cwd=cwd, check=True, capture_output=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def example(self, name, to=None):
        d = self.tmp / (to or name)
        shutil.copytree(SKILL / "examples" / name, d)
        return d

    def edit(self, path, old, new):
        s = path.read_text(encoding="utf-8")
        self.assertIn(old, s)
        path.write_text(s.replace(old, new, 1), encoding="utf-8")


class Build(Base):
    def test_examples_build(self):
        for name in ("docker", "mitt"):
            d = self.example(name)
            code, out = run("build", d)
            self.assertEqual(code, 0, out)
            self.assertIn("course.html", out)

    def test_page_is_one_file_and_loads_nothing(self):
        d = self.example("mitt")
        run("build", d)
        html = (d / "course.html").read_text(encoding="utf-8")
        self.assertNotRegex(html, r"<(script|link|img|iframe)[^>]+(src|href)\s*=\s*[\"']?https?:")
        self.assertNotRegex(html, r"\b(fetch|XMLHttpRequest|sendBeacon|WebSocket)\s*\(")
        self.assertNotIn("@import", html)

    def test_refuses_two_right_answers(self):
        d = self.example("docker")
        self.edit(next((d / "lessons").glob("*.md")), "- [ ] ", "- [x] ")
        code, out = run("build", d)
        self.assertNotEqual(code, 0)
        self.assertIn("exactly one [x]", out)
        self.assertFalse((d / "course.html").exists())

    def test_refuses_thin_lesson(self):
        d = self.example("docker")
        f = next((d / "lessons").glob("*.md"))
        f.write_text(re.sub(r"```(picture|recap)\b.*?\n```\n", "", f.read_text(encoding="utf-8"), flags=re.S), encoding="utf-8")
        code, out = run("build", d)
        self.assertNotEqual(code, 0)
        self.assertIn("is thin", out)

    def test_refuses_word_without_meaning(self):
        d = self.example("docker")
        self.edit(next((d / "lessons").glob("*.md")), "terms: image", "terms: orchestration, image")
        code, out = run("build", d)
        self.assertNotEqual(code, 0)
        self.assertIn("orchestration", out)

    def test_code_must_match_the_real_file(self):
        repo = self.tmp / "repo"
        repo.mkdir()
        (repo / "a.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8", newline="") if sys.version_info >= (3, 10) else (repo / "a.py").write_bytes(b"def add(a, b):\n    return a + b\n")
        git(repo, "init", "-q")
        git(repo, "add", ".")
        git(repo, "commit", "-qm", "x")
        code, snip = run("snip", f"{repo / 'a.py'}:1-2")
        self.assertEqual(code, 0, snip)
        d = self.example("docker")
        c = json.loads((d / "course.json").read_text(encoding="utf-8"))
        c["sources"] = [str(repo)]
        (d / "course.json").write_text(json.dumps(c), encoding="utf-8")
        f = next((d / "lessons").glob("*.md"))
        text = f.read_text(encoding="utf-8")
        f.write_text(text + "\n" + snip, encoding="utf-8")
        code, out = run("build", d)
        self.assertEqual(code, 0, out)
        self.assertIn("1 match the real file", out)
        f.write_text(text + "\n" + snip.replace("a + b", "a - b"), encoding="utf-8")
        code, out = run("build", d)
        self.assertNotEqual(code, 0)
        self.assertIn("code differs from the real file", out)


class Theme(Base):
    def test_refuses_course_without_theme(self):
        d = self.example("docker")
        shutil.rmtree(d / "theme")
        code, out = run("build", d)
        self.assertNotEqual(code, 0)
        self.assertIn("no look of its own", out)

    def test_refuses_lookalike(self):
        self.example("docker")
        code, out = run("build", self.example("docker", "copycat"))
        self.assertNotEqual(code, 0)
        for part in ("motif", "lettering", "colours are too close"):
            self.assertIn(part, out)

    def test_refuses_unreadable_colours(self):
        d = self.example("docker")
        t = json.loads((d / "theme/theme.json").read_text(encoding="utf-8"))
        t["colors"]["light"]["ink"] = "#c0c8cc"
        (d / "theme/theme.json").write_text(json.dumps(t), encoding="utf-8")
        code, out = run("build", d)
        self.assertNotEqual(code, 0)
        self.assertIn("hard to read", out)

    def test_refuses_script_in_picture(self):
        d = self.example("docker")
        self.edit(d / "theme/mark.svg", "</svg>", "<script>alert(1)</script></svg>")
        code, out = run("build", d)
        self.assertNotEqual(code, 0)
        self.assertIn("no scripts", out)

    def test_refuses_picture_with_too_few_places(self):
        d = self.example("docker")
        c = json.loads((d / "course.json").read_text(encoding="utf-8"))
        c["phases"][-1]["lessons"].append({"id": 9, "title": "One more", "explain": "x"})
        (d / "course.json").write_text(json.dumps(c), encoding="utf-8")
        code, out = run("build", d)
        self.assertNotEqual(code, 0)
        self.assertIn("room for 8 lessons", out)


class Folders(Base):
    def test_init_refuses_inside_a_git_repo(self):
        git(self.tmp, "init", "-q")
        code, out = run("init", self.tmp / "course", "--name", "X")
        self.assertNotEqual(code, 0)
        self.assertIn("inside a git repo", out)

    def test_scan_leaves_secrets_out(self):
        src = self.tmp / "src"
        for f in ("README.md", "private/plan.md", "secrets/a.md", ".env.local", "api-credentials.md", "server.key"):
            (src / f).parent.mkdir(parents=True, exist_ok=True)
            (src / f).write_text("x", encoding="utf-8")
        code, out = run("scan", self.tmp / "c", "--src", src)
        self.assertEqual(code, 0, out)
        self.assertIn("README.md", out)
        for hidden in ("plan.md", "a.md\n", ".env", "credentials", "server.key"):
            self.assertNotIn(hidden, out)

    def test_scan_shows_only_what_changed(self):
        src, course = self.tmp / "src", self.tmp / "c"
        src.mkdir()
        run("init", course, "--name", "X")
        (src / "one.md").write_text("1", encoding="utf-8")
        run("scan", course, "--src", src)
        (src / "two.md").write_text("22", encoding="utf-8")
        _, out = run("scan", course, "--src", src)
        self.assertIn("1 documents new or changed", out)

    def test_sheets_reads_a_workbook(self):
        x = self.tmp / "t.xlsx"
        with zipfile.ZipFile(x, "w") as z:
            z.writestr("xl/workbook.xml", '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Log" sheetId="1" r:id="rId1"/></sheets></workbook>')
            z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
            z.writestr("xl/sharedStrings.xml", '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><si><t>Decision</t></si></sst>')
            z.writestr("xl/worksheets/sheet1.xml", '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c t="s"><v>0</v></c><c><v>42</v></c></row></sheetData></worksheet>')
        code, out = run("sheets", x, "--sheet", "Log")
        self.assertEqual(code, 0, out)
        self.assertIn("Decision | 42", out)


class Reviews(Base):
    def test_right_moves_on_and_wrong_comes_back(self):
        d = self.example("docker")
        ids = [q["id"] for q in learn.questions(d)][:2]
        code, out = run("record", d, f"{ids[0]}=got", f"{ids[1]}=forgot", "L99-abcdef=got")
        self.assertEqual(code, 0, out)
        self.assertIn("recorded 2 answers", out)
        items = json.loads((d / "progress.json").read_text(encoding="utf-8"))["items"]
        self.assertEqual((items[ids[0]]["box"], items[ids[1]]["box"], items[ids[1]]["missed"]), (1, 0, 1))

    def test_paste_from_the_page(self):
        d = self.example("docker")
        first = learn.questions(d)[0]["id"]
        code, out = run("record", d, "--paste", "-", stdin=f"loreleaf results: Docker, 2026-01-05\n{first} got\n")
        self.assertEqual(code, 0, out)
        item = json.loads((d / "progress.json").read_text(encoding="utf-8"))["items"][first]
        self.assertEqual((item["last"], item["next"]), ("2026-01-05", "2026-01-06"))


@unittest.skipUnless(learn.chrome(), "no Chrome, Chromium or Edge here")
class Pdf(Base):
    def test_both_pdfs(self):
        d = self.example("mitt")
        code, out = run("build", d, "--pdf")
        self.assertEqual(code, 0, out)
        self.assertNotIn("FAILED", out)
        for name in ("mitt-guide.pdf", "mitt-cheatsheet.pdf"):
            self.assertTrue((d / name).read_bytes().startswith(b"%PDF"))


class Package(unittest.TestCase):
    def test_versions_agree(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        codex = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual({plugin["version"], market["plugins"][0]["version"], codex["version"]}, {plugin["version"]})
        self.assertIn(f"## {plugin['version']}", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))

    def test_skill_header(self):
        head = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
        self.assertIn("name: loreleaf", head)
        self.assertLessEqual(len(re.search(r"description: (.*)", head)[1]), 1024)

    def test_every_font_has_its_licence(self):
        text = (SKILL / "assets/fonts/LICENSES.txt").read_text(encoding="utf-8")
        for f in (SKILL / "assets/fonts/title").glob("*.woff2"):
            self.assertIn(f"=== {f.stem}", text)


if __name__ == "__main__":
    unittest.main()
