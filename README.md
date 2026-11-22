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
