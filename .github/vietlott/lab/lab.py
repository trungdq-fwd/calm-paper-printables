#!/usr/bin/env python3
"""Vietlott Lab: runs after every draw. Scores yesterday's locked predictions, looks for traces of a rigged or
pseudo-random draw, tests jackpot wins against tickets sold, locks predictions for the next draw, prints a report.
First output line = OK or SIGNAL. State: predictions.jsonl (locked before the draw), state.json. LAB_DIR overrides the folder."""
import datetime as dt, json, math, os, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from methods import METHODS, top6
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.environ.get("LAB_DIR") or HERE
VN = dt.timezone(dt.timedelta(hours=7))
G = {"mega": dict(name="Mega 6/45", N=45, days={2, 4, 6}), "power": dict(name="Power 6/55", N=55, days={1, 3, 5})}
C = math.comb; WARM = 200
now = dt.datetime.fromisoformat(os.environ["LAB_NOW"]) if os.environ.get("LAB_NOW") else dt.datetime.now(VN)
rd = lambda f: [json.loads(l) for l in open(f"{DIR}/{f}")] if os.path.exists(f"{DIR}/{f}") else []
def wr(f, rows):
    with open(f"{DIR}/{f}", "w") as o: o.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
fmt = lambda c: " ".join(f"{x:02d}" for x in c)
day = lambda s: dt.date.fromisoformat(s)
dm = lambda s: f"{s[8:10]}/{s[5:7]}"
vn = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")

def matrix(rows, N):
    H = np.zeros((len(rows), N), np.int8)
    for i, r in enumerate(rows): H[i, np.array(r["nums"]) - 1] = 1
    return H, np.array([day(r["date"]).weekday() for r in rows])

def zscore(hits, N):
    p = 6 / N; return (np.mean(hits) - 6 * p) / math.sqrt(6 * p * (1 - p) * (N - 6) / (N - 1) / len(hits))

def evalue(hits_by_method, N, theta=1.3):
    """Always-valid evidence against a fair draw, live draws only. Each method bets on its locked set: a set holding h
    of the six picks gets weight theta^h over all C(N,6) outcomes. The average over all methods is fixed in advance,
    so checking after every draw is allowed; under a fair draw it exceeds 20 with probability at most 5%."""
    norm = sum(C(6, h) * C(N - 6, 6 - h) * theta ** h for h in range(7)) / C(N, 6)
    return float(np.mean([math.exp(sum(h * math.log(theta) - math.log(norm) for h in hs)) for hs in hits_by_method])) if hits_by_method else 1.0

def next_draw(last, g):
    d = max(day(last) + dt.timedelta(days=1), now.date() + dt.timedelta(days=now.hour >= 18))  # never predict a draw already held
    while d.weekday() not in g["days"]: d += dt.timedelta(days=1)
    return d

def jackpot_test(rows, N):
    """Tickets sold are estimated from the 3-match winners; fair draws give jackpots = tickets / C(N,6)."""
    p3 = C(6, 3) * C(N - 6, 3) / C(N, 6); use = [r for r in rows if r.get("n_t3") and "n_j1" in r]
    lam = np.array([r["n_t3"] / p3 / C(N, 6) for r in use]); win = np.array([r["n_j1"] > 0 for r in use])
    P = 1 - np.exp(-lam); J = np.array([r["v_j1"] * max(r["n_j1"], 1) for r in use])
    def z(m): v = (P[m] * (1 - P[m])).sum(); return (win[m].sum() - P[m].sum()) / math.sqrt(v) if v > 0 else 0.0
    allm = np.ones(len(use), bool); q = np.quantile(J, [1 / 3, 2 / 3])
    groups = {"tất cả": allm, "jackpot thấp": J <= q[0], "jackpot vừa": (J > q[0]) & (J <= q[1]), "jackpot cao": J > q[1]}
    return {k: dict(draws=int(m.sum()), won=int(win[m].sum()), expected=round(float(P[m].sum()), 1), z=round(float(z(m)), 2)) for k, m in groups.items()}

def seed_hits(r, N):
    exe = os.path.join(tempfile.gettempdir(), "seedscan")
    if not os.path.exists(exe): subprocess.run(["gcc", "-O2", "-o", exe, f"{HERE}/seedscan.c"], check=True)
    balls = r["nums"] + ([r["bonus"]] if "bonus" in r else [])
    base = int(dt.datetime.combine(day(r["date"]), dt.time(), VN).timestamp())
    return subprocess.run([exe], input=f"{base} {N} {len(balls)} " + " ".join(map(str, balls)), capture_output=True, text=True, check=True).stdout.split("\n")[:-1]

