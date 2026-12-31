#!/usr/bin/env python3
"""End-to-end checks on made-up draws: a fair lottery stays quiet, and each planted fraud is caught."""
import datetime as dt, json, math, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import collect
rng = np.random.default_rng(7); C = math.comb; bad = 0
def check(name, ok, info=""):
    global bad; bad += not ok; print("ok  " if ok else "FAIL", name, "" if ok else info)

def make(N, T, end, days, bonus, rig=0.0, draw=None):
    ds, d = [], dt.date.fromisoformat(end)
    while len(ds) < T:
        if d.weekday() in days: ds.append(d)
        d -= dt.timedelta(days=1)
    rows, J = [], 12e9
    for i, d in enumerate(reversed(ds)):
        c = rng.permutation(N)[:7] + 1 if draw is None else np.array(draw(i))
        tick = 1.2e6; p3 = C(6, 3) * C(N - 6, 3) / C(N, 6)
        won = int(rng.random() < (1 - math.exp(-tick / C(N, 6))) * (1 - rig)); J = J + 2e9
        r = dict(id=i + 1, date=str(d), nums=sorted(map(int, c[:6])), n_j1=won, v_j1=J, n_t3=int(rng.poisson(tick * p3)))
        if bonus: r["bonus"] = int(c[6])
        if won: J = 12e9
        rows.append(r)
    return rows

def run(mega, power, now, d=None):
    d = d or tempfile.mkdtemp()
    for n, rows in (("mega", mega), ("power", power)):
        open(f"{d}/{n}.jsonl", "w").writelines(json.dumps(r) + "\n" for r in rows)
    p = subprocess.run([sys.executable, f"{HERE}/lab.py"], capture_output=True, text=True, env={**os.environ, "LAB_DIR": d, "LAB_NOW": now})
    return p.stdout + p.stderr, d

M = make(45, 700, "2026-12-30", {2, 4, 6}, 0); P = make(55, 700, "2026-12-31", {1, 3, 5}, 1)
o, d = run(M[:-1], P[:-1], "2026-12-30T10:00:00+07:00")
check("fair lottery is quiet", o.startswith("OK"), o)
lines = [json.loads(l) for l in open(f"{d}/predictions.jsonl")]
check("predictions locked for the next draws", {p["for"] for p in lines} == {"2026-12-30", "2026-12-31"}, str([p["for"] for p in lines]))
o, _ = run(M, P, "2026-12-31T20:15:00+07:00", d)
new = [json.loads(l) for l in open(f"{d}/predictions.jsonl")]
check("locked sets unchanged and scored", all(a["sets"] == b["sets"] and "hits" in b for a, b in zip(lines, new)), o)
check("next draw is not one already held", {p["for"] for p in new[2:]} == {"2027-01-01", "2027-01-02"}, str([p["for"] for p in new]))
o2, _ = run(M, P, "2026-12-31T20:20:00+07:00", d)
check("second run adds nothing", len(open(f"{d}/predictions.jsonl").readlines()) == len(new) and "Kết quả:" not in o2, o2)
o, _ = run(make(45, 1200, "2026-12-30", {2, 4, 6}, 0, rig=0.7), P, "2026-12-31T20:15:00+07:00")
check("jackpots held back are caught", o.startswith("SIGNAL") and "kỳ vọng" in o, o)
bias = np.ones(45); bias[:6] = 1.8; bias /= bias.sum()
o, _ = run(make(45, 1200, "2026-12-30", {2, 4, 6}, 0, draw=lambda i: rng.choice(45, 7, replace=False, p=bias) + 1), P, "2026-12-31T20:15:00+07:00")
check("biased balls are caught", "vượt ngẫu nhiên" in o, o)
T = dict(P[-1], id=P[-1]["id"] + 1, date="2027-01-02"); T["nums"] = sorted(P[-5]["nums"][:5] + [P[-5]["bonus"]]); T["bonus"] = P[-5]["nums"][5]
run(M, P, "2026-12-31T20:15:00+07:00", d); o, _ = run(M, P + [T], "2027-01-02T20:15:00+07:00", d)
check("a 7-ball repeat is caught", "trùng toàn bộ bóng" in o, o)
def msvc(s, N, k):
    a = []
    while len(a) < k:
        s = (s * 214013 + 2531011) & 0xFFFFFFFF; x = (s >> 16 & 0x7FFF) % N + 1
        if x not in a: a.append(x)
    return a
base = int(dt.datetime(2027, 1, 2, tzinfo=dt.timezone(dt.timedelta(hours=7))).timestamp()); c = msvc(base + 65000, 55, 7)
S = dict(P[-1], id=P[-1]["id"] + 1, date="2027-01-02", nums=sorted(c[:6]), bonus=c[6]); d3 = tempfile.mkdtemp()
run(M, P, "2026-12-31T20:15:00+07:00", d3); o, _ = run(M, P + [S], "2027-01-02T20:15:00+07:00", d3)
check("a time-seeded generator is caught", "khớp seed" in o and "msvc reject 65000" in o, o)
page = '<div class="box-result-detail">Kỳ vé: <span>#01425</span> | Ng&agrave;y quay thưởng 17/11/2026' + "".join(f'<div class="finnish{i} bool">{n:02d}</div>' for i, n in enumerate([6, 20, 36, 41, 49, 52, 34], 1)) + \
       "<td>Jackpot 1</td><td><i>&nbsp;</i></td><td>0</td><td><b>40,971,513,000<sup>đ</sup></b></td><td>Jackpot 2</td><td></td><td>15</td><td>243,376,917<sup>đ</sup></td><td>Giải ba</td><td></td><td>21,260</td><td>50,000<sup>đ</sup></td>"
r = collect.parse(page, 7)
check("page parser", r and r[0]["bonus"] == 34 and r[0]["n_j1"] == 0 and r[0]["n_j2"] == 15 and r[0]["n_t3"] == 21260 and r[0]["v_j1"] == 40971513000, str(r))
import lab
fair = [[int(x) for x in rng.hypergeometric(6, 49, 6, 200)] for _ in range(2000)]
es = [lab.evalue([h], 55) for h in fair]
check("e-value stays under 20 for fair draws", np.mean(np.array(es) >= 20) <= 0.05, str(np.mean(np.array(es) >= 20)))
check("e-value grows when a method works", lab.evalue([[int(x) for x in rng.hypergeometric(6, 49, 6, 200) + (rng.random(200) < .5)]], 55) > 20)
print("selftest:", "FAILED" if bad else "all passed"); sys.exit(bool(bad))
