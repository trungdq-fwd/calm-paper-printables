#!/usr/bin/env python3
"""TILAS Luck - Vietlott jackpot watcher.
Usage: check.py [dd-mm-yyyy] | remind | report
Reads draw results from minhchinh.com (vietlott.vn blocks bots).
First output line: NODRAW / NORESULT / NOALERT / ALERT / REMIND / NOREMIND / REPORT.
Test hooks: VL_HTML=<file> replaces the web page, VL_DIR=<dir> holds the logs, VL_NOW=dd-mm-yyyy."""
import sys, re, secrets, datetime, urllib.request, json, os

TZ = datetime.timezone(datetime.timedelta(hours=7))
DIR = os.environ.get("VL_DIR") or os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(DIR, "luck-log.jsonl")      # every suggested line (real + shadow) and its hits
AUDIT = os.path.join(DIR, "audit.jsonl")       # one row per draw checked: for the bot scorecard
NAMES = {"mega": "Mega 6/45", "power": "Power 6/55"}
BUDGET = 1_000_000  # VND per year, entertainment only
# Mega 6/45: Wed, Fri, Sun. Power 6/55: Tue, Thu, Sat.
G = {"mega": dict(name="Mega 6/45", url="xs-mega-645-ket-qua-mega-645", n=45, alert=65, be=100, days={2, 4, 6}),
     "power": dict(name="Power 6/55", url="xs-power-655-ket-qua-power-655", n=55, alert=257, be=280, days={1, 3, 5})}

now = datetime.datetime.strptime(os.environ["VL_NOW"], "%d-%m-%Y") if os.environ.get("VL_NOW") else datetime.datetime.now(TZ)
load = lambda p: [json.loads(l) for l in open(p) if l.strip()] if os.path.exists(p) else []
save = lambda p, rs: open(p, "w").write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs))
fmt = lambda c: " ".join(f"{x:02d}" for x in c)
ty = lambda x: f"{x:,.1f}".replace(",", " ").replace(".", ",").replace(" ", ".") + " tỷ"   # 23,3 tỷ
vnd = lambda x: f"{x:,.0f}".replace(",", ".") + "đ"                                      # 1.000.000đ
block = lambda lines: "\n".join(f"   {fmt(c)}" for c in lines)
WD = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]
rows = load(LOG)
real = [r for r in rows if not r.get("shadow")]
mode = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1][:1].isdigit() else "check"

if mode == "remind":  # afternoon of draw day, before sales close
    due = [r for r in real if r["for"] == f"{now:%Y-%m-%d}" and r.get("hits") is None]
    if due:
        out = ["REMIND ⏰ Nhắc mua vé hôm nay (trước 17:30)"]
        for r in due:
            out += ["", f"🎯 {NAMES[r['game']]} · jackpot ~{ty(r['jackpot'])}", f"🎟 Mua {len(r['lines'])} vé:", block(r["lines"])]
            if r.get("note"): out += [r["note"]]
        print("\n".join(out))
    else: print("NOREMIND")
    sys.exit()

if mode == "morning":  # 08:00 daily brief: today's draw, jackpot vs threshold, what to buy, budget
    au = load(AUDIT)
    today = f"{now:%Y-%m-%d}"
    spent = sum(len(r["lines"]) for r in real if r["for"][:4] == today[:4]) * 10000
    out = [f"MORNING ☀️ TILAS Luck · {now:%d/%m} ({WD[now.weekday()]})"]
    for k, g in G.items():
        last = [a for a in au if a["game"] == k]
        if not last: continue
        a = last[-1]
        est = a.get("next_est") or (0 if a["winners"] else a["jackpot"])
        when = "hôm nay quay" if now.weekday() in g["days"] else "kỳ tới"
        due = [r for r in real if r["game"] == k and r["for"] == today and r.get("hits") is None]
        out += ["", f"🎯 {g['name']} · {when}"]
        if a["winners"]:
            out += [f"• Kỳ {a['date'][8:10]}/{a['date'][5:7]} vừa nổ jackpot", "• Giải quay về mức khởi điểm", "❌ KHÔNG MUA"]
        elif due:
            n = sum(len(r["lines"]) for r in due)
            out += [f"• Jackpot: ~{ty(est)}", f"✅ MUA {n} vé trước 17:30:", block([c for r in due for c in r["lines"]])]
        else:
            gap = g["alert"] - est
            out += [f"• Jackpot: ~{ty(est)}", f"• Ngưỡng mua: {g['alert']} tỷ" + (f" (thiếu {gap:.0f} tỷ)" if gap > 0 else ""),
                    "❌ KHÔNG MUA" if gap > 0 else "⏳ Đạt ngưỡng, chờ bot xác nhận sau kỳ quay"]
    if now.weekday() == 0: out += ["", "Hôm nay không có kỳ quay Mega/Power."]
    out += ["", f"💰 Ngân sách năm: {vnd(spent)} / {vnd(BUDGET)}"]
    print("\n".join(out)); sys.exit()

