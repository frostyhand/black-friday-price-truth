# Black Friday Price Truth

When US retailers change prices for Black Friday and Cyber Monday, does the price an AI shopping agent reads (schema.org markup) match the price a shopper sees? And does a browser that declares itself an AI agent get the same page and price?

No language models are used; every result is a parse of what the store serves.

* Protocol: [PROTOCOL.md](PROTOCOL.md)
* Panel: [data/panel.csv](data/panel.csv), 1,367 product pages on 493 US shops (43 named retailers), frozen 22 Nov 2026

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python study/wave.py --panel data/panel.csv --wave W0 --out results/W0/all.jsonl
.venv/bin/python study/summarise.py results/W0/all.jsonl --csv results/W0/pages.csv > results/W0/summary.md
```

Waves run on GitHub's US runners through `.github/workflows/waves.yml` (scheduled for the protocol dates, or `gh workflow run waves.yml`). Each job checks its own location and stops outside the US.

The panel was built from the US crawl of [agent-return-policy](https://github.com/frostyhand/agent-return-policy) with `study/build_panel.py`.

Code: MIT. Results: CC BY 4.0.

## Results

Four waves ran from US runners: W0 23 Nov, W1 27 Nov (Black Friday), W2 30 Nov (Cyber Monday), W3 2 Dec.

* Series and the carried-forward audit: [results/SERIES.md](results/SERIES.md) (`python study/carry_audit.py results`)
* Per wave: `results/W*/W*-summary/summary.md` and `pages.csv`
* Hand audit of every W0 mismatch: [results/W0/W0-summary/mismatch-audit-2026-11-25.csv](results/W0/W0-summary/mismatch-audit-2026-11-25.csv) (57 real on 31 stores, 41 parsing artifacts, 10 ambiguous)

Only W0 was audited by hand. Later waves count a mismatch as confirmed only when the page still shows the exact pair of prices judged real in W0, so those numbers are a floor.

## Correction, 30 December 2026

The per-wave summaries used to give one number for "agent-only blocks": pages that opened in a plain browser but not in the one that said it was an AI agent. That number mixed refusals with pages that were rate limited or simply never loaded. They are now counted separately:

| Wave | Old number | Refused | Rate limited | Failed to load |
|---|---:|---:|---:|---:|
| W0 | 52 | 8 | 7 | 37 |
| W1 | 42 | 7 | 6 | 29 |
| W2 | 37 | 6 | 8 | 23 |
| W3 | 17 | 5 | 5 | 7 |

The refusals come from two to four shops in each wave. No price result changes.
