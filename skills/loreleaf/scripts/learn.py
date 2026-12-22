#!/usr/bin/env python3
"""Course tool for the Loreleaf skill. Python 3.9+ standard library only.

  learn.py init DIR --name NAME [--type oss|app|service|data|coursework|topic|tool|paper|exam]
  learn.py scan DIR --src PATH [--src PATH ...]    list sources, show what changed since last scan
  learn.py sheets FILE.xlsx [--sheet NAME] [--rows N]
  learn.py snip FILE:START-END                     a code block copied from the real file
  learn.py build DIR [--pdf]                       check everything, write course.html (and the PDFs)
  learn.py due DIR [--all]                         questions to ask today
  learn.py record DIR (--paste FILE|- | ID=got|shaky|forgot ...)
  learn.py themes DIR                              looks already used next to DIR, and lettering to pick from
  learn.py status DIR                             progress, weak spots, and what the course still misses
"""
import argparse
import base64
import colorsys
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "course.html"
GAPS = [0, 1, 3, 7, 16, 35, 90]  # days until the next review, by box
SKIP_DIRS = {".git", "node_modules", "dist", "target", "__pycache__", ".next", ".venv", "venv", "site-packages",
             "thirdparty", "third_party", "vendor", "private", "secrets", ".ssh", ".aws", ".idea", ".cache"}
SECRET = re.compile(r"(^\.env)|(\.pem$)|(\.key$)|(^id_(rsa|ed25519))|(credential)|(secret)|(token\.json$)", re.I)
DOC, SHEET = {".md", ".rst", ".txt", ".docx", ".pdf", ".tex", ".ipynb"}, {".xlsx", ".csv", ".tsv"}
CODE = {".py", ".cpp", ".cc", ".c", ".h", ".hpp", ".ts", ".tsx", ".js", ".jsx", ".java", ".go", ".rs", ".sql", ".sh", ".cmake"}
DEPTH = [("a guess first", ["predict"], 1), ("an everyday picture", ["picture", "levels"], 1), ("something to look at", ["flow", "layers", "timeline", "compare", "grid", "tree", "bars", "svg", "trace", "widget"], 2),
         ("moving parts or a worked example", ["trace", "worked", "widget"], 1), ("a common mistake", ["warn"], 1), ("something to do", ["try", "worked"], 1),
         ("questions", ["quiz", "open", "worked"], 5), ("recall cards", ["card"], 3), ("a recap", ["recap"], 1), ("a spoken version", ["say"], 1)]
FIRST = re.compile(r"(readme|status|claude|agents|architecture|handoff|roadmap|decision|log|design|overview|rules|backlog)", re.I)
LANG = {".py": "python", ".cpp": "cpp", ".hpp": "cpp", ".h": "cpp", ".cc": "cpp", ".c": "c", ".ts": "ts", ".tsx": "tsx", ".js": "js", ".sh": "bash", ".sql": "sql"}


def die(msg):
    sys.exit(f"error: {msg}")


def today():
    return dt.date.today()


def load(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def save(p, data):
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def git(repo, *args):
    try:
        env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0"}
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=60, env=env)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