if mode == "report":  # monthly luck + year-to-date budget
    last = (now.replace(day=1) - datetime.timedelta(days=1)).strftime("%Y-%m")
    y = [r for r in real if r["for"][:4] == last[:4]]
    mo = [r for r in real if r["for"][:7] == last]
    sh = [r for r in rows if r.get("shadow") and r["for"][:7] == last and r.get("hits") is not None]
    spend = lambda rs: sum(len(r["lines"]) for r in rs) * 10000
    prizes = lambda rs: sum(h >= 3 for r in rs for h in (r.get("hits") or []))
    au = [a for a in load(AUDIT) if a["date"][:7] == last]
    print("\n".join([f"REPORT 📅 Báo cáo tháng {last[5:]}/{last[:4]}", "",
                     f"• Kỳ đã kiểm: {len(au)}", f"• Kỳ gợi ý mua: {len(mo)}", f"• Tiền vé: {vnd(spend(mo))}",
                     f"• Vé trúng giải: {prizes(mo)}", f"• Vé ma (không mua): {len(sh)} vé, {prizes(sh)} trúng", "",
                     f"💰 Năm {last[:4]}: {vnd(spend(y))} / {vnd(BUDGET)}"]))
    sys.exit()

d = datetime.datetime.strptime(sys.argv[1], "%d-%m-%Y") if len(sys.argv) > 1 and mode == "check" else now
game = next((k for k, g in G.items() if d.weekday() in g["days"]), None)
if not game:
    print("NODRAW"); sys.exit()
g = G[game]
url = f"https://www.minhchinh.com/{g['url']}-ngay-{d:%d-%m-%Y}.html"
if os.environ.get("VL_HTML"):
    html = open(os.environ["VL_HTML"], encoding="utf8").read()
else:
    html = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf8", "ignore")
s = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", html, flags=re.S)))
m = re.search(r"Giải Trùng khớp Số lượng Giá trị Jackpot(?: 1)? ([\d,]+) ([\d,]+)", s)
rm = re.search(r"QSMT kỳ #(\d+) ngày " + re.escape(f"{d:%d/%m/%Y}") + r" ((?:\d\d ){6})", s)
if not m or not rm:
    print(f"NORESULT {g['name']} {d:%d/%m/%Y} {url}"); sys.exit(2)  # non-zero: the workflow retries
winners, J = int(m.group(1).replace(",", "")), int(m.group(2).replace(",", "")) / 1e9
draw_no, res = rm.group(1), [int(x) for x in rm.group(2).split()]

if any(a["game"] == game and a["date"] == f"{d:%Y-%m-%d}" for a in load(AUDIT)):
    print(f"DUP {g['name']} {d:%d/%m} already checked"); sys.exit()  # re-runs never double-alert
# Score every pending line of this game (real and shadow) against today's result.
luck, ghost = "", ""
for r in rows:
    if r["game"] == game and r.get("hits") is None and r["for"] <= f"{d:%Y-%m-%d}":
        r["hits"] = [len(set(res) & set(c)) for c in r["lines"]]; r["date"] = f"{d:%Y-%m-%d}"
        if r.get("shadow"):
            ghost = f"\n👻 Vé ma: {fmt(r['lines'][0])} · trùng {r['hits'][0]} số"
        else:
            h = r["hits"]
            luck = (f"\n🍀 Vé TILAS đã mua: trùng {', '.join(map(str, h))} số" if len(h) <= 5 else
                    f"\n🍀 Vé TILAS đã mua: {len(h)} vé, {sum(x >= 3 for x in h)} vé trúng giải, cao nhất trùng {max(h)} số") + \
                   (" 🎉 CÓ GIẢI!" if max(h) >= 3 else "")