def main():
    st = json.load(open(f"{DIR}/state.json")) if os.path.exists(f"{DIR}/state.json") else {}
    preds = rd("predictions.jsonl"); out, sig = [], []
    for k, g in G.items():
        N = g["N"]; rows = rd(f"{k}.jsonl"); by = {r["date"]: r for r in rows}
        H, wd = matrix(rows, N); s = st.setdefault(k, {"last": rows[-1]["id"], "seed_hits": []})
        new = [r for r in rows if r["id"] > s["last"]]
        for p in preds:                                                       # score locked predictions
            if p["game"] == k and "hits" not in p and p["for"] in by:
                p["hits"] = {m: len(set(c) & set(by[p["for"]]["nums"])) for m, c in p["sets"].items()}
        for r in new:
            out += ["", f"🎯 {g['name']} · kỳ #{r['id']} ({dm(r['date'])})", f"• Kết quả: {fmt(r['nums'])}" + (f" | {r['bonus']:02d}" if "bonus" in r else "")]
            if "n_j1" in r: out.append(f"• Jackpot: {vn(r['v_j1'] * max(r['n_j1'], 1) / 1e9, 1)} tỷ · " + (f"💥 {r['n_j1']} vé trúng" if r["n_j1"] else "chưa ai trúng"))
            old = [q for q in rows if q["id"] < r["id"]]
            best = max(old, key=lambda q: (len(set(q["nums"]) & set(r["nums"])), q["id"])); o = len(set(best["nums"]) & set(r["nums"]))
            full = lambda q: set(q["nums"]) | ({q["bonus"]} if "bonus" in q else set())
            twin = [q for q in old if len(full(q)) == len(full(r)) and full(q) == full(r)]
            if twin: sig.append(f"{g['name']} #{r['id']} trùng toàn bộ bóng với kỳ #{twin[-1]['id']} ({twin[-1]['date']})")
            elif o >= 5: sig.append(f"{g['name']} #{r['id']} trùng {o} số với kỳ #{best['id']} ({best['date']})")
            out.append(f"• Kỳ cũ giống nhất: #{best['id']}, trùng {o} số")
            h = seed_hits(r, N); s["seed_hits"] += [f"{r['id']} {x}" for x in h]
            out.append(f"• Dò seed theo giờ quay: {'có ' + str(len(h)) + ' khớp, chờ kỳ sau xác nhận' if h else 'không khớp'}")
            if h and k == "power": sig.append(f"{g['name']} #{r['id']} khớp seed: {h[0]}")
        if new: s["last"] = new[-1]["id"]
        jt = jackpot_test(rows, N); s["jackpot_test"] = jt
        for name, v in jt.items():
            if abs(v["z"]) >= 3.5: sig.append(f"{g['name']}, {name}: jackpot nổ {v['won']} kỳ, kỳ vọng {v['expected']} (z={v['z']})")
        # backtest every method on the full history, plus the live record
        bt = {m: [int(H[t][np.array(top6(f(H[:t], wd[:t], wd[t]))) - 1].sum()) for t in range(WARM, len(H))] for m, f in METHODS.items()}
        live = {m: [p["hits"][m] for p in preds if p["game"] == k and m in p.get("hits", {})] for m in METHODS}
        s["methods"] = {m: dict(back=round(float(np.mean(bt[m])), 4), z=round(float(zscore(bt[m], N)), 2), live_n=len(live[m]),
                                live=round(float(np.mean(live[m])), 3) if live[m] else None, live_z=round(float(zscore(live[m], N)), 2) if live[m] else None) for m in METHODS}
        real = {m: v for m, v in s["methods"].items() if "đối chứng" not in m}
        for m, v in real.items():
            if v["z"] >= 3.5: sig.append(f"{g['name']}, phương pháp '{m}' vượt ngẫu nhiên trên lịch sử (z={v['z']})")
        s["e_value"] = round(evalue([live[m] for m in METHODS], N), 4)
        if s["e_value"] >= 20: sig.append(f"{g['name']}: bằng chứng thực tế chống lại ngẫu nhiên, e={s['e_value']}")
        lead = max(real, key=lambda m: real[m]["z"]); s["lead"] = lead
        nd = str(next_draw(rows[-1]["date"], g))
        cur = next((p for p in preds if p["game"] == k and p["for"] == nd), None)
        if not cur:                                                            # a locked prediction is never rewritten
            cur = dict(game=k, **{"for": nd}, after=rows[-1]["id"], locked=now.isoformat(timespec="seconds"), lead=lead,
                       sets={m: top6(f(H, wd, day(nd).weekday())) for m, f in METHODS.items()}); preds.append(cur)
        s["next"] = nd
        lv = real[cur["lead"]] if cur["lead"] in real else real[lead]
        out += ["", f"🔮 {g['name']} · dự báo thử kỳ {dm(nd)}", f"   {fmt(cur['sets'][cur['lead']])}", f"• Phương pháp: {cur['lead']}",
                f"• Trúng TB quá khứ: {vn(lv['back'])} số/kỳ (ngẫu nhiên {vn(36 / N)})",
                f"• Thực tế từ khi chạy: " + (f"{vn(lv['live'])} số/kỳ sau {lv['live_n']} kỳ" if lv["live_n"] else "chưa có kỳ nào"),
                f"• Điểm bằng chứng thực tế: {vn(s['e_value'])} (từ 20 là đáng kể)",
                f"• Jackpot nổ {jt['tất cả']['won']} kỳ, vé bán ra cho phép {vn(jt['tất cả']['expected'], 0)} kỳ"]
    head = ["SIGNAL" if sig else "OK", f"🔬 Vietlott Lab · {now:%d/%m/%Y}"]
    head += ["", "🚨 Dấu hiệu cần xem:"] + [f"• {x}" for x in sig] if sig else ["✅ Chưa có dấu hiệu vượt ngưỡng"]
    tail = ["", f"🧪 Đang theo dõi {len(METHODS) - 1} phương pháp. Dự báo khóa trước giờ quay để chấm công bằng.", "Bộ số là để thử, không phải gợi ý mua."]
    wr("predictions.jsonl", preds)
    json.dump(st, open(f"{DIR}/state.json", "w"), ensure_ascii=False, indent=1)
    print("\n".join(head + out + tail))
if __name__ == "__main__": main()