# ---------- init ----------
def cmd_init(a):
    d = Path(a.dir).expanduser()
    if (d / "course.json").exists():
        die(f"{d} already has a course. Continue it instead.")
    if git(d.parent if d.parent.exists() else Path.home(), "rev-parse", "--show-toplevel"):
        die("that folder is inside a git repo. Keep courses outside repos so notes never get pushed.")
    for sub in ("lessons", "cases"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    save(d / "course.json", {"name": a.name, "type": a.type, "level": "", "why": "", "created": str(today()), "phases": [], "must_cover": [], "coverage": [], "sources": []})
    (d / "glossary.md").write_text("", encoding="utf-8")
    (d / "from-chat.md").write_text("# Things decided or explained in chat that the code and notes don't say\n", encoding="utf-8")
    save(d / "progress.json", {"items": {}, "log": []})
    print(f"created {d}")


# ---------- scan ----------
def walk(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith("build") and not x.endswith(("-build", "_cache"))]
        for f in files:
            if not SECRET.search(f):
                yield Path(base) / f


def cmd_scan(a):
    d = Path(a.dir).expanduser()
    old = load(d / "scan.json", {})
    docs, repos, out = {}, {}, []
    for s in a.src:
        root = Path(s).expanduser()
        if not root.exists():
            print(f"!! missing: {root}")
            continue
        if root.is_file():
            st = root.stat()
            docs[str(root)] = f"{st.st_size}-{int(st.st_mtime)}"
            continue
        top = git(root, "rev-parse", "--show-toplevel")
        code, areas, n = Counter(), Counter(), 0
        for f in walk(root):
            n += 1
            ext = f.suffix.lower()
            if ext in CODE:
                code[ext] += 1
                rel = f.relative_to(root).parts
                areas["/".join(rel[:2]) if len(rel) > 2 else rel[0] if len(rel) > 1 else "."] += 1
            elif ext in DOC | SHEET:
                try:
                    st = f.stat()
                except OSError:
                    continue
                docs[str(f)] = f"{st.st_size}-{int(st.st_mtime)}"
            if n >= 60000:
                print(f"!! stopped at 60000 files in {root}. Scan a smaller part.")
                break
        out.append((root, n, code, areas))
        if top:
            head = git(root, "rev-parse", "HEAD")
            repos[str(root)] = {"head": head, "branch": git(root, "branch", "--show-current")}
    prev_docs, prev_repos = old.get("docs", {}), old.get("repos", {})
    for root, n, code, areas in out:
        print(f"\n## {root}  ({n} files)")
        if code:
            print("code:", ", ".join(f"{k} {v}" for k, v in code.most_common(6)))
            print("biggest areas:", ", ".join(f"{k} ({v})" for k, v in areas.most_common(12)))
        r = repos.get(str(root))
        if r:
            print(f"git: {r['branch'] or 'detached'} @ {r['head'][:10]}")
            was = prev_repos.get(str(root), {}).get("head")
            if was and was != r["head"]:
                print("new commits since last scan:\n" + (git(root, "log", "--oneline", "-15", f"{was}..HEAD") or "  (history changed)"))
    names = sorted(docs, key=lambda p: (not FIRST.search(Path(p).name), len(Path(p).parts), p))
    print(f"\n## documents: {len(docs)}. Read these first:")
    for p in names[: a.limit]:
        mark = "" if not prev_docs else " [NEW]" if p not in prev_docs else " [CHANGED]" if prev_docs[p] != docs[p] else ""
        print(f"  {int(docs[p].split('-')[0]) // 1024:>6} KB  {p}{mark}")
    if len(names) > a.limit:
        print(f"  ... {len(names) - a.limit} more (--limit to see them)")
    if prev_docs:
        ch = [p for p in names if prev_docs.get(p) != docs[p]]
        print(f"\nsince {old.get('date')}: {len(ch)} documents new or changed, {len(set(prev_docs) - set(docs))} gone")
        for p in ch[:40]:
            print("  ", p)
    if d.exists():
        save(d / "scan.json", {"date": str(today()), "docs": docs, "repos": repos})


# ---------- xlsx without openpyxl ----------
def cmd_sheets(a):
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    with zipfile.ZipFile(Path(a.file).expanduser()) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            shared = ["".join(t.text or "" for t in si.iter(f"{{{ns['m']}}}t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns)]
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        for sh in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", ns):
            name = sh.get("name")
            if a.sheet and name.lower() != a.sheet.lower():
                continue
            tgt = rels[sh.get(rid)].lstrip("/")
            rows = []
            for row in ET.fromstring(z.read(tgt if tgt.startswith("xl/") else "xl/" + tgt)).iter(f"{{{ns['m']}}}row"):
                vals = []
                for c in row:
                    v = c.find("m:v", ns)
                    t = c.get("t")
                    if t == "s" and v is not None:
                        vals.append(shared[int(v.text)])
                    elif t == "inlineStr":
                        vals.append("".join(x.text or "" for x in c.iter(f"{{{ns['m']}}}t")))
                    else:
                        vals.append(v.text if v is not None and v.text else "")
                if any(x.strip() for x in vals):
                    rows.append((row.get("r"), vals))
            print(f"\n## {name}  ({len(rows)} filled rows)")
            for r, vals in rows[: a.rows if a.sheet else 3]:
                print(f"{r}: " + " | ".join(x.replace("\n", " / ")[: 2000 if a.sheet else 60] for x in vals if x))


def cmd_snip(a):
    m = re.match(r"(.+):(\d+)-(\d+)$", a.where)
    if not m:
        die("use FILE:START-END")
    f, s, e = Path(m[1]).expanduser().resolve(), int(m[2]), int(m[3])
    lines = f.read_text(encoding="utf-8", errors="replace").split("\n")[s - 1: e]
    top = git(f.parent, "rev-parse", "--show-toplevel")
    where = f.relative_to(Path(top).resolve()).as_posix() if top else f.name
    head = git(f.parent, "rev-parse", "--short=10", "HEAD")
    pad = min((len(x) - len(x.lstrip()) for x in lines if x.strip()), default=0)
    print(f"```{LANG.get(f.suffix, 'text')} src={where}:{s}-{e}{'@' + head if head else ''}\n" + "\n".join(x[pad:] for x in lines) + "\n```")


# ---------- lesson parser ----------
def front(text, where):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        die(f"{where}: needs a --- header block")
    meta = {}
    for line in m[1].split("\n"):
        k, sep, v = line.partition(":")
        if sep:
            meta[k.strip()] = v.strip()
    return meta, text[m.end():]


def fields(body, keys):
    out, cur = {}, None
    for line in body.split("\n"):
        m = re.match(r"([A-Z]+):\s?(.*)", line)
        if m and m[1] in keys:
            cur = m[1]
            out[cur] = m[2]
        elif cur:
            out[cur] += "\n" + line
    return {k: v.strip() for k, v in out.items()}


def qid(prefix, q):
    return f"{prefix}-{hashlib.sha1(' '.join(q.split()).encode()).hexdigest()[:6]}"


def parse(text, prefix, where, errs):
    """Markdown with a few special fences -> list of blocks."""
    blocks, buf, lines, i = [], [], text.split("\n"), 0

    def flush():
        t = "\n".join(buf).strip()
        if t:
            blocks.append({"t": "md", "text": t})
        buf.clear()

    while i < len(lines):
        m = re.match(r"(`{3,})(\w+)\s*(.*)$", lines[i])
        if not m:
            buf.append(lines[i])
            i += 1
            continue
        flush()
        start, kind, arg, body = i + 1, m[2], m[3].strip(), []
        i += 1
        while i < len(lines) and lines[i].strip() != m[1]:
            body.append(lines[i])
            i += 1
        if i >= len(lines):
            errs.append(f"{where}:{start}: block never closed")
        i += 1
        body = "\n".join(body)
        at = f"{where}:{start}"
        if kind == "quiz":
            pre, _, why = body.partition("\nWHY:")
            opts = re.findall(r"^- \[([ x])\] (.+)$", pre, re.M)
            q = fields(re.sub(r"^- \[[ x]\] .+$", "", pre, flags=re.M), {"Q"}).get("Q", "")
            right = [o for x, o in opts if x == "x"]
            if not q or len(opts) < 3 or len(right) != 1 or not why.strip():
                errs.append(f"{at}: quiz needs Q:, 3+ options, exactly one [x], and WHY:")
            elif len(right[0]) > 1.6 * max(len(o) for x, o in opts if x != "x"):
                errs.append(f"{at}: the right option is much longer than the others, so the length gives it away")
            blocks.append({"t": "quiz", "id": qid(prefix, q), "q": q, "opts": [[x == "x", o] for x, o in opts], "why": why.strip()})
        elif kind in ("open", "card", "predict"):
            f = fields(body, {"Q", "A"})
            if not f.get("Q") or not f.get("A"):
                errs.append(f"{at}: {kind} needs Q: and A:")
            blocks.append({"t": kind, "id": qid(prefix, f.get("Q", "")), "q": f.get("Q", ""), "a": f.get("A", "")})
        elif kind == "try":
            f = fields(body, {"DO", "RUN", "EXPECT", "WHY"})
            if not f.get("DO") or not f.get("EXPECT"):
                errs.append(f"{at}: try needs DO: and EXPECT:")
            blocks.append({"t": "try", "do": f.get("DO", ""), "run": f.get("RUN", ""), "expect": f.get("EXPECT", ""), "why": f.get("WHY", "")})
        elif kind == "trace":
            code, *parts = re.split(r"^# ", body, flags=re.M)
            steps = []
            for p in parts:
                title, _, rest = p.partition("\n")
                st, hl, prose = [], [], []
                for line in rest.split("\n"):
                    v = re.match(r"(\S[^=]{0,40}?) = (.+)$", line)
                    if line.startswith("@"):
                        hl = [int(x) for x in re.findall(r"\d+", line)]
                    elif v:
                        st.append([v[1], v[2]])
                    else:
                        prose.append(line)
                steps.append({"title": title.strip(), "text": "\n".join(prose).strip(), "state": st, "hl": hl})
            if len(steps) < 2:
                errs.append(f"{at}: trace needs at least two '# step' parts")
            blocks.append({"t": "trace", "title": arg, "code": code.strip("\n"), "steps": steps})
        elif kind == "flow":
            blocks.append({"t": "flow", "title": arg, "nodes": [[x.strip() for x in l.split("|", 1)] for l in body.split("\n") if l.strip()]})
        elif kind == "picture":
            f = fields(body, {"LIKE", "BREAKS"})
            if not f.get("LIKE") or not f.get("BREAKS"):
                errs.append(f"{at}: picture needs LIKE: (the everyday comparison) and BREAKS: (where it stops being true)")
            blocks.append({"t": "picture", "title": arg or "Picture it", "like": f.get("LIKE", ""), "breaks": f.get("BREAKS", "")})
        elif kind == "levels":
            f = fields(body, {"SIMPLE", "STUDENT", "ENGINEER"})
            if len(f) != 3:
                errs.append(f"{at}: levels needs SIMPLE:, STUDENT: and ENGINEER:")
            blocks.append({"t": "levels", "title": arg, "rows": [[k.capitalize(), f.get(k, "")] for k in ("SIMPLE", "STUDENT", "ENGINEER")]})
        elif kind == "worked":
            f = fields(body, {"Q", "STEPS", "YOURS", "A"})
            if len(f) != 4:
                errs.append(f"{at}: worked needs Q:, STEPS:, YOURS: (a similar one for them) and A:")
            blocks.append({"t": "worked", "id": qid(prefix, f.get("YOURS", "")), "ex": f.get("Q", ""), "steps": f.get("STEPS", ""), "q": f.get("YOURS", ""), "a": f.get("A", "")})
        elif kind in ("recap", "deeper"):
            blocks.append({"t": kind, "title": arg or ("What to keep" if kind == "recap" else "Going deeper"), "text": body.strip()})
        elif kind == "bars":
            rows = []
            for line in filter(str.strip, body.split("\n")):
                m2 = re.match(r"(.+?)\s*=\s*(-?[\d.,]+)\s*([^|]*)(?:\|\s*(.*))?$", line)
                if m2:
                    rows.append([m2[1], float(m2[2].replace(",", "")), (m2[2] + " " + m2[3]).strip(), m2[4] or ""])
                else:
                    errs.append(f"{at}: bars line should look like 'label = 12 ms | note': {line}")
            blocks.append({"t": "bars", "title": arg, "rows": rows})
        elif kind in ("layers", "timeline", "compare", "grid", "tree"):
            rows = [[len(l) - len(l.lstrip()), *[x.strip() for x in l.strip().split("|")]] for l in body.split("\n") if l.strip()]
            if kind == "compare" and any(len(x) != (3 if i == 0 else 4) for i, x in enumerate(rows)):
                errs.append(f"{at}: compare needs 'A | B' first, then rows of 'aspect | about A | about B'")
            blocks.append({"t": kind, "title": arg, "rows": rows})
        elif kind == "svg":
            if re.search(r"<script|\son\w+=|href=", body, re.I) or "<title>" not in body or "viewBox" not in body:
                errs.append(f"{at}: svg needs a viewBox and a <title>, and no scripts or links")
            blocks.append({"t": "svg", "title": arg, "html": body})
        elif kind == "widget":
            blocks.append({"t": "widget", "title": arg, "html": body})
        elif kind == "say":
            blocks.append({"t": "say", "title": arg or "Say it in 30 seconds", "text": body.strip()})
        elif kind == "warn":
            blocks.append({"t": "warn", "title": arg or "Easy to get wrong", "text": body.strip()})
        else:
            src = re.search(r"src=(\S+)", arg)
            if kind not in ("bash", "text", "json") and not src and "example" not in arg:
                errs.append(f"{at}: code needs src=... from `learn.py snip`, or the word 'example' if you made it up to explain something")
            blocks.append({"t": "code", "lang": kind, "src": src[1] if src else "", "example": "example" in arg, "code": body})
    flush()
    return blocks


def parse_glossary(p, errs):
    out = []
    for part in re.split(r"^## ", p.read_text(encoding="utf-8"), flags=re.M)[1:]:
        name, _, body = part.partition("\n")
        f = fields(body, {"MEANS", "HERE", "ALSO", "LESSON"})
        if not f.get("MEANS"):
            errs.append(f"glossary.md: '{name.strip()}' needs MEANS:")
        out.append({"term": name.strip(), "means": f.get("MEANS", ""), "here": f.get("HERE", ""), "also": [x.strip() for x in f.get("ALSO", "").split(",") if x.strip()], "lesson": f.get("LESSON", "")})
    return sorted(out, key=lambda g: g["term"].lower())


def gather(d):
    errs = []
    course = load(d / "course.json", None)
    if not course:
        die(f"no course.json in {d}")
    lessons, cases = [], []
    for f in sorted((d / "lessons").glob("*.md")):
        meta, body = front(f.read_text(encoding="utf-8"), f.name)
        for k in ("id", "title", "goal", "minutes"):
            if not meta.get(k):
                errs.append(f"{f.name}: header needs {k}:")
        lessons.append({**meta, "blocks": parse(body, f"L{meta.get('id', '0').zfill(2)}", f.name, errs)})
    for f in sorted((d / "cases").glob("*.md")):
        meta, body = front(f.read_text(encoding="utf-8"), f.name)
        for k in ("id", "title", "status", "as_of", "one_line"):
            if not meta.get(k):
                errs.append(f"{f.name}: header needs {k}:")
        cases.append({**meta, "blocks": parse(body, f"C{re.sub(r'[^A-Za-z0-9]', '', meta.get('id', ''))}", f.name, errs)})
    gl = parse_glossary(d / "glossary.md", errs)
    ids = Counter(b["id"] for x in lessons + cases for b in x["blocks"] if "id" in b)
    errs += [f"same question twice: {i}" for i, n in ids.items() if n > 1]
    known = {t.lower() for g in gl for t in [g["term"], *g["also"]]}
    for x in lessons:
        for t in [t.strip() for t in x.get("terms", "").split(",") if t.strip()]:
            if t.lower() not in known:
                errs.append(f"lesson {x.get('id')}: term '{t}' is not in glossary.md")
        have, thin = Counter(b["t"] for b in x["blocks"]), []
        if x.get("depth") != "short":
            for label, kinds, n in DEPTH:
                if sum(have[k] for k in kinds) < n:
                    thin.append(f"{label} ({n}+ of: {', '.join(kinds)})")
        if thin:
            errs.append(f"lesson {x.get('id')} is thin. Missing: " + "; ".join(thin) + ". Write them, or put 'depth: short' in the header if it really is a small topic")
    return course, lessons, cases, gl, errs


def verify_snips(d, items):
    """Compare every src= code block with the real file, when that repo is on this machine."""
    course, bad, ok, missing = load(d / "course.json", {}), [], 0, 0
    roots = [Path(s).expanduser() for s in course.get("sources", [])]
    for x in items:
        for b in x["blocks"]:
            if b["t"] != "code" or not b["src"]:
                continue
            m = re.match(r"(.+):(\d+)-(\d+)(?:@(\w+))?$", b["src"])
            if not m:
                bad.append(f"bad src: {b['src']}")
                continue
            hit = next((r for r in roots if (r / m[1]).exists()), None)
            if not hit:
                missing += 1
                continue
            old = git(hit, "show", f"{m[4]}:{m[1]}") if m[4] else ""
            text = old or (hit / m[1]).read_text(encoding="utf-8", errors="replace")
            real = [l.strip() for l in text.split("\n")[int(m[2]) - 1: int(m[3])]]
            if real == [l.strip() for l in b["code"].split("\n")]:
                ok += 1
            else:
                bad.append(f"code differs from the real file: {b['src']}")
    return ok, missing, bad


def chrome():
    """Any Chromium browser can print the PDFs. LORELEAF_CHROME points to one that isn't found by itself."""
    mac, win = "/Applications/{0}.app/Contents/MacOS/{0}", [os.environ.get(k) for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
    places = [os.environ.get("LORELEAF_CHROME")] + [mac.format(n) for n in ("Google Chrome", "Chromium", "Microsoft Edge", "Brave Browser")]
    places += [str(Path(w) / p) for w in win if w for p in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")]
    for c in places + ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome", "msedge"]:
        if c and Path(c).is_file():
            return c
        if c and shutil.which(c):
            return shutil.which(c)
    return None


def cmd_build(a):
    d = Path(a.dir).expanduser().resolve()
    course, lessons, cases, gl, errs = gather(d)
    ok, missing, bad = verify_snips(d, lessons + cases)
    errs += bad
    theme = load_theme(d, course, errs)
    if errs:
        print("\n".join(f"  x {e}" for e in errs))
        die(f"{len(errs)} problems, nothing written")
    data = {"course": course, "lessons": lessons, "cases": cases, "glossary": gl, "progress": load(d / "progress.json", {"items": {}}), "gaps": GAPS, "built": str(today()), "theme": theme["data"]}
    fonts = "".join(f"@font-face{{font-family:{fam};src:url(data:font/woff2;base64,{base64.b64encode((HERE.parent / 'assets/fonts' / fn).read_bytes()).decode()}) format('woff2');font-weight:200 800;font-style:{st};}}"
                    for fam, fn, st in (("QBody", "body.woff2", "normal"), ("QBody", "body-italic.woff2", "italic"), ("QCode", "code.woff2", "normal"))) + theme["face"]
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*__FONTS__*/", fonts).replace("/*__THEME__*/", theme["css"]).replace("__TITLE__", course["name"]).replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    (d / "course.html").write_text(html, encoding="utf-8")
    n = Counter(b["t"] for x in lessons + cases for b in x["blocks"])
    print(f"course.html: {len(lessons)} lessons, {len(cases)} cases, {len(gl)} terms, {n['quiz'] + n['open'] + n['card'] + n['worked']} questions, {sum(n[k] for k in ('flow', 'layers', 'timeline', 'compare', 'grid', 'tree', 'bars', 'svg', 'trace', 'widget'))} visuals")
    print(f"code excerpts: {ok} match the real file, {missing} not checked (repo not on this machine)")
    if a.pdf:
        c = chrome()
        if not c:
            die("no Chrome, Chromium or Edge found for the PDFs. course.html is ready. Set LORELEAF_CHROME to your browser and build again.")
        slug = re.sub(r"\W+", "-", course["name"]).strip("-")
        for mode, name in (("guide", f"{slug}-guide.pdf"), ("sheet", f"{slug}-cheatsheet.pdf")):
            cmd = [c, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=6000", "--generate-pdf-document-outline", f"--print-to-pdf={d / name}", f"{(d / 'course.html').as_uri()}#print-{mode}"]
            if hasattr(os, "geteuid") and os.geteuid() == 0:
                cmd.insert(1, "--no-sandbox")
            subprocess.run(cmd, capture_output=True, timeout=120)
            pages = len(re.findall(rb"/Type\s*/Page\b", (d / name).read_bytes())) if (d / name).exists() else 0
            print(f"{name}: {pages} pages" if pages > 1 or mode == "sheet" and pages else f"{name}: FAILED")
        dom = subprocess.run([c, "--headless", "--disable-gpu", *(["--no-sandbox"] if hasattr(os, "geteuid") and os.geteuid() == 0 else []), "--virtual-time-budget=4000", "--dump-dom", (d / "course.html").as_uri()], capture_output=True, text=True, timeout=120).stdout
        if "<h1" not in dom.split('id="main"')[-1].split("<script")[0]:
            die("the page came out empty, so something in it is broken. Don't hand it over")


# ---------- theme: every course has its own look ----------
PALETTE = ["paper", "card", "ink", "soft", "line", "accent", "code", "hl", "on"] + [k + x for k in ("guess", "pic", "step", "do", "warn", "say", "ask", "deep") for x in ("", "-t")]


def lum(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + .05) / (b + .05)


def hue(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hls(r, g, b)[0] * 360


def near(a, b):
    d = abs(hue(a) - hue(b)) % 360
    return min(d, 360 - d) < 20


def load_theme(d, course, errs):
    """Reads DIR/theme. Returns what the page needs, and complains about anything missing, unreadable or borrowed from another course."""
    t, e = d / "theme", lambda m: errs.append(f"theme: {m}")
    th = load(t / "theme.json", None)
    if not th:
        e("this course has no look of its own yet. Read references/themes.md, then make theme/")
        return None
    for k in ("motif", "story", "why", "title_font", "colors", "phases"):
        if not th.get(k):
            e(f"theme.json needs {k}")
    if errs:
        return None
    if len(th["phases"]) != len(course["phases"]):
        e(f"{len(th['phases'])} phases in theme.json, but the course has {len(course['phases'])}")
    hexa = re.compile(r"#[0-9a-f]{6}$", re.I)
    for mode in ("light", "dark"):
        c = th["colors"].get(mode, {})
        bad = [k for k in PALETTE if not hexa.match(c.get(k, ""))]
        if bad:
            e(f"colors.{mode} needs six-digit hex values for: {', '.join(bad)}")
            continue
        pairs = [("ink", "paper"), ("ink", "card"), ("soft", "paper"), ("accent", "paper"), ("ink", "code"), ("ink", "hl")]
        for k in ("guess", "pic", "step", "do", "warn", "say", "ask", "deep"):
            pairs += [(k, k + "-t"), ("ink", k + "-t"), ("on", k)]
        checks = [(f"{a} on {b}", c[a], c[b]) for a, b in pairs]
        for i, p in enumerate(th["phases"], 1):
            if not p.get("name") or not p.get("line") or len(p.get(mode, [])) != 2:
                e(f"phase {i} needs name, line, and {mode}: [strong, tint]")
                continue
            checks += [(f"phase {i} text on its tint", *p[mode]), (f"'on' over phase {i}", c["on"], p[mode][0]), (f"phase {i} text on paper", p[mode][0], c["paper"])]
        for name, a, b in checks:
            if contrast(a, b) < 4.5:
                e(f"{mode}: {name} is hard to read ({contrast(a, b):.1f}, needs 4.5)")
    font = next((p for p in (t / f"{th['title_font']}.woff2", HERE.parent / "assets/fonts/title" / f"{th['title_font']}.woff2") if p.exists()), None)
    if not font:
        e(f"no lettering called '{th['title_font']}' in assets/fonts/title or theme/")
    art = {}
    for name in ["cover", "scene", "mark"] + [f"phase-{i}" for i in range(1, len(course["phases"]) + 1)] + [f"edge-{i}" for i in range(1, len(course["phases"]) + 1)] + ["edge"]:
        p = t / f"{name}.svg"
        if not p.exists():
            if not name.startswith("edge"):
                e(f"{name}.svg is missing")
            continue
        svg = p.read_text(encoding="utf-8").strip()
        if re.search(r"<script|\son\w+\s*=|<foreignObject|(?:href|src)\s*=\s*[\"'](?!#)|url\((?!#)", svg, re.I) or "viewBox" not in svg[:400]:
            e(f"{name}.svg needs a viewBox, and no scripts, links or outside files")
        art[name] = svg
    if "cover" in art and 'data-lesson="1"' not in art["cover"] + art.get("scene", ""):
        e('the picture should fill in as they learn: mark its lesson parts with data-lesson="1", "2" and so on')
    total, slots = sum(len(p["lessons"]) for p in course["phases"]), len(set(re.findall(r'data-lesson="(\d+)"', art.get("scene", ""))))
    if 0 < slots < total:
        e(f"scene.svg has room for {slots} lessons, but the plan has {total}. Draw it again with the new number")
    for other in sorted(d.parent.glob("*/theme/theme.json")):
        if other.parent.parent.resolve() == d.resolve():
            continue
        o, who = load(other, {}), other.parent.parent.name
        if o.get("motif", "").lower() == th["motif"].lower():
            e(f"'{who}' already uses the motif '{th['motif']}'. This course needs its own")
        if o.get("title_font") == th["title_font"]:
            e(f"'{who}' already uses the lettering '{th['title_font']}'")
        try:
            if near(o["colors"]["light"]["accent"], th["colors"]["light"]["accent"]) and near(o["phases"][0]["light"][0], th["phases"][0]["light"][0]):
                e(f"the colours are too close to '{who}'")
        except (KeyError, IndexError, ValueError):
            pass
    if errs:
        return None

    def css(mode, sel):
        c = th["colors"][mode]
        return f"{sel} {{ " + " ".join(f"--{k}:{v};" for k, v in c.items()) + " }\n" + "\n".join(f"{sel} .ph{i} {{ --p:{p[mode][0]}; --pt:{p[mode][1]}; --op:{p['light'][0]}; }}" for i, p in enumerate(th["phases"]))
    extra = (t / "style.css").read_text(encoding="utf-8") if (t / "style.css").exists() else ""
    if re.search(r"@import|url\(\s*[\"']?(?!data:|#)", extra):
        e("style.css must not load outside files")
    style = f"{css('light', ':root')}\n@media (prefers-color-scheme: dark) {{ {css('dark', ':root:not(.light)')} }}\n{extra}"
    face = f"@font-face{{font-family:QTitle;src:url(data:font/woff2;base64,{base64.b64encode(font.read_bytes()).decode()}) format('woff2');font-weight:200 900;}}"
    keep = {k: th.get(k) for k in ("motif", "story", "legend", "words", "page")}
    return {"face": face, "css": style, "data": {**keep, "phases": [{"name": p["name"], "line": p["line"]} for p in th["phases"]], "art": art}}


def cmd_themes(a):
    d = Path(a.dir).expanduser().resolve()
    print("already used:")
    for p in sorted([*d.glob("*/theme/theme.json"), *d.parent.glob("*/theme/theme.json")]):
        o = load(p, {})
        print(f"  {p.parent.parent.name}: {o.get('motif')}, lettering {o.get('title_font')}, accent {o.get('colors', {}).get('light', {}).get('accent')}")
    print("lettering:", ", ".join(sorted(p.stem for p in (HERE.parent / "assets/fonts/title").glob("*.woff2"))))


# ---------- review ----------
def questions(d):
    _, lessons, cases, _, _ = gather(d)
    return [{**b, "from": x["title"]} for x in lessons + cases for b in x["blocks"] if "id" in b and b["t"] != "predict"]  # worked examples count through their YOURS question


def cmd_due(a):
    d = Path(a.dir).expanduser()
    prog = load(d / "progress.json", {"items": {}})["items"]
    t, due, new = str(today()), [], []
    for q in questions(d):
        p = prog.get(q["id"])
        (new if not p else due if a.all or p["next"] <= t else []).append(q)
    due.sort(key=lambda q: (prog[q["id"]]["box"], prog[q["id"]]["next"]))
    for label, rows in (("DUE", due), ("NOT TRIED YET", new)):
        print(f"\n{label}: {len(rows)}")
        for q in rows[: a.limit]:
            ans = next((o for x, o in q["opts"] if x), "") + " | " + q["why"] if q["t"] == "quiz" else q["a"]
            print(f"  {q['id']} [{q['t']}] {q['q']}\n      answer: {ans[:400]}\n      from: {q['from']}")


def cmd_record(a):
    d = Path(a.dir).expanduser()
    prog = load(d / "progress.json", {"items": {}, "log": []})
    pairs, day = [], today()
    if a.paste:
        text = sys.stdin.read() if a.paste == "-" else Path(a.paste).expanduser().read_text(encoding="utf-8")
        pairs = re.findall(r"^([LC]\w+-[0-9a-f]{6})\s+(got|shaky|forgot)\b", text, re.M)
        m = re.search(r"\b(\d{4}-\d\d-\d\d)\b", text)
        day = dt.date.fromisoformat(m[1]) if m else day
    pairs += [tuple(x.split("=", 1)) for x in a.results]
    known = {q["id"] for q in questions(d)}
    done = 0
    for i, r in pairs:
        if i not in known or r not in ("got", "shaky", "forgot"):
            print(f"  skipped {i}={r}")
            continue
        p = prog["items"].setdefault(i, {"box": 0, "seen": 0, "missed": 0})
        if p.get("last") == str(day) and r == "got":
            continue  # a second right answer the same day proves little
        p["box"] = min(p["box"] + 1, len(GAPS) - 1) if r == "got" else max(p["box"], 1) if r == "shaky" else 0
        p.update(seen=p["seen"] + 1, missed=p["missed"] + (r == "forgot"), last=str(day), next=str(day + dt.timedelta(days=max(1, GAPS[p["box"]]))))
        done += 1
    prog["log"].append({"date": str(day), "answered": done, "note": a.note})
    save(d / "progress.json", prog)
    print(f"recorded {done} answers")


def cmd_status(a):
    d = Path(a.dir).expanduser()
    course, lessons, cases, gl, errs = gather(d)
    prog = load(d / "progress.json", {"items": {}, "log": []})
    items = prog["items"]
    made = {x["id"] for x in lessons}
    print(f"{course['name']}: {len(lessons)} lessons written, {len(cases)} cases, {len(gl)} terms")
    for ph in course["phases"]:
        print(f"\n{ph['name']}")
        for l in ph["lessons"]:
            qs = [b["id"] for x in lessons if x["id"] == str(l["id"]) for b in x["blocks"] if "id" in b and b["t"] != "predict"]
            ok = sum(items.get(q, {}).get("box", 0) >= 2 for q in qs)
            print(f"  {l['id']:>3}. {l['title']}: {'planned' if str(l['id']) not in made else f'{ok}/{len(qs)} remembered, {sum(q in items for q in qs)} tried'}")
    weak = sorted((v["missed"], k) for k, v in items.items() if v["missed"])[::-1][:8]
    names = {q["id"]: q["q"] for q in questions(d)}
    if weak:
        print("\nweak spots:")
        for n, k in weak:
            print(f"  missed {n}x: {names.get(k, k)}")
    if errs:
        print(f"\n{len(errs)} problems to fix, run build to see them")
    text = " ".join(json.dumps(x["blocks"], ensure_ascii=False).lower() for x in lessons + cases)
    gaps = [f"{m['what']} (planned for lesson {m['lesson']})" for m in course.get("must_cover", []) if str(m["lesson"]) not in made]
    gaps += [f"the word '{g['term']}' is never used in a lesson or case" for g in gl if not any(t.lower() in text for t in [g["term"], *g["also"]])]
    gaps += [f"{c['area']}: not read yet" for c in course["coverage"] if c["depth"] == "not" and "private" not in c["area"].lower()]
    old = [c["title"] for c in cases if re.search("open|review|progress", c["status"], re.I) and (today() - dt.date.fromisoformat(c["as_of"])).days >= 2]
    gaps += [f"status may be stale, check it live: {t}" for t in old]
    if gaps:
        print("\nnot covered yet:")
        for g in gaps:
            print("  -", g)
    print(f"\nlast session: {prog['log'][-1] if prog['log'] else 'none yet'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("init"); p.add_argument("dir"); p.add_argument("--name", required=True); p.add_argument("--type", default="app")
    p = sp.add_parser("scan"); p.add_argument("dir"); p.add_argument("--src", action="append", required=True); p.add_argument("--limit", type=int, default=40)
    p = sp.add_parser("sheets"); p.add_argument("file"); p.add_argument("--sheet"); p.add_argument("--rows", type=int, default=60)
    p = sp.add_parser("snip"); p.add_argument("where")
    p = sp.add_parser("build"); p.add_argument("dir"); p.add_argument("--pdf", action="store_true")
    p = sp.add_parser("due"); p.add_argument("dir"); p.add_argument("--all", action="store_true"); p.add_argument("--limit", type=int, default=12)
    p = sp.add_parser("record"); p.add_argument("dir"); p.add_argument("results", nargs="*"); p.add_argument("--paste"); p.add_argument("--note", default="")
    p = sp.add_parser("status"); p.add_argument("dir")
    p = sp.add_parser("themes"); p.add_argument("dir")
    a = ap.parse_args()
    for s in (sys.stdout, sys.stdin):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")  # Windows consoles default to something else
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)  # so `| head` works
    globals()[f"cmd_{a.cmd}"](a)


if __name__ == "__main__":
    main()
