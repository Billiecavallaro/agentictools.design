"""Tell Bing (and other IndexNow engines) which pages changed, so they
crawl them right away. Bing's index feeds ChatGPT search and Copilot.

Usage: python3 scripts/indexnow.py          # pages whose sitemap lastmod is today
       python3 scripts/indexnow.py --all    # every page in the sitemap
"""
import datetime
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOST = "agentictools.design"


def main():
    keys = [p for p in ROOT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}\.txt", p.name)]
    if not keys:
        print("No IndexNow key file; skipping.")
        return
    key = keys[0].stem
    sitemap = (ROOT / "sitemap.xml").read_text()
    entries = re.findall(r"<loc>([^<]+)</loc>\s*(?:<lastmod>([^<]+)</lastmod>)?", sitemap)
    today = datetime.date.today().isoformat()
    if "--all" in sys.argv:
        urls = [u for u, _ in entries]
    else:
        urls = [u for u, d in entries if d.startswith(today)]
        home = f"https://{HOST}/"
        if urls and home not in urls:
            urls.append(home)
    urls = [u for u in urls if u.startswith(f"https://{HOST}/")]
    if not urls:
        print("Nothing changed today; nothing to submit.")
        return
    body = json.dumps({
        "host": HOST,
        "key": key,
        "keyLocation": f"https://{HOST}/{key}.txt",
        "urlList": urls[:10000],
    }).encode()
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow", data=body,
        headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow: submitted {len(urls)} URLs, status {r.status}")
    except Exception as e:  # never fail the build over this
        print(f"IndexNow submission failed: {e}")


if __name__ == "__main__":
    main()
