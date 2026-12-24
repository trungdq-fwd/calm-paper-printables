#!/usr/bin/env python3
"""Backtest TILAS Luck rules on the full jackpot history (minhchinh.com statistics table).
Usage: backtest.py mega.html power.html  -> prints a markdown report.
A draw counts as 'won' when the next draw's jackpot is lower (reset)."""
import re, sys, collections, math
RULES = {"mega": dict(file=sys.argv[1], alert=65, be=100, add=2, N=8_145_060, fixed=1370, j2=0),
         "power": dict(file=sys.argv[2], alert=257, be=280, add=3, N=28_989_675, fixed=1317, j2=6)}
BUDGET, PRICE = 1_000_000, 10_000

def series(path):
    h = open(path, encoding="utf8", errors="ignore").read()
    out = []
    for tr in re.findall(r"<tr>(.*?)</tr>", h, flags=re.S):
        td = [re.sub(r"<[^>]+>|\s+", " ", x).strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)]
        if len(td) >= 3 and re.match(r"\d\d/\d\d/\d{4}", td[0]) and re.fullmatch(r"[\d,]+", td[2]):
            dd, mm, yy = td[0][:10].split("/")
            out.append((f"{yy}-{mm}-{dd}", float(td[2].replace(",", "")) / 1e9, 0))
    return sorted(out)  # (yyyy/mm/dd-ish key, J, J2)

print("# Kiểm thử ngược luật TILAS Luck\n")
for game, R in RULES.items():
    s = series(R["file"])
    err, alerts, yrs = [], collections.Counter(), collections.defaultdict(lambda: [0, 0, 0])  # year: [alert draws, tickets, cost]
    wins_after_alert = 0; lam_hist = []
    for i in range(len(s) - 2):
        (day, J, J2), (_, Jn, _) = s[i], s[i + 1]
        won = Jn < J - 0.01
        if won: continue
        # The bot runs after draw i (not won) and advises for draw i+1.
        Jp = s[i - 1][1] if i else J
        est = J + (J - Jp) if 0 < J - Jp < 0.3 * J else J * 1.06 + R["add"]   # same estimator as check.py
        err.append(abs(est - Jn) / Jn)
        if J < R["alert"]: continue
        k = 10 if est >= R["be"] else 1
        y = day[:4]; spent = yrs[y][2]
        k = min(k, max(0, (BUDGET - spent) // PRICE))
        if k == 0: alerts["budget-out"] += 1; continue
        yrs[y][0] += 1; yrs[y][1] += k; yrs[y][2] += k * PRICE; alerts[f"buy-{k}"] += 1
        if s[i + 2][1] < Jn - 0.01: wins_after_alert += 1   # someone won the draw we would have played
    n_years = (int(s[-1][0][:4]) - int(s[0][0][:4])) + 1
    print(f"## {game.capitalize()}: {len(s)} kỳ, {s[0][0][:4]}–{s[-1][0][:4]}\n")
    print(f"- Kỳ được gợi ý mua: {sum(v for k, v in alerts.items() if k.startswith('buy'))} ({dict(alerts)})")
    print(f"- Trong các kỳ đó, có người trúng jackpot: {wins_after_alert}")
    print(f"- Sai số ước tính jackpot kỳ sau (J + mức tăng kỳ trước): trung vị {sorted(err)[len(err)//2]*100:.1f}%, 90% kỳ dưới {sorted(err)[int(len(err)*.9)]*100:.1f}%")
    print("- Theo năm (kỳ mua / vé / tiền):")
    for y in sorted(yrs):
        print(f"  - {y}: {yrs[y][0]} / {yrs[y][1]} / {yrs[y][2]:,}đ")
    tot = sum(v[2] for v in yrs.values())
    print(f"- Trung bình: {tot / n_years:,.0f}đ/năm. Năm cao nhất: {max((v[2] for v in yrs.values()), default=0):,}đ (trần {BUDGET:,}đ).\n")
