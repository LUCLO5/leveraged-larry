"""Financial news screener: scans public RSS feeds for headlines that make good explainer episodes
(bankruptcies, frauds, squeezes, crashes, rate moves...) and adds them to the backlog as ideas.

  python3 tools/news_screener.py            # scan, print hits, add new ones to data/backlog.json
  python3 tools/news_screener.py --dry      # scan and print only

Standard library only, so it runs anywhere (including the GitHub Action in .github/workflows).
Each hit becomes a CONCEPT episode inspired by the headline (e.g. 'what is a short squeeze'), with the
article linked as the source. Re-check facts before an episode ships; never put words in real people's mouths.
"""
import argparse, re, urllib.request, xml.etree.ElementTree as ET, datetime
from backlog import add_items, slug

FEEDS = {
    "SEC press releases": "https://www.sec.gov/news/pressreleases.rss",
    "Federal Reserve": "https://www.federalreserve.gov/feeds/press_all.xml",
    "MarketWatch top stories": "https://feeds.content.dowjones.io/public/rss/mw_topstories",
}

# keyword pattern -> (concept episode it suggests, base score)
TOPICS = [
    (r"\bbankrupt|chapter 11\b", "How bankruptcy works", 80),
    (r"\bfraud|ponzi|charged|misappropriat|restat", "Accounting fraud red flags", 82),
    (r"short squeeze|short seller|heavily shorted", "Short squeezes", 85),
    (r"\bmargin call|liquidat", "Margin calls and liquidation", 84),
    (r"rate cut|rate hike|federal funds|fomc", "How interest rates move markets", 78),
    (r"\binflation|cpi\b|consumer price", "Inflation and real returns", 75),
    (r"\bipo\b|goes public|initial public offering", "What an IPO is", 70),
    (r"stock split", "Stock splits", 68),
    (r"buyback|repurchase", "Stock buybacks", 66),
    (r"\bbubble|mania|euphoria", "Bubbles", 80),
    (r"crash|plunge|sell-off|selloff|worst day", "Why markets crash", 76),
    (r"\bbank run|deposit outflow|bank fail", "Bank runs", 83),
    (r"stablecoin|depeg", "What a stablecoin really is", 72),
    (r"leverage|leveraged", "Leverage", 74),
    (r"earnings beat|earnings miss|(raises|cuts|lowers) guidance", "Why stocks drop on 'good' earnings", 70),
    (r"recession|yield curve", "Recessions and the yield curve", 74),
]

def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "leveraged-larry-screener/1.0 (educational project)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def items(xml_bytes):
    root = ET.fromstring(xml_bytes)
    for it in root.iter():
        if it.tag.split("}")[-1] not in ("item", "entry"): continue
        get = lambda n: next((c for c in it if c.tag.split("}")[-1] == n), None)
        t = get("title"); l = get("link")
        link = (l.text or l.get("href")) if l is not None else ""
        if t is not None and t.text: yield t.text.strip(), (link or "").strip()

def scan():
    hits = []
    for name, url in FEEDS.items():
        try: data = fetch(url)
        except Exception as e:
            print(f"skip {name}: {e}"); continue
        for title, link in items(data):
            low = title.lower()
            for pat, concept, score in TOPICS:
                if re.search(pat, low):
                    hits.append({"id": "news-" + slug(concept) + "-" + datetime.date.today().strftime("%Y%m"),
                                 "title": concept, "kind": "news", "score": score,
                                 "hook": f"In the news: {title}", "source": link, "source_title": title, "feed": name})
                    break
    # one idea per concept per month; keep the first headline as the example
    uniq = {}
    for h in hits: uniq.setdefault(h["id"], h)
    return list(uniq.values())

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    found = scan()
    for h in found: print(f"[{h['score']}] {h['title']}  <-  {h['source_title']}")
    if not a.dry:
        for x in add_items(found): print("added:", x["title"])
