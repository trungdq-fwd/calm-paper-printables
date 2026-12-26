#!/usr/bin/env python3
"""End-to-end tests for check.py with fake result pages: thresholds, budget cap, reminder,
scoring, duplicates, missing data. Run: python3 selftest.py  (exit 1 on any failure)."""
import os, subprocess, sys, tempfile, json
HERE = os.path.dirname(os.path.abspath(__file__))
ok = fail = 0

def page(date, J, winners=0, res="05 18 19 21 44 45", draw="1440"):
    return (f"<html>Giải Trùng khớp Số lượng Giá trị Jackpot 1 {winners} {int(J*1e9):,} Jackpot 2 0 5,000,000,000 "
            f"Kết quả QSMT kỳ #{draw} ngày {date} {res} 14 </html>")

def run(d, args, html=None, now=None):
    env = dict(os.environ, VL_DIR=d)
    if html is not None:
        f = os.path.join(d, "p.html"); open(f, "w", encoding="utf8").write(html); env["VL_HTML"] = f
    if now: env["VL_NOW"] = now
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "check.py")] + args, env=env, capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()

def check(name, cond, out=""):
    global ok, fail
    if cond: ok += 1
    else: fail += 1; print("FAIL", name, "->", out[:300])

def fresh(): return tempfile.mkdtemp()
# Thresholds. 22/12/2026 = Tuesday (Power), 23/12/2026 = Wednesday (Mega).
for game, date, ddmm, alert, be in [("power", "22/12/2026", "22-12-2026", 257, 280), ("mega", "23/12/2026", "23-12-2026", 65, 100)]:
    o = run(fresh(), [ddmm], page(date, alert - 0.1)); check(f"{game} below alert", o.startswith("NOALERT"), o)
    o = run(fresh(), [ddmm], page(date, alert));       check(f"{game} at alert = 1 ticket", o.startswith("ALERT") and "Mua 1 vé" in o, o)
    o = run(fresh(), [ddmm], page(date, be));          check(f"{game} above breakeven = 10 tickets", o.startswith("ALERT") and "Mua 10 vé" in o and sum(1 for l in o.splitlines() if l.startswith("   ")) == 10, o)
    o = run(fresh(), [ddmm], page(date, be + 50, winners=1)); check(f"{game} won = reset", "NỔ" in o and o.startswith("NOALERT"), o)
# Budget cap: 99 tickets already bought this year -> only 1 more; 100 -> none.
for used, want in [(99, "Mua 1 vé"), (100, "hết ngân sách")]:
    d = fresh(); json.dump({"game": "mega", "for": "2026-12-01", "jackpot": 1, "lines": [[1, 2, 3, 4, 5, 6]] * used}, open(os.path.join(d, "luck-log.jsonl"), "w"))
    o = run(d, ["23-12-2026"], page("23/12/2026", 150)); check(f"budget {used}", want in o, o)
# Reminder on next draw day (Fri 25/12) with the same numbers; nothing the day after.
d = fresh(); o = run(d, ["23-12-2026"], page("23/12/2026", 70))
nums = [l.strip() for l in o.splitlines() if l.startswith("   ")][0]
r = run(d, ["remind"], now="25-12-2026"); check("remind on draw day", r.startswith("REMIND") and nums in r, r)
r = run(d, ["remind"], now="26-12-2026"); check("no remind next day", r == "NOREMIND", r)
# Scoring: the alert line is scored at the next Mega draw; a 3-number match shows as LUCK.
c = [int(x) for x in nums.split()]
res = " ".join(f"{x:02d}" for x in sorted(c[:3] + [n for n in range(1, 46) if n not in c][:3]))
o = run(d, ["25-12-2026"], page("25/12/2026", 75, res=res, draw="1606")); check("luck scored 3", "trùng 3 số" in o and "CÓ GIẢI" in o, o)
log = [json.loads(l) for l in open(os.path.join(d, "luck-log.jsonl"))]
check("every draw gets an evaluation with the ghost ticket", "Vé ma" in o and "#1606" in o, o)
check("shadow lines logged and scored", sum(1 for r in log if r.get("shadow")) == 2 and any(r.get("shadow") and r.get("hits") is not None for r in log))
# Duplicate run on the same draw never alerts twice.
o = run(d, ["25-12-2026"], page("25/12/2026", 75, res=res, draw="1606")); check("duplicate run", o.startswith("DUP"), o)
# Missing or broken page.
o = run(fresh(), ["23-12-2026"], "<html>maintenance</html>"); check("no result", o.startswith("NORESULT"), o)
o = run(fresh(), ["21-12-2026"], ""); check("monday no draw", o == "NODRAW", o)
# Morning brief: on Friday 25/12 the Mega alert from 23/12 is due -> MUA with the same numbers.
d2 = fresh(); o = run(d2, ["23-12-2026"], page("23/12/2026", 70)); nums2 = [l.strip() for l in o.splitlines() if l.startswith("   ")][0]
m = run(d2, ["morning"], now="25-12-2026"); check("morning brief buy", m.startswith("MORNING") and "MUA 1 vé" in m and nums2 in m, m)
m = run(d2, ["morning"], now="28-12-2026"); check("morning brief monday", "không có kỳ quay" in m, m)
# Monthly report runs and counts.
r = run(d, ["report"], now="01-01-2027"); check("report", r.startswith("REPORT 📅 Báo cáo tháng 12/2026") and "Kỳ đã kiểm" in r, r)
print(f"selftest: {ok} passed, {fail} failed"); sys.exit(1 if fail else 0)
