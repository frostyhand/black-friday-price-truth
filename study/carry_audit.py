#!/usr/bin/env python3
"""Carry the W0 hand audit through later waves.

A later-wave mismatch counts as confirmed only when the same page shows exactly the
same markup price and shown price that were judged "real" by hand in W0. Everything
else in later waves is unaudited, so the confirmed counts are a floor.

Usage: python study/carry_audit.py results > results/SERIES.md
"""
import csv
import sys

R = sys.argv[1]
AUDIT = f"{R}/W0/W0-summary/mismatch-audit-2026-11-25.csv"
WAVES = [("W0", "23 Nov"), ("W1", "27 Nov, Black Friday"), ("W2", "30 Nov, Cyber Monday"), ("W3", "2 Dec")]
MEASURED = ("match", "match_rounded", "match_variant", "markup_higher", "markup_lower")


def flagged(r):
    if r["verdict"] not in ("markup_higher", "markup_lower"):
        return False
    return abs(float(r["diff"])) >= 1 and abs(float(r["diff_pct"])) >= 1


def same(a, r):
    return abs(float(a["markup"]) - float(r["markup"])) < 0.005 and abs(float(a["shown"]) - float(r["shown"])) < 0.005


audit = {r["url"]: r for r in csv.DictReader(open(AUDIT))}
real = {u: a for u, a in audit.items() if a["audit"] == "real"}

print("# Black Friday Price Truth: series W0 to W3\n")
print("Only W0 was audited by hand (`results/W0/W0-summary/mismatch-audit-2026-11-25.csv`). In later waves a mismatch is")
print("\"confirmed\" only if the page shows the same two prices that were judged real in W0, so those counts are a floor.\n")
print("| Wave | Pages measured | Flagged by the check | W0-confirmed mismatches still identical | Stores | W0-real pages now matching | Sale pages | Sale pages whose markup does not mark the old price |")
print("|---|---:|---:|---:|---:|---:|---:|---:|")
for w, label in WAVES:
    rows = list(csv.DictReader(open(f"{R}/{w}/{w}-summary/pages.csv")))
    measured = [r for r in rows if r["verdict"] in MEASURED]
    flags = [r for r in rows if flagged(r)]
    conf = [r for r in flags if r["url"] in real and same(real[r["url"]], r)]
    fixed = [r for r in measured if r["url"] in real and r["verdict"].startswith("match")]
    sale = [r for r in measured if r["sale_shown"] == "True"]
    unmarked = [r for r in sale if r.get("sale_in_markup") != "True"]
    print(f"| {w} ({label}) | {len(measured)} | {len(flags)} | {len(conf)} | {len({r['site'] for r in conf})} | {len(fixed)} | {len(sale)} | {len(unmarked)} |")
