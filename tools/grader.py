#!/usr/bin/env python3
"""
Kioto iLMs - ICS 2175 - Laboratory 03 autograder (Weeks 5-9)

Commands
  spec      write MY_TASKS.md (your personal constants and trace questions)
  check     public validation: build vectors + grade (used by the PR workflow)
  vectors   (lecturer) write test vectors, optionally with the secret salt
  grade     (lecturer) grade a submission against a vectors file

Every student gets personal constants derived from their GitHub username, so a
copied solution fails against somebody else's tests. Identity comes from the
pull-request author, never from a file the student can edit.
"""
import argparse, hashlib, hmac, json, os, random, re, subprocess, sys, tempfile
from pathlib import Path

LAB_TAG = "ics2175|lab03"
M32 = 0xFFFFFFFF
FLAGS = ["-std=c11", "-Wall", "-Wextra", "-O0"]

# ----------------------------------------------------------------- personal parameters
def fnv1a(text):
    h = 0x811C9DC5
    for b in text.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & M32
    return h


class Rng:
    """mulberry32 - tiny PRNG that is easy to mirror in JavaScript."""
    def __init__(self, seed):
        self.a = seed & M32

    def next(self):
        self.a = (self.a + 0x6D2B79F5) & M32
        t = self.a
        t = ((t ^ (t >> 15)) * (t | 1)) & M32
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & M32)) & M32
        return ((t ^ (t >> 14)) & M32) / 4294967296.0

    def rnd(self, lo, hi):
        return lo + int(self.next() * (hi - lo + 1))


LETTER_POOL = list("ABDEGHJKMNPQRSTUVWXYZ")


def make_params(login):
    r = Rng(fnv1a(login.strip().lower() + "|" + LAB_TAG))
    p = {}
    p["PLOT_HA"] = r.rnd(15, 95) / 10
    p["BAG_KG"] = r.rnd(5, 12) * 5
    p["SEED_PRICE"] = r.rnd(40, 90)
    p["FERT_PRICE"] = r.rnd(12, 18) * 100
    p["LABOUR_RATE"] = r.rnd(60, 140) / 2
    p["PACK_KG"] = r.rnd(6, 24)
    p["T_DRY"] = r.rnd(15, 25)
    p["T_LOW"] = p["T_DRY"] + r.rnd(10, 18)
    p["T_ADEQ"] = p["T_LOW"] + r.rnd(15, 25)
    p["TEMP_MIN"] = r.rnd(26, 34)
    pool = LETTER_POOL[:]
    for key in ("L_C2F", "L_MM2IN", "L_HA2AC"):
        p[key] = pool.pop(r.rnd(0, len(pool) - 1))
    p["SENTINEL"] = -r.rnd(2, 9)
    p["CAP_MM"] = r.rnd(10, 20) * 10
    p["WET_MM"] = r.rnd(2, 10)
    p["GRID_K"] = r.rnd(2, 9)
    p["TICKET_START"] = r.rnd(10, 99) * 10
    p["TICKET_STEP"] = r.rnd(3, 13)
    p["FEE_BASE"] = r.rnd(5, 20) * 100
    p["FEE_HA"] = r.rnd(2, 9) * 50
    # tracing questions
    p["Q1"] = [r.rnd(3, 9), r.rnd(2, 9), r.rnd(3, 7)]
    p["Q2"] = [r.rnd(5, 20), r.rnd(3, 9), r.rnd(4, 12), r.rnd(3, 7), r.rnd(20, 60), r.rnd(3, 8)]
    p["Q3"] = r.rnd(0, 3)
    p["Q4"] = [r.rnd(1, 5), r.rnd(30, 60), r.rnd(1, 4), r.rnd(2, 5)]
    p["Q5"] = [r.rnd(1, 9), r.rnd(1, 9), r.rnd(1, 9), r.rnd(1, 9)]
    return p


def classify(p, m):
    if m < p["T_DRY"]:
        return "Dry"
    if m < p["T_LOW"]:
        return "Low"
    if m < p["T_ADEQ"]:
        return "Adequate"
    return "Wet"


