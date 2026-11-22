# Black Friday Price Truth: protocol v1

Fixed 22 Nov 2026, before the first wave. Changes after a wave has run are listed at the end.

## Question

When US retailers change prices for Black Friday and Cyber Monday, does the price an AI shopping agent reads match the price a shopper sees?

Agents and shopping surfaces mostly read a product's price from schema.org markup (`Offer.price`), not from the page as drawn. If that markup lags a sale, an agent quotes the old price and misses the deal. If it keeps a sale price after the sale ends, the agent quotes a price the shopper will not get at checkout.

Three measures, each a yes or no per product page per wave:

1. **Price parity.** Does the markup price equal the price shown to a shopper in a real browser?
2. **Raw versus rendered.** Does the markup in the HTML the server sends (what fetch-based assistants read) carry the same price as the markup after scripts run (what browser-based agents read)?
3. **Agent treatment.** When the same browser declares itself an AI agent in its user agent, does it get the same page and the same price as when it does not?

No language models are used. Every result is a parse of what the store serves.

## Panel

Product pages are fixed before the first wave so the same products are followed through the sale.

* Source: the 22 Nov 2026 US-network crawl of the return-policy study (`frostyhand/agent-return-policy`), which sampled product pages from each shop's own sitemaps.
* Included: every US-measured product page whose markup carried a price, at most 3 per site.
* Dropped: pages under another country's or language's path (`/ae/shop/...`, `/en-gb/...`, `/ja/...`), since sitemaps list them alongside US pages.
* Sites are deduplicated across the two panels; a site keeps its named-panel label.
* Result: 1,341 pages on 483 sites. Named panel: 33 well-known US retailers. Top sites: 450 shops in the Chrome UX Report US top 10,000 (`country_us.202610`).

### Named-retailer top-up (22 Nov 2026, before W0)

The first panel lost many household names: their sampled pages were other countries' versions, or the return-policy crawl found no product pages. Before any wave ran, candidates were gathered for named retailers missing from the panel:

* other-country pages rewritten to the US path (Apple, Nike, Lenovo, American Eagle, Quince, Mejuri, IKEA, Dell);
* pages from the US crawl that had no markup price (Target, Walmart, Nordstrom and others), kept as sampled;
* US product pages from each retailer's own sitemaps (`study/find_urls.py`) or, failing that, its home page (`study/find_home_links.py`).

Candidates were opened once from a US GitHub runner with the wave code (runs `PROBE` and `PROBE2`). A page was added if, in the ordinary-browser view, it loaded (status below 400, no bot wall), stayed on the retailer's site and looked like a product page (a heading plus Product markup or a shown price). Prices and verdicts played no part (`study/merge_topup.py`).

Result: 10 retailers and 26 pages added (Amazon, American Eagle, Apple, Brooklinen, Dollar General, Express, Lenovo, Mejuri, Nike, Quince), giving 1,367 pages on 493 sites, 43 of them named retailers. Not added: Target (pages load but show no price from the runner), Home Depot and Nordstrom (bot walls), Abercrombie, DSW and others (pages render empty), and the rest for no usable product page. Retailers walled in every view (Walmart, Sam's Club, Kohl's, Staples, Yeti, QVC, Chewy) were not retried.

Unlike the first panel, top-up pages need not carry a markup price, so "no markup price" is a possible result for them. Top-up pages carry the panel label `named_topup`; named-panel results are reported with and without them.

Before W0 the wave code also gained a second read of each page (after a script redirect, or when no price is drawn yet) and wider bot-wall detection (soft walls served with status 200, such as "unusual activity" and "are you human" pages).

## Waves

Every wave starts at 16:00 UTC (11:00 US Eastern) from GitHub-hosted runners, which check their own location and stop if it is not the US.

| Wave | Date | Why |
|---|---|---|
| W0 | Mon 23 Nov 2026 | Baseline; early deals already live |
| W1 | Fri 27 Nov 2026 | Black Friday |
| W2 | Mon 30 Nov 2026 | Cyber Monday |
| W3 | Wed 2 Dec 2026 | After the sale: do sale prices linger in markup? |

