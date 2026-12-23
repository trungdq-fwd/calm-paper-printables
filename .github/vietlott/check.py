#!/usr/bin/env python3
"""Vietlott jackpot watcher (thread 00). Usage: check.py [dd-mm-yyyy]
Reads the draw result from minhchinh.com (vietlott.vn blocks bots).
Prints one line: NODRAW / NOALERT ... / ALERT ... (with suggested numbers)."""
import sys, re, secrets, datetime, urllib.request
TZ = datetime.timezone(datetime.timedelta(hours=7))
d = datetime.datetime.strptime(sys.argv[1], "%d-%m-%Y") if len(sys.argv) > 1 else datetime.datetime.now(TZ)
wd = d.weekday()  # Mon=0
# Mega 6/45: Wed, Fri, Sun. Power 6/55: Tue, Thu, Sat.
G = {"mega": dict(name="Mega 6/45", url="xs-mega-645-ket-qua-mega-645", n=45, alert=65, be=100, days={2, 4, 6}),
     "power": dict(name="Power 6/55", url="xs-power-655-ket-qua-power-655", n=55, alert=257, be=280, days={1, 3, 5})}
game = next((k for k, g in G.items() if wd in g["days"]), None)
if not game:
    print("NODRAW"); sys.exit()
g = G[game]
url = f"https://www.minhchinh.com/{g['url']}-ngay-{d:%d-%m-%Y}.html"
html = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf8", "ignore")
s = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", html, flags=re.S)))
m = re.search(r"Giải Trùng khớp Số lượng Giá trị Jackpot(?: 1)? ([\d,]+) ([\d,]+)", s)
if not m or f"{d:%d/%m/%Y}" not in s[:3000]:
    print(f"NORESULT {g['name']} {d:%d/%m/%Y} {url}"); sys.exit()
winners, J = int(m.group(1).replace(",", "")), int(m.group(2).replace(",", "")) / 1e9
# --- Luck log: score pending suggestions for this game against today's result ---
import json, os, math
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "luck-log.jsonl")
rm = re.search(r"QSMT kỳ #\d+ ngày " + re.escape(f"{d:%d/%m/%Y}") + r" ((?:\d\d ){6})", s)
luck = ""
if rm and os.path.exists(LOG):
    res = set(int(x) for x in rm.group(1).split())
    rows = [json.loads(l) for l in open(LOG) if l.strip()]
    for r in rows:
        if r["game"] == game and r.get("hits") is None and r["for"] <= f"{d:%Y-%m-%d}":
            r["hits"] = [len(res & set(c)) for c in r["lines"]]; r["date"] = f"{d:%Y-%m-%d}"
            luck = f" LUCK: {len(r['lines'])} dãy của TILAS trùng {r['hits']} số (từ 3 số là trúng giải)."
    open(LOG, "w").write("".join(json.dumps(r) + "\n" for r in rows))

def pick(n):
    # Uniform random, rejecting combos many people pick (to lower split risk).
    while True:
        c = sorted(secrets.SystemRandom().sample(range(1, n + 1), 6))
        if sum(x > 31 for x in c) < 2: continue            # birthday numbers
        if any(c[i+2] - c[i] == 2 for i in range(4)): continue  # 3 in a row
        if len({x // 10 for x in c}) < 3: continue         # clustered
        if len({x % 10 for x in c}) < 4: continue          # same last digit / columns
        if len({c[i+1] - c[i] for i in range(5)}) == 1: continue  # arithmetic
        if sum(x % 7 == 0 for x in c) >= 4: continue       # multiplication patterns
        return c

if winners > 0:
    print(f"NOALERT {g['name']} {d:%d/%m} jackpot {J:.1f} ty WON by {winners}, resets.{luck}"); sys.exit()
nxt = J * 1.06 + (2 if game == "mega" else 3)  # rough next-draw estimate
if J < g["alert"]:
    print(f"NOALERT {g['name']} {d:%d/%m} jackpot {J:.1f} ty, not won, next ~{nxt:.0f} ty (alert >= {g['alert']}).{luck}"); sys.exit()
big = nxt >= g["be"]
k = 20 if big else 1  # strategy: 20 tickets only at/above EV breakeven, else 1 ticket for fun
lines = []
while len(lines) < k:
    c = pick(g["n"])
    if all(len(set(c) & set(o)) <= 2 for o in lines): lines.append(c)  # spread lines
nums = " | ".join(" ".join(f"{x:02d}" for x in c) for c in lines)
ev = "VƯỢT mức hòa vốn kỳ vọng -> mua 20 vé (200k)" if big else f"dưới mức hòa vốn ~{g['be']} tỷ -> chỉ 1 vé (10k)"
open(LOG, "a").write(json.dumps({"game": game, "for": f"{d + datetime.timedelta(days=1):%Y-%m-%d}", "jackpot": round(nxt), "lines": lines}) + "\n")
print(f"ALERT {g['name']}: kỳ tới jackpot ~{nxt:.0f} tỷ (kỳ {d:%d/%m} {J:.1f} tỷ, chưa ai trúng), {ev}. Số: {nums}.{luck}")
