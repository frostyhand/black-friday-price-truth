#!/usr/bin/env python3
"""Freeze the product-page panel from the return-policy study's 22 Nov 2026 US crawl.

Keeps every US-measured product page whose markup carried a price, at most 3 per site.
Named-panel sites keep the label 'named'; top-site shops are labelled 'top10k'.

Usage: python study/build_panel.py ../agent-return-policy/results/us-2026-11-22 data/panel.csv
"""
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

PER_SITE = 3

# Sitemaps often list other countries' pages (/ae/shop/..., /en-gb/...). Those are dropped: the study is about US prices.
ISO2 = set("""ad ae af ag ai al ao aq ar at au aw ax az ba bb be by bd bf bg bh bi bj bl bm bn bo bq br bs bt bv bw bz ca cc cd cf cg ch
ci ck cl cm cn cr cu cv cw cx cy cz de dj dk dm dz ec ee eg eh er es et fi fj fk fm fo fr ga gb gd ge gf gh gi gl gm gn gp gq gr
gs gt gu gw gy hk hm hn hr ht hu ie il im iq ir je jm jo jp ke kg kh ki km kn kp kr kw ky kz la lb lc li lk lr ls lt lu lv ly ma
mc md mf mg mh mk ml mm mn mo mp mq mr ms mt mu mv mw mx mz na nc ne nf ng ni nl np nr nu nz om pa pe pf pg ph pk pl pm pn ps pt
pw py qa re ro rs ru rw sa sb sc sd se sg sh si sj sk sl sm sn sr ss st sv sx sy sz tc td tf tg th tj tk tl tm tn tr tt tw tz ua
ug uk um uy uz va vc ve vg vi vn vu wf ws ye yt za zm zw in it is my no ja zh ko da sv fi nb pt ru he ar""".split())  # ISO 3166 alpha-2, plus non-English language codes, minus us, pr and codes that double as path words (id, do, to, tv, me, so, as, am)
LOCALE_RE = re.compile(r"^/(?:([a-z]{2})[-_]([a-z]{2})|([a-z]{2}))(?:/|$)", re.I)


def foreign_locale(url: str) -> bool:
    m = LOCALE_RE.match(urlparse(url).path)
    if not m:
        return False
    if m.group(2):
        return m.group(2).lower() != "us"
    return m.group(3).lower() in ISO2


def reg_domain(host: str) -> str:
    parts = (host or "").lower().split(".")
    if len(parts) >= 3 and parts[-2] in {"co", "com", "org", "net"} and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    sources = [("named", src / "named" / "named.jsonl"), ("top10k", src / "crux-us-top10k-us.jsonl")]
    rows, seen_sites = [], set()
    for panel, path in sources:
        for line in path.read_text().splitlines():
            r = json.loads(line)
            pages = [p for p in r.get("pages", []) if p.get("price") and not foreign_locale(p["url"])]
            if not pages:
                continue
            site = reg_domain(urlparse(r.get("origin_used") or r["origin"]).hostname)
            if site in seen_sites:
                continue
            seen_sites.add(site)
            for p in pages[:PER_SITE]:
                rows.append({"site": site, "panel": panel, "platform": "|".join(r.get("platform") or []), "url": p["url"]})
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["site", "panel", "platform", "url"])
        w.writeheader()
        w.writerows(rows)
    by = {}
    for r in rows:
        by.setdefault(r["panel"], set()).add(r["site"])
    print({k: len(v) for k, v in by.items()}, len(rows), "pages ->", dst)


if __name__ == "__main__":
    main()
