#!/usr/bin/env python3
"""Find US product-page URLs for named retailers through their own robots.txt sitemaps.

Reuses the return-policy study's sitemap discovery. Drops other countries' paths, keeps robots-allowed
URLs, samples up to 3 per site (seeded by site name). Output: site,url lines.

Usage: python study/find_urls.py ../agent-return-policy/study site1.com,site2.com > data/topup-found.csv
"""
import asyncio
import hashlib
import random
import sys
from pathlib import Path
from urllib.parse import urljoin

sys.path.insert(0, sys.argv[1])
import httpx  # noqa: E402
from crawl import Robots, Site, discover, text_of, walled  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from build_panel import foreign_locale  # noqa: E402


async def one(client, site_name, sem):
    async with sem:
        for origin in (f"https://www.{site_name}", f"https://{site_name}"):
            s = Site(client, origin)
            r = await s.get(origin + "/robots.txt", cap=512 * 1024)
            if r.get("status") == 200 and "html" not in r.get("type", "") and not walled(r):
                break
        else:
            return site_name, [], f"robots {r.get('status')}{' walled' if walled(r) else ''}"
        body = text_of(r)
        rp = Robots(body)
        sms = [l.split(":", 1)[1].strip() for l in body.splitlines() if l.strip().lower().startswith("sitemap:")]
        try:
            cands, how = await asyncio.wait_for(discover(s, sms, None, rp), timeout=150)
        except Exception as e:
            return site_name, [], f"discover {type(e).__name__}"
        ok = [u for u in cands if rp.allowed(u) and not foreign_locale(u)]
        rng = random.Random(int(hashlib.sha256(site_name.encode()).hexdigest(), 16))
        return site_name, rng.sample(ok, min(3, len(ok))), f"{how} {len(cands)} cands, {len(ok)} usable"


async def main():
    sites = sys.argv[2].split(",")
    sem = asyncio.Semaphore(12)
    async with httpx.AsyncClient(follow_redirects=True, timeout=15) as client:
        res = await asyncio.gather(*(one(client, s, sem) for s in sites))
    for site, urls, note in res:
        print(f"# {site}: {note}", file=sys.stderr)
        for u in urls:
            print(f"{site},{u}")


if __name__ == "__main__":
    asyncio.run(main())
