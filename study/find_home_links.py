#!/usr/bin/env python3
"""Product links from a retailer's rendered home page, for named retailers whose sitemaps gave none.

Usage: python study/find_home_links.py amazon.com,ulta.com > found.csv  (run from the repo root, next to ../agent-return-policy)
"""
import asyncio, sys, re, random, hashlib, json
sys.path.insert(0, '../agent-return-policy/study'); sys.path.insert(0, 'study')
import httpx
from crawl import PRODUCT_URL_RE, NOT_PRODUCT_RE, Robots, UA, same_site
from build_panel import foreign_locale
from playwright.async_api import async_playwright
from urllib.parse import urlparse
async def one(browser, client, site, sem):
    async with sem:
        origin = f"https://www.{site}"
        try:
            r = await client.get(origin + "/robots.txt", headers={"user-agent": UA})
            rp = Robots(r.text if r.status_code == 200 else "")
        except Exception:
            rp = Robots("")
        ctx = await browser.new_context(user_agent=UA, locale="en-US")
        page = await ctx.new_page()
        try:
            await page.goto(origin + "/", wait_until="load", timeout=30000)
            await page.wait_for_timeout(3000)
            hrefs = await page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
        except Exception as e:
            hrefs = []; print(f"# {site}: {type(e).__name__}", file=sys.stderr)
        await ctx.close()
        ok = sorted({h.split('#')[0] for h in hrefs if same_site(h, origin) and PRODUCT_URL_RE.search(urlparse(h).path) and not NOT_PRODUCT_RE.search(urlparse(h).path) and rp.allowed(h) and not foreign_locale(h)})
        print(f"# {site}: {len(hrefs)} links, {len(ok)} product-like", file=sys.stderr)
        rng = random.Random(int(hashlib.sha256(site.encode()).hexdigest(), 16))
        return site, rng.sample(ok, min(3, len(ok)))
async def main():
    sites = sys.argv[1].split(",")
    sem = asyncio.Semaphore(4)
    async with async_playwright() as pw, httpx.AsyncClient(follow_redirects=True, timeout=15) as client:
        b = await pw.chromium.launch(channel="chrome", headless=True)
        res = await asyncio.gather(*(one(b, client, s, sem) for s in sites))
        await b.close()
    for s, urls in res:
        for u in urls: print(f"{s},{u}")
asyncio.run(main())