def trace_questions(p):
    x0, y, m = p["Q1"]
    x = x0 + y
    x *= 2
    x -= x % m
    a, b, c, d, e, f = p["Q2"]
    q2 = a + b * c % d - e // f
    mv = [p["T_DRY"], p["T_LOW"], p["T_ADEQ"], p["T_ADEQ"] - 1][p["Q3"]]
    i0, n, s, mm = p["Q4"]
    tot = 0
    for i in range(i0, n, s):
        if i % mm == 0:
            continue
        tot += i
    t0, ca, cb, cc = p["Q5"]
    t = t0
    t += ca; r1 = t
    t += cb; r2 = t
    t += cc; r3 = t
    return [
        {"id": "q1", "week": 6, "answer": x,
         "text": f"int x = {x0};\nx += {y};\nx *= 2;\nx -= x % {m};\nprintf(\"%d\", x);",
         "ask": "What is printed?"},
        {"id": "q2", "week": 6, "answer": q2,
         "text": f"int r = {a} + {b} * {c} % {d} - {e} / {f};\nprintf(\"%d\", r);",
         "ask": "What is printed? (integer arithmetic, standard precedence)"},
        {"id": "q3", "week": 7, "answer": classify(p, mv),
         "text": f"moisture = {mv}",
         "ask": "Using YOUR w7_moisture thresholds, what word follows 'Class: '? (Dry, Low, Adequate or Wet)"},
        {"id": "q4", "week": 8, "answer": tot,
         "text": f"int s = 0;\nfor (int i = {i0}; i < {n}; i += {s}) {{\n    if (i % {mm} == 0) continue;\n    s += i;\n}}\nprintf(\"%d\", s);",
         "ask": "What is printed?"},
        {"id": "q5", "week": 9, "answer": r1 + r2 + r3,
         "text": f"int f(int x) {{ static int t = {t0}; t += x; return t; }}\n...\nint r1 = f({ca});\nint r2 = f({cb});\nint r3 = f({cc});\nprintf(\"%d\", r1 + r2 + r3);",
         "ask": "What is printed?"},
    ]


# ----------------------------------------------------------------- test vectors
def fmt(v):
    return f"{v:g}"


