#!/usr/bin/env python3
"""Vietlott Lab: collect every Mega 6/45 and Power 6/55 draw, with winner counts per tier, from minhngoc.net.
One page lists ~10 draws ending at the requested date. Runs incrementally: stops at the first page with nothing new."""
import datetime as dt, html, json, os, re, sys, time, urllib.request
DIR = os.environ.get("LAB_DIR") or os.path.dirname(os.path.abspath(__file__))
GAMES = {"mega": ("mega-6x45", "2016-07-20", 6), "power": ("power-6x55", "2017-08-01", 7)}
URL = "https://www.minhngoc.net/ket-qua-xo-so/dien-toan-vietlott/{}/{}.html"
TIERS = {"Jackpot": "j1", "Jackpot 1": "j1", "Jackpot 2": "j2", "Giải nhất": "t5", "Giải nhì": "t4", "Giải ba": "t3"}

def get(url):
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=40).read().decode("utf8", "ignore")
        except Exception as e:
            err = e; time.sleep(10 * (i + 1))
    raise SystemExit(f"collect: {url}: {err}")

def parse(page, balls):
    out = []
    page = re.sub(r"<!--.*?-->", "", page, flags=re.S)
    for box in page.split('class="box-result-detail"')[1:]:
        t = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", box)))
        m = re.search(r"#\s*(\d+)\s*\|\s*Ngày quay thưởng (\d\d)/(\d\d)/(\d{4})", t)
        nums = [int(x) for x in re.findall(r'class="finnish\d+ bool">\s*(\d+)', box)]
        if not m or len(nums) != balls: continue
        r = {"id": int(m[1]), "date": f"{m[4]}-{m[3]}-{m[2]}", "nums": sorted(nums[:6])}
        if balls == 7: r["bonus"] = nums[6]
        for name, cnt, val in re.findall(r"(Jackpot(?: [12])?|Giải nhất|Giải nhì|Giải ba)\s+([\d,.]+)\s+([\d,.]+)\s*đ", t):
            k = TIERS[name]; r.setdefault("n_" + k, int(re.sub(r"\D", "", cnt))); r.setdefault("v_" + k, int(re.sub(r"\D", "", val)))
        out.append(r)
    return out

def load(game):
    p = f"{DIR}/{game}.jsonl"
    return {r["id"]: r for r in map(json.loads, open(p))} if os.path.exists(p) else {}

def main():
    for game, (slug, first, balls) in GAMES.items():
        db = load(game); start = len(db)
        full = not db or 1 not in db
        day = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date(); stuck = 0
        if full and db: day = dt.date.fromisoformat(min(r["date"] for r in db.values()))
        while day >= dt.date.fromisoformat(first):
            rows = parse(get(URL.format(slug, day.strftime("%d-%m-%Y"))), balls)
            new = [r for r in rows if r["id"] not in db]
            db.update({r["id"]: r for r in new})
            if rows and not new and not full: break
            oldest = min((dt.date.fromisoformat(r["date"]) for r in rows), default=day)
            stuck = stuck + 1 if oldest >= day else 0
            if stuck > 12: break
            day = min(oldest, day) - dt.timedelta(days=1)
            time.sleep(1.5)
        with open(f"{DIR}/{game}.jsonl", "w") as f:
            for i in sorted(db): f.write(json.dumps(db[i]) + "\n")
        ids = sorted(db); miss = [i for i in range(1, ids[-1] + 1) if i not in db] if ids else []
        print(f"{game}: +{len(db) - start}, total {len(db)}, last #{ids[-1] if ids else 0}, missing {len(miss)} {miss[:10]}")
if __name__ == "__main__": main()
