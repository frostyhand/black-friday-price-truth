#!/usr/bin/env python3
"""Add named retailers to the panel from a US probe run, by access alone.

A candidate page is kept if, in the probe's ordinary-browser view, it loaded (status below 400, no bot
wall, no error), stayed on the retailer's site, and looked like a product page (a heading plus either
Product markup or a shown price). Whether its markup price matched played no part. A retailer is added
if at least one of its pages is kept; only kept pages are added.

Usage: python study/merge_topup.py data/topup-candidates.csv results/PROBE/*.jsonl --panel data/panel.csv
"""
import argparse
import csv
import json
from urllib.parse import urlparse


def reg_domain(host: str) -> str:
    parts = (host or "").lower().split(".")
    return ".".join(parts[-2:])


def kept(rec: dict) -> bool:
    p = rec.get("plain") or {}
    if rec.get("robots_disallow") or p.get("walled") or p.get("error") or (p.get("status") or 999) >= 400:
        return False
    if reg_domain(urlparse(p.get("final") or "").hostname) != rec["site"]:
        return False
    page, mk = p.get("page") or {}, p.get("markup") or {}
    return bool(page.get("h1")) and (mk.get("products", 0) > 0 or bool(page.get("shown")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("candidates")
    ap.add_argument("probe", nargs="+")
    ap.add_argument("--panel", required=True)
    a = ap.parse_args()
    recs = {json.loads(l)["url"]: json.loads(l) for f in a.probe for l in open(f) if l.strip()}
    cands = list(csv.DictReader(open(a.candidates)))
    panel = list(csv.DictReader(open(a.panel)))
    have = {r["site"] for r in panel}
    add, report = [], {}
    for c in cands:
        if c["site"] in have:
            continue
        rec = recs.get(c["url"])
        ok = bool(rec) and kept(rec)
        report.setdefault(c["site"], []).append(ok)
        if ok:
            add.append({**c, "panel": "named_topup"})
    for site, oks in sorted(report.items()):
        print(f"{site}: {sum(oks)}/{len(oks)} pages kept")
    with open(a.panel, "a", newline="") as f:
        csv.DictWriter(f, fieldnames=["site", "panel", "platform", "url"]).writerows(add)
    print(f"added {len({r['site'] for r in add})} retailers, {len(add)} pages -> {a.panel}")


if __name__ == "__main__":
    main()