def pick(n):
    # Uniform random, rejecting combos many people pick (to lower split risk).
    while True:
        c = sorted(secrets.SystemRandom().sample(range(1, n + 1), 6))
        if sum(x > 31 for x in c) < 2: continue                  # birthday numbers
        if any(c[i+2] - c[i] == 2 for i in range(4)): continue   # 3 in a row
        if len({x // 10 for x in c}) < 3: continue               # clustered
        if len({x % 10 for x in c}) < 4: continue                # same last digit / columns
        if len({c[i+1] - c[i] for i in range(5)}) == 1: continue # arithmetic
        if sum(x % 7 == 0 for x in c) >= 4: continue             # multiplication patterns
        return c

nxt_day = next(d + datetime.timedelta(days=i) for i in range(1, 8) if (d + datetime.timedelta(days=i)).weekday() in g["days"])
# Next-draw jackpot = this jackpot + the last increase (backtest: median error ~0.7%, vs ~6% for J*1.06+c).
prev = [a for a in load(AUDIT) if a["game"] == game and a["date"] < f"{d:%Y-%m-%d}"]
step = J - prev[-1]["jackpot"] if prev and prev[-1]["winners"] == 0 and 0 < J - prev[-1]["jackpot"] < 0.3 * J else None
nxt = 0 if winners else (J + step if step else J * 1.06 + (2 if game == "mega" else 3))
# Shadow line: picked every draw, never sent, scored next draw -> tests picking + scoring at no cost.
rows.append({"game": game, "for": f"{nxt_day:%Y-%m-%d}", "jackpot": round(nxt), "lines": [pick(g["n"])], "shadow": True})

if winners:
    decision, k, msg = "reset", 0, f"NOALERT 📊 {g['name']} · kỳ #{draw_no} ({d:%d/%m})\n• Kết quả: {fmt(res)}\n• Jackpot: {ty(J)} · 💥 NỔ, {winners} vé trúng\n• Kỳ tới quay về mức khởi điểm\n❌ KHÔNG MUA{ghost}{luck}"
elif J < g["alert"]:
    decision, k, msg = "no-buy", 0, f"NOALERT 📊 {g['name']} · kỳ #{draw_no} ({d:%d/%m})\n• Kết quả: {fmt(res)}\n• Jackpot: {ty(J)} · chưa ai trúng\n• Kỳ tới ({nxt_day:%d/%m}): ~{ty(nxt)}\n• Ngưỡng mua: {g['alert']} tỷ (thiếu {g['alert'] - nxt:.0f} tỷ)\n❌ KHÔNG MUA{ghost}{luck}"
else:
    big = nxt >= g["be"]
    k = 10 if big else 1  # 10 tickets at/above EV breakeven (cut from 20 until verified), else 1
    spent = sum(len(r["lines"]) for r in real if r["for"][:4] == f"{nxt_day:%Y}") * 10000
    k = min(k, max(0, (BUDGET - spent) // 10000))
    if k == 0:
        decision, msg = "budget-out", f"NOALERT 📊 {g['name']} · kỳ #{draw_no} ({d:%d/%m})\n• Kết quả: {fmt(res)}\n• Jackpot: {ty(J)} · đạt ngưỡng\n• Đã hết ngân sách {vnd(BUDGET)} của năm\n❌ KHÔNG MUA{ghost}{luck}"
    else:
        lines = []
        while len(lines) < k:
            c = pick(g["n"])
            if all(len(set(c) & set(o)) <= 2 for o in lines): lines.append(c)  # spread lines
        rows.append({"game": game, "for": f"{nxt_day:%Y-%m-%d}", "jackpot": round(nxt), "lines": lines})
        ev = f"vượt mức hòa vốn {g['be']} tỷ" if big else f"dưới mức hòa vốn {g['be']} tỷ"
        decision = f"buy-{k}"
        msg = (f"ALERT ✅ MUA · {g['name']} kỳ {nxt_day:%d/%m} ({WD[nxt_day.weekday()]})\n"
               f"• Jackpot dự kiến: ~{ty(nxt)} ({ev})\n"
               f"• Kỳ #{draw_no} ({d:%d/%m}): {ty(J)}, chưa ai trúng · kết quả {fmt(res)}\n"
               f"🎟 Mua {k} vé ({vnd(k * 10000)}):\n" + block(lines) + f"{ghost}{luck}")

save(LOG, rows)
audit = load(AUDIT)
audit.append({"date": f"{d:%Y-%m-%d}", "game": game, "draw": draw_no, "jackpot": round(J, 3), "winners": winners,
              "result": res, "next_est": round(nxt, 1), "decision": decision, "tickets": k, "checked_at": f"{now:%Y-%m-%d %H:%M}"})
save(AUDIT, audit)
print(msg)