An extra wave may be started by hand; it is labelled with its date and reported separately.

## Per page, per wave

1. **Raw fetch** with the honest research user agent (below). Record status, bot wall, and the markup offer prices.
2. **Browser, agent declared**: headless Chrome with the same research user agent. Record status, wall, rendered markup prices, and the shown price.
3. **Browser, no agent declared**: the same headless Chrome with its default user agent (which still says `HeadlessChrome`). Same records.

Arms 2 and 3 run in fresh browser contexts, in random order per site, with 1 second between pages. Robots rules for the `AgenticWebCensus` token are re-read every wave and apply to all three arms.

### Markup price

From JSON-LD, microdata and RDFa: every `Offer` or `AggregateOffer` reached from a `Product` or `ProductGroup` (or standing alone): `price`, `lowPrice`, `highPrice`, `priceSpecification.price` with its `priceType`, `priceCurrency`, `priceValidUntil`. The first offer's price is the headline markup price; all offer prices are kept for variant products.

### Shown price

Read from the rendered page with a fixed script: among visible elements in the top 1,400 pixels whose text is essentially one US dollar amount (optionally with words such as "Sale", "Now", "Price"), drop instalment, savings and threshold texts ("4 payments of", "save", "off", "over", "/mo"), drop struck-through amounts (recorded separately as "was" prices), and take the amount with the largest font size; ties go to the one nearest the top. A sample of verdicts is checked by hand in a normal browser before any retailer is named.

### Verdicts

| Verdict | Meaning |
|---|---|
| `match` | Shown price equals the headline markup price (to the cent) |
| `match_rounded` | Page shows whole dollars and the markup price rounds to it ("$18" for 17.87) |
| `match_variant` | Shown price equals some other offer price on the page (variant products) |
| `markup_higher` | Markup says more than the shopper is shown: an agent would miss the deal |
| `markup_lower` | Markup says less than the shopper is shown: an agent would quote a price the shopper does not get |
| `no_markup_price` | Page has no markup price this wave |
| `no_shown_price` | Shown price could not be read |
| `walled` / `gone` / `error` | Bot wall; page removed or redirected off product; fetch failed |

Amounts that differ only by a missing decimal point (cents drawn as a superscript) count as equal. Non-USD markup is reported as its own class.

Also recorded: whether a "was" price is shown (a visible sale), whether the markup expresses it (`priceSpecification` with `StrikethroughPrice` or `ListPrice`), and whether `priceValidUntil` has passed.

## Headline numbers

* Share of measured pages, per wave, that are `match`, `match_rounded` or `match_variant`, with the split of mismatches into `markup_higher` and `markup_lower`, and the count of mismatches of at least $1 and 1%.
* Among pages that show a sale ("was" price visible), the share whose markup price is the sale price.
* W3 only: pages whose markup still shows a sale price that the page no longer shows.
* Share of pages where raw and rendered markup disagree.
* Share of pages where declaring an agent changes access or the shown price.

Sites, not pages, are the unit for site-level shares; pages are reported alongside. Walled pages are reported as "not measured", not as failures.

## Security note

A price an agent reads but cannot verify is an integrity gap: an agent that pays from markup, or a page that serves agents something different from shoppers, can be exploited as easily as it can be wrong. The report states how often each gap appears and points to the fixes that already exist (a signed offer carried into checkout, and a price confirmation before payment). It names no retailer as insecure.

## Ethics and limits

* Read-only. At most 3 pages per site per wave, three views each, one request at a time per site.
* User agent: `AgenticWebCensus/0.1.0 (+https://github.com/frostyhand/agentic-web-census; research; read-only; price check)`. Sites can opt out with a robots rule for `AgenticWebCensus`.
* GitHub runners use datacenter networks, which some sites wall; real agents mostly run from datacenters too, but the walled share is not a measure of shoppers' experience.
* The shown-price script can misread unusual layouts; the hand-checked sample gives its error rate.
* Retailers are named only after a hand check in a normal browser; nothing is sent to anyone before the report is reviewed.