def build_vectors(p, login, salt, n_rand):
    seed = int(hmac.new(salt.encode(), (login.lower() + "|" + LAB_TAG).encode(),
                        hashlib.sha256).hexdigest(), 16)
    R = random.Random(seed)
    V = {}

    def keys(name, stdin, expect, forbid=(), tol=0.011):
        return {"name": name, "kind": "keys", "stdin": stdin,
                "expect": [list(e) for e in expect], "forbid": list(forbid), "tol": tol}

    # ---- W5 conversion
    def conv(mm):
        vol = mm * p["PLOT_HA"] * 10
        return keys(f"rainfall {fmt(mm)} mm", f"{fmt(mm)}\n",
                    [("Volume_m3", vol), ("Litres", vol * 1000), ("Inches", mm / 25.4)])
    V["w5_conversion"] = [conv(v) for v in (0, 1, 12.5, 100)] + \
        [conv(round(R.uniform(0, 200), 1)) for _ in range(n_rand)]

    # ---- W5 types
    def types_ok(total, bags, code):
        return keys(f"{total} kg / {bags} bags / '{code}'", f"{total}\n{bags}\n{code}\n",
                    [("Average_int", total // bags), ("Average_real", total / bags),
                     ("Remainder", total % bags),
                     ("Bags_needed", (total + p["BAG_KG"] - 1) // p["BAG_KG"]),
                     ("Ascii", ord(code)), ("Next", chr(ord(code) + 1))])

    def types_bad(total, bags):
        return keys(f"invalid input {total}, {bags}", f"{total}\n{bags}\nx\n",
                    [("Error", "invalid input")],
                    forbid=["Average_int", "Average_real", "Remainder", "Bags_needed"])
    V["w5_types"] = [types_ok(1000, 7, "a"), types_ok(0, 5, "Z"), types_ok(250, 250, "m"),
                     types_ok(999, 10, "B"), types_bad(100, 0), types_bad(-5, 3)] + \
        [types_ok(R.randint(0, 5000), R.randint(1, 60), R.choice("abcdefghijklmnopqrstuvwxy"))
         for _ in range(n_rand)]

    # ---- W6 expressions
    def expr(seeds, fert, hours):
        seed_c = seeds * p["SEED_PRICE"]
        fert_c = fert * p["FERT_PRICE"]
        lab_c = hours * p["LABOUR_RATE"]
        sub = seed_c + fert_c + lab_c
        vat = sub * 0.16
        return keys(f"seeds={seeds} fert={fert} hours={fmt(hours)}", f"{seeds}\n{fert}\n{fmt(hours)}\n",
                    [("Seed_cost", seed_c), ("Fert_cost", fert_c), ("Labour_cost", lab_c),
                     ("Subtotal", sub), ("VAT", vat), ("Total", sub + vat),
                     ("Packs", seeds // p["PACK_KG"]), ("Spare_kg", seeds % p["PACK_KG"])])
    V["w6_expressions"] = [expr(0, 0, 0), expr(10, 2, 8.5), expr(p["PACK_KG"] * 3 + 1, 5, 40),
                           expr(100, 10, 0)] + \
        [expr(R.randint(0, 500), R.randint(0, 40), round(R.uniform(0, 120), 1)) for _ in range(n_rand)]

    # ---- W7 moisture
    def moist(m, t):
        if m < 0 or m > 100:
            return keys(f"moisture {m}", f"{m}\n{t}\n", [("Error", "out of range")],
                        forbid=["Class", "Irrigate"])
        irrigate = m < p["T_DRY"] or (m < p["T_LOW"] and t >= p["TEMP_MIN"])
        return keys(f"moisture {m}, temp {t}", f"{m}\n{t}\n",
                    [("Class", classify(p, m)), ("Irrigate", "Yes" if irrigate else "No")])
    tm = p["TEMP_MIN"]
    pairs = [(0, tm), (p["T_DRY"] - 1, tm - 1), (p["T_DRY"], tm), (p["T_LOW"] - 1, tm),
             (p["T_LOW"] - 1, tm - 1), (p["T_LOW"], tm), (p["T_ADEQ"] - 1, 20),
             (p["T_ADEQ"], 40), (100, 30), (-1, 30), (101, 30)]
    V["w7_moisture"] = [moist(m, t) for m, t in pairs] + \
        [moist(R.randint(0, 100), R.randint(20, 40)) for _ in range(n_rand)]

    # ---- W7 menu
    letters = {"C": p["L_C2F"], "M": p["L_MM2IN"], "H": p["L_HA2AC"]}

    def menu(op, value, lower=False):
        ch = letters[op].lower() if lower else letters[op]
        res = {"C": value * 9 / 5 + 32, "M": value / 25.4, "H": value * 2.47105}[op]
        return keys(f"menu '{ch}' value {fmt(value)}", f"{ch}\n{fmt(value)}\n", [("Result", res)])
    bad = next(c for c in "QZXW" if c not in letters.values())
    V["w7_menu"] = [menu("C", 100), menu("C", -40, True), menu("M", 50), menu("M", 25.4, True),
                    menu("H", 2), menu("H", 0.5, True),
                    keys(f"menu invalid '{bad}'", f"{bad}\n10\n", [("Error", "invalid choice")], ["Result"]),
                    keys(f"menu invalid '{bad.lower()}'", f"{bad.lower()}\n10\n",
                         [("Error", "invalid choice")], ["Result"])] + \
        [menu(R.choice("CMH"), round(R.uniform(-20, 150), 1), R.random() < 0.5) for _ in range(n_rand)]

    # ---- W8 rainfall
    def rain(vals, tail=()):
        seq = list(vals) + [p["SENTINEL"]] + list(tail)
        valid = [v for v in vals if 0 <= v <= p["CAP_MM"]]
        total = sum(valid)
        days = len(valid)
        return keys("readings " + " ".join(fmt(v) for v in seq),
                    "\n".join(fmt(v) for v in seq) + "\n",
                    [("Days", days), ("Skipped", len(vals) - days), ("Total", total),
                     ("Average", total / days if days else 0.0),
                     ("Max", max(valid) if valid else 0.0),
                     ("Wet_days", sum(1 for v in valid if v >= p["WET_MM"]))])

    def rain_rand():
        vals = []
        for _ in range(R.randint(4, 10)):
            x = R.random()
            if x < 0.8:
                vals.append(round(R.uniform(0, p["CAP_MM"] * 0.4), 1))
            elif x < 0.9:
                vals.append(-1)
            else:
                vals.append(p["CAP_MM"] + R.randint(1, 50))
        return rain(vals, [99])
    w = p["WET_MM"]
    V["w8_rainfall"] = [rain([]), rain([0]), rain([5.5, 12, 0, 30.2], [99]),
                        rain([p["CAP_MM"], p["CAP_MM"] + 1, -1, 10]),
                        rain([w, w - 1, w + 0.5])] + [rain_rand() for _ in range(n_rand)]

    # ---- W8 table
    def table(rows, cols):
        if not (1 <= rows <= 9 and 1 <= cols <= 9):
            return keys(f"grid {rows}x{cols}", f"{rows}\n{cols}\n", [("Error", "invalid size")],
                        ["Row 1", "Sum"])
        exp, tot = [], 0
        for r_ in range(1, rows + 1):
            cells = [r_ * c + p["GRID_K"] for c in range(1, cols + 1)]
            tot += sum(cells)
            exp.append((f"Row {r_}", cells))
        return keys(f"grid {rows}x{cols}", f"{rows}\n{cols}\n", exp + [("Sum", tot)])
    V["w8_table"] = [table(3, 4), table(1, 1), table(9, 9), table(5, 2), table(0, 3), table(3, 10)] + \
        [table(R.randint(1, 9), R.randint(1, 9)) for _ in range(n_rand)]

    # ---- W9 functions (through the trusted harness)
    def call(op, args, exp, tol=1e-3):
        return {"name": f"{op}({', '.join(fmt(a) for a in args)})", "kind": "keys",
                "stdin": f"{op} " + " ".join(fmt(a) for a in args) + "\n",
                "expect": [[op, exp]], "forbid": [], "tol": tol}

    def stars(n):
        return {"name": f"print_stars({n})", "kind": "exact", "stdin": f"print_stars {n}\n",
                "exact": ["print_stars:", "*" * max(n, 0), "end"]}

    def tickets(n):
        seq = [p["TICKET_START"] + i * p["TICKET_STEP"] for i in range(n)]
        return {"name": f"next_ticket x{n}", "kind": "keys", "stdin": f"next_ticket {n}\n",
                "expect": [["next_ticket", seq]], "forbid": [], "tol": 0}

    def fact(n):
        r_ = -1 if n < 0 else 1
        for i in range(2, n + 1):
            r_ *= i
        return call("factorial", [n], r_, 0)
    PI = 3.14159265
    fns = [call("plot_area", [3, 4], 12), call("plot_area", [0, 5], 0), call("plot_area", [12.5, 8.2], 102.5),
           call("tank_volume", [1, 2], PI * 2 * 1000), call("tank_volume", [0.75, 1.8], PI * 0.75 ** 2 * 1.8 * 1000),
           call("average3", [4, 5, 9], 6), call("average3", [-3, 3, 0], 0),
           call("clamp_pct", [-5], 0), call("clamp_pct", [0], 0), call("clamp_pct", [57], 57),
           call("clamp_pct", [100], 100), call("clamp_pct", [101], 100),
           fact(0), fact(1), fact(5), fact(10), fact(-3), fact(12),
           tickets(1), tickets(4),
           call("season_fee", [0], p["FEE_BASE"]), call("season_fee", [2.5], p["FEE_BASE"] + p["FEE_HA"] * 2.5),
           call("season_fee", [10], p["FEE_BASE"] + p["FEE_HA"] * 10),
           stars(0), stars(5)]
    for _ in range(n_rand):
        a, b = round(R.uniform(0.5, 50), 1), round(R.uniform(0.5, 50), 1)
        fns.append(call("plot_area", [a, b], a * b))
        rr, hh = round(R.uniform(0.5, 4), 2), round(R.uniform(0.5, 6), 2)
        fns.append(call("tank_volume", [rr, hh], PI * rr * rr * hh * 1000))
        x, y, z = [round(R.uniform(-20, 100), 1) for _ in range(3)]
        fns.append(call("average3", [x, y, z], (x + y + z) / 3))
        v = R.randint(-50, 200)
        fns.append(call("clamp_pct", [v], max(0, min(100, v))))
        fns.append(fact(R.randint(0, 12)))
        fns.append(tickets(R.randint(2, 6)))
        ha = round(R.uniform(0, 30), 1)
        fns.append(call("season_fee", [ha], p["FEE_BASE"] + p["FEE_HA"] * ha))
        fns.append(stars(R.randint(1, 12)))
    V["functions"] = fns
    return V


# ----------------------------------------------------------------- helpers
def strip_code(src):
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    src = re.sub(r"//[^\n]*", "", src)
    src = re.sub(r'"(?:\\.|[^"\\\n])*"', '""', src)
    src = re.sub(r"'(?:\\.|[^'\\\n])'", "''", src)
    return src


def norm(s):
    return re.sub(r"\s+", " ", str(s)).strip().strip(".").casefold()


def find_line(out, key):
    pat = re.compile(r"(?:^|\s)" + re.escape(key) + r"\s*:\s*(.*)$", re.I)
    for line in out.splitlines():
        m = pat.search(line)
        if m:
            return m.group(1).strip()
    return None


def matches(exp, got, tol):
    if isinstance(exp, list):
        return [int(x) for x in re.findall(r"-?\d+", got)] == exp
    if isinstance(exp, (int, float)):
        m = re.match(r"\s*[+-]?\d+(?:\.\d+)?", got)
        return bool(m) and abs(float(m.group(0)) - exp) <= max(tol, 1e-6 * abs(exp))
    return norm(got) == norm(exp)


def run_exe(exe, stdin, timeout=2):
    try:
        cp = subprocess.run([exe], input=stdin, capture_output=True, text=True, errors="replace",
                            timeout=timeout, env={"PATH": "/usr/bin:/bin"}, cwd=os.path.dirname(exe))
        return cp.returncode, cp.stdout[:20000]
    except subprocess.TimeoutExpired:
        return None, ""


def judge(exe, t, reveal):
    rc, out = run_exe(exe, t["stdin"])
    if rc is None:
        return False, "timed out (infinite loop or waiting for more input?)"
    if rc < 0:
        return False, f"crashed (signal {-rc})"
    hint = f" | input={t['stdin']!r}" if reveal else ""
    if t["kind"] == "exact":
        got = [ln.rstrip() for ln in out.rstrip("\n").split("\n")]
        if got == t["exact"]:
            return True, ""
        return False, ("output differs" + (f" | expected {t['exact']!r} got {got!r}" if reveal else ""))
    for key, exp in t["expect"]:
        got = find_line(out, key)
        if got is None:
            return False, f"no '{key}:' line in output" + hint
        if not matches(exp, got, t["tol"]):
            return False, (f"'{key}' wrong" + (f" | expected {exp} got {got!r}" if reveal else "")) + hint
    for key in t["forbid"]:
        if find_line(out, key) is not None:
            return False, f"should not print '{key}:' here" + hint
    return True, ""


def compile_c(cmd):
    cp = subprocess.run(cmd, capture_output=True, text=True)
    return cp.returncode == 0, cp.stderr


# ----------------------------------------------------------------- static checks
def has(rx, flags=0):
    return lambda code: re.search(rx, code, flags) is not None


STATIC = {
    "w5_conversion": [("declares a constant (const / #define)", has(r"\bconst\b|#\s*define"))],
    "w5_types": [("uses an explicit (double) cast", has(r"\(\s*double\s*\)"))],
    "w6_expressions": [("uses a compound assignment (+=, -=, *=)", has(r"[-+*/]=")),
                       ("uses the % operator", has(r"[\w)\]]\s*%\s*[\w(]"))],
    "w7_moisture": [("uses an else-if ladder", has(r"else\s+if")),
                    ("uses a logical operator (&& or ||)", has(r"&&|\|\|"))],
    "w7_menu": [("uses switch / case / break", lambda c: all(re.search(r"\b%s\b" % k, c) for k in ("switch", "case", "break")))],
    "w8_rainfall": [("uses a loop (for / while / do)", has(r"\b(for|while|do)\b"))],
    "w8_table": [("uses nested loops", lambda c: len(re.findall(r"\b(?:for|while)\b", c)) >= 2)],
    "functions": [("factorial is recursive", lambda c: len(re.findall(r"\bfactorial\s*\(", c)) >= 2),
                  ("next_ticket uses a static local", has(r"\bstatic\b")),
                  ("contains no main() and no scanf", lambda c: not re.search(r"\bmain\s*\(|\bscanf\b", c))],
}

PROGRAMS = [
    ("w5_conversion", "Week 5 - Variables, constants and conversion", 8),
    ("w5_types", "Week 5 - Data types, casting and validation", 6),
    ("w6_expressions", "Week 6 - Operators and expressions", 12),
    ("w7_moisture", "Week 7 - if / else-if / compound conditions", 8),
    ("w7_menu", "Week 7 - switch statement", 8),
    ("w8_rainfall", "Week 8 - Sentinel loop and accumulators", 10),
    ("w8_table", "Week 8 - Nested loops", 6),
    ("functions", "Week 9 - Functions, scope and recursion", 18),
]
TRACE_MARKS, PROCESS_MARKS, QUALITY_MARKS = 10, 8, 6


def section(sid, title, marks, tests):
    tw = sum(t["weight"] for t in tests) or 1
    earned = marks * sum(t["weight"] * t["score"] for t in tests) / tw
    return {"id": sid, "title": title, "marks": marks, "earned": round(earned, 2), "tests": tests}


def T(name, ok, msg="", weight=1.0, score=None):
    return {"name": name, "ok": bool(ok) if score is None else score >= 0.999, "msg": msg,
            "weight": weight, "score": (1.0 if ok else 0.0) if score is None else score}


# ----------------------------------------------------------------- grading
def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return None


def git(root, *args):
    try:
        cp = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
        return cp.stdout.strip() if cp.returncode == 0 else ""
    except Exception:
        return ""


def grade(root, trusted, vectors, ctx, reveal):
    root, trusted = Path(root), Path(trusted)
    p = make_params(ctx["login"])
    sj = ctx["student"]
    sections, warnings_total, notes = [], 0, []
    comment_scores, name_scores, weak_comments, bad_name_files = [], [], [], []
    build = Path(tempfile.mkdtemp(prefix="kioto_"))
    compile_errors = []

    for pid, title, marks in PROGRAMS:
        src = root / "src" / f"{pid}.c"
        tests = []
        if not src.exists():
            tests.append(T("source file present", False, f"src/{pid}.c is missing"))
            sections.append(section(pid, title, marks, tests))
            continue
        text = src.read_text(encoding="utf-8", errors="replace")
        code = strip_code(text)
        for name, fn in STATIC.get(pid, []):
            tests.append(T(name, fn(code)))
        exe = str(build / pid)
        if pid == "functions":
            obj = str(build / "functions.o")
            ok, err = compile_c(["gcc", *FLAGS, "-I", str(trusted / "include"), "-c", str(src), "-o", obj])
            if ok:
                ok2, err2 = compile_c(["gcc", "-O0", "-I", str(trusted / "include"),
                                       str(trusted / "tests" / "harness.c"), obj, "-o", exe, "-lm"])
                if not ok2:
                    ok, err = False, "link error - did you change a function name or signature?\n" + err2
        else:
            ok, err = compile_c(["gcc", *FLAGS, str(src), "-o", exe, "-lm"])
        warnings_total += err.count("warning:") if ok else 0
        if not ok:
            compile_errors.append(pid)
            first = next((ln for ln in err.splitlines() if "error" in ln), err[:200])
            for v in vectors[pid]:
                tests.append(T(v["name"], False, "does not compile: " + first[:200]))
            print(f"::error file=src/{pid}.c::compilation failed: {first[:200]}")
        else:
            for v in vectors[pid]:
                good, msg = judge(exe, v, reveal)
                tests.append(T(v["name"], good, msg))
        enough = len(re.findall(r"//|/\*", text)) >= 3
        comment_scores.append(1.0 if enough else 0.0)
        if not enough:
            weak_comments.append(f"{pid}.c")
        bad_names = [n for n in re.findall(r"\b(?:int|long|double|float|char)\s+\**\s*([A-Za-z])\b(?!\s*\()", code)
                     if n not in "ijkn"]
        name_scores.append(0.0 if bad_names else 1.0)
        if bad_names:
            bad_name_files.append(f"{pid}.c ({', '.join(sorted(set(bad_names)))})")
        sections.append(section(pid, title, marks, tests))

    # tracing answers
    ans = load_json(root / "answers.json") or {}
    tq = []
    for q in trace_questions(p):
        got = ans.get(q["id"])
        ok = got is not None and norm(got) == norm(q["answer"])
        tq.append(T(f"{q['id']} (week {q['week']})", ok, "" if ok else "answer incorrect or missing"))
    sections.append(section("trace", "Tracing and dry-run questions (answers.json)", TRACE_MARKS, tq))

    # process
    reg = str(sj.get("reg", "")) if sj else ""
    pt = []
    valid = bool(sj) and bool(str(sj.get("name", "")).strip()) and re.fullmatch(r"[A-Za-z0-9/_-]{5,30}", reg or "") is not None
    pt.append(T("student.json has name, reg and github", valid, "fix student.json" if not valid else "", 1))
    if ctx["local"]:
        pt.append(T("GitHub identity matches PR author", True, "skipped on a local run", 2))
    else:
        match = bool(sj) and str(sj.get("github", "")).strip().lower() == ctx["actor"].lower()
        pt.append(T("student.json github matches the PR author", match,
                    f"student.json says '{(sj or {}).get('github')}', PR author is '{ctx['actor']}'" if not match else "", 2))
    want = f"student/{reg}/lab03".lower()
    pt.append(T(f"branch is student/<reg>/lab03", ctx["branch"].lower() == want and valid,
                f"expected '{want}', found '{ctx['branch']}'" if ctx["branch"].lower() != want else "", 2))
    pt.append(T("at least 3 commits", ctx["commits"] >= 3, f"found {ctx['commits']}" if ctx["commits"] < 3 else "", 2))
    tags_ok = True
    for pid, _, _ in PROGRAMS:
        f = root / "src" / f"{pid}.c"
        m = re.search(r"Reg:\s*(\S+)", f.read_text(errors="replace")) if f.exists() else None
        if not (m and reg and m.group(1).strip().lower() == reg.lower()):
            tags_ok = False
    pt.append(T("every source file carries your 'Reg:' header", tags_ok, "" if tags_ok else "a header Reg: does not match student.json", 1))
    sections.append(section("process", "Submission process and identity", PROCESS_MARKS, pt))

    # quality
    qt = [T("compiles with no warnings (-Wall -Wextra)", warnings_total == 0 and not compile_errors,
            f"{warnings_total} warning(s)" if warnings_total else "", 2),
          T("files are commented (header + 2 comments)", False, "needs more comments: " + ", ".join(weak_comments), 2,
            score=sum(comment_scores) / max(len(comment_scores), 1)),
          T("meaningful variable names (no a, b, x ...; i, j, k, n allowed)", False, "single-letter names in: " + "; ".join(bad_name_files), 2,
            score=sum(name_scores) / max(len(name_scores), 1))]
    sections.append(section("quality", "Code quality", QUALITY_MARKS, qt))

    integrity = "n/a"
    if ctx.get("trusted_mode"):
        diffs = []
        for d in ("tools", "tests", "include", ".github"):
            a, b = trusted / d, root / d
            for f in sorted(a.rglob("*")) if a.exists() else []:
                if f.is_file():
                    g = b / f.relative_to(a)
                    if f.name == "functions.c":
                        continue
                    if not g.exists() or g.read_bytes() != f.read_bytes():
                        diffs.append(str(Path(d) / f.relative_to(a)))
        integrity = "OK" if not diffs else "FLAGGED: " + ", ".join(diffs)

    score = round(sum(s["earned"] for s in sections), 1)
    return {"github": ctx["login"], "name": (sj or {}).get("name", ""), "reg": reg,
            "mode": ctx["mode"], "score": score, "max": 100, "integrity": integrity,
            "compile_errors": compile_errors, "sections": sections,
            "structure_ok": valid and (ctx["local"] or match) and ctx["branch"].lower() == want}


# ----------------------------------------------------------------- reporting
def summary_md(g, reveal):
    L = [f"## Kioto iLMs - ICS 2175 - Lab 03 validation ({g['mode']})",
         f"**Student:** {g['name']} ({g['reg']}) - GitHub `@{g['github']}`", "",
         "| Section | Earned | Marks |", "|---|---:|---:|"]
    for s in g["sections"]:
        L.append(f"| {s['title']} | {s['earned']:.1f} | {s['marks']} |")
    L += [f"| **Total** | **{g['score']:.1f}** | **100** |", ""]
    if g["mode"] == "public":
        L.append("> This is the public check. The lecturer's trusted grading uses additional hidden test inputs, "
                 "so hard-coding the visible examples will not earn marks.\n")
    for s in g["sections"]:
        bad = [t for t in s["tests"] if not t["ok"]]
        if bad:
            L.append(f"<details><summary><b>{s['title']}</b> - {len(bad)} check(s) to fix</summary>\n")
            for t in bad[:12]:
                L.append(f"- {t['name']}: {t['msg'] if (reveal or not t['msg'].count('|')) else t['msg'].split('|')[0]}")
            if len(bad) > 12:
                L.append(f"- ... and {len(bad) - 12} more")
            L.append("\n</details>\n")
    return "\n".join(L)


def spec_md(login):
    p = make_params(login)
    L = [f"# My personal task sheet - @{login}", "",
         "These constants are derived from your GitHub username. Use them exactly as given.", "",
         "| Constant | Value | Used in |", "|---|---|---|"]
    rows = [("PLOT_HA", f"{p['PLOT_HA']:.1f}", "w5_conversion"), ("BAG_KG", p["BAG_KG"], "w5_types"),
            ("SEED_PRICE", p["SEED_PRICE"], "w6_expressions"), ("FERT_PRICE", p["FERT_PRICE"], "w6_expressions"),
            ("LABOUR_RATE", f"{p['LABOUR_RATE']:.1f}", "w6_expressions"), ("PACK_KG", p["PACK_KG"], "w6_expressions"),
            ("T_DRY / T_LOW / T_ADEQ", f"{p['T_DRY']} / {p['T_LOW']} / {p['T_ADEQ']}", "w7_moisture"),
            ("TEMP_MIN", p["TEMP_MIN"], "w7_moisture"),
            ("Menu letters  C->F / mm->in / ha->acres", f"{p['L_C2F']} / {p['L_MM2IN']} / {p['L_HA2AC']}", "w7_menu"),
            ("SENTINEL", p["SENTINEL"], "w8_rainfall"), ("CAP_MM", p["CAP_MM"], "w8_rainfall"),
            ("WET_MM", p["WET_MM"], "w8_rainfall"), ("GRID_K", p["GRID_K"], "w8_table"),
            ("TICKET_START / TICKET_STEP", f"{p['TICKET_START']} / {p['TICKET_STEP']}", "functions"),
            ("FEE_BASE / FEE_HA", f"{p['FEE_BASE']} / {p['FEE_HA']}", "functions")]
    L += [f"| `{a}` | {b} | {c} |" for a, b, c in rows]
    L += ["", "## Tracing questions (put the answers in answers.json)", ""]
    for q in trace_questions(p):
        L += [f"**{q['id']} (week {q['week']})** - {q['ask']}", "```c", q["text"], "```", ""]
    return "\n".join(L)


# ----------------------------------------------------------------- CLI
def context(args, root):
    sj = load_json(Path(root) / "student.json")
    env = os.environ
    local = not env.get("KIOTO_ACTOR")
    login = (env.get("KIOTO_ACTOR") or args.github or (sj or {}).get("github") or "").strip()
    branch = env.get("KIOTO_HEAD_REF") or git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if env.get("KIOTO_COMMITS", "").isdigit():
        commits = int(env["KIOTO_COMMITS"])
    else:
        c = git(root, "rev-list", "--count", "origin/main..HEAD")
        commits = int(c) if c.isdigit() else 0
    return {"login": login, "actor": login, "student": sj, "local": local, "branch": branch,
            "commits": commits}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["spec", "check", "vectors", "grade"])
    ap.add_argument("--github", default="")
    ap.add_argument("--root", default=".")
    ap.add_argument("--trusted-root", default=None)
    ap.add_argument("--vectors", default=None)
    ap.add_argument("--hidden", action="store_true", help="use KIOTO_SALT and more random vectors")
    ap.add_argument("--reveal", action="store_true", help="show expected values for failures")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    root = Path(args.root)
    trusted = Path(args.trusted_root or args.root)

    if args.cmd == "spec":
        login = args.github or (load_json(root / "student.json") or {}).get("github", "")
        if not login:
            sys.exit("Give --github USERNAME or fill in student.json")
        out = Path(args.out or "MY_TASKS.md")
        out.write_text(spec_md(login), encoding="utf-8")
        print(f"Wrote {out}")
        return

    ctx = context(args, root)
    if not ctx["login"]:
        sys.exit("Cannot identify the student: fill in student.json (github) or set KIOTO_ACTOR")
    p = make_params(ctx["login"])

    if args.cmd == "vectors":
        salt = os.environ.get("KIOTO_SALT", "") if args.hidden else "public"
        if args.hidden and not salt:
            sys.exit("KIOTO_SALT is not set")
        V = build_vectors(p, ctx["login"], salt or "public", 4 if args.hidden else 2)
        Path(args.out or "vectors.json").write_text(json.dumps(V), encoding="utf-8")
        print(f"Wrote vectors for @{ctx['login']} ({'hidden' if args.hidden else 'public'})")
        return

    if args.cmd == "check":
        V = build_vectors(p, ctx["login"], "public", 2)
        ctx.update(mode="public", trusted_mode=False)
    else:
        V = json.loads(Path(args.vectors).read_text())
        ctx.update(mode="trusted", trusted_mode=True)
    g = grade(root, trusted, V, ctx, args.reveal or args.cmd == "check")
    md = summary_md(g, args.reveal or args.cmd == "check")
    print(md)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(md + "\n")
    Path(args.out or "grade.json").write_text(json.dumps(g, indent=2), encoding="utf-8")
    if args.cmd == "check" and (g["compile_errors"] or not g["structure_ok"]):
        print("::error::Fix the compilation or submission-structure problems listed above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
