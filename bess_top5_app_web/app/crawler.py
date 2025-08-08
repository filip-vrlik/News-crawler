
import feedparser, json, httpx, re, urllib.parse
from datetime import datetime, timezone
from bs4 import BeautifulSoup
from .db import upsert_article
from .ranking import score_article, countries_from_text

USER_AGENT = "BESS-NewsBot/0.1 (+https://example.org)"
HEADERS = {"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"}

def load_sources(path="scripts/sources.json"):
    with open(path, "r") as f:
        return json.load(f)

def extract_text_from_html(html):
    soup = BeautifulSoup(html, "html.parser")
    # Drop scripts and styles
    for tag in soup(["script","style","noscript"]):
        tag.decompose()
    # Meta description fallback
    desc = ""
    md = soup.find("meta", attrs={"name":"description"}) or soup.find("meta", attrs={"property":"og:description"})
    if md and md.get("content"):
        desc = md["content"]
    # First paragraphs as summary
    p_texts = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
    text = " ".join(p_texts[:5]).strip()
    return (text or desc or "")[:1200]

def canonicalize(link):
    try:
        # Some feeds wrap links via Google redirect
        if "news.google.com" in link and "url=" in link:
            q = urllib.parse.urlparse(link).query
            params = urllib.parse.parse_qs(q)
            if "url" in params:
                return params["url"][0]
        return link
    except Exception:
        return link

def domain_from_url(url):
    try:
        return urllib.parse.urlparse(url).netloc.replace("www.","")
    except Exception:
        return ""

async def fetch_url_text(client, url):
    try:
        r = await client.get(url, headers=HEADERS, timeout=15)
        if r.status_code == 200 and "text/html" in r.headers.get("content-type",""):
            return extract_text_from_html(r.text)
    except Exception:
        return ""
    return ""

async def collect_once(sources_path="scripts/sources.json"):
    cfg = load_sources(sources_path)
    items = []
    for feed in cfg.get("feeds", []):
        try:
            f = feedparser.parse(feed)
            for e in f.entries:
                url = canonicalize(e.link)
                title = getattr(e, "title", "")
                summary = getattr(e, "summary", "")
                published = getattr(e, "published", "") or getattr(e, "updated", "") or ""
                items.append({"url": url, "title": title, "summary": summary, "published": published})
        except Exception:
            continue

    async with httpx.AsyncClient(follow_redirects=True) as client:
        for it in items:
            url = it["url"]
            dom = domain_from_url(url)
            # Skip non-allowed domains if allowlist is provided
            allowed = cfg.get("allow_domains")
            if allowed and allowed != []:
                # Allow Google News redirected URLs, they get canonicalized above
                if "news.google.com" in dom:
                    pass
                else:
                    # If domain not in allowlist, still allow but with lower weight; we won't block
                    pass

            # Enrich summary by fetching the page text
            page_text = await fetch_url_text(client, url)
            merged_summary = page_text if page_text else it.get("summary","")

            countries = countries_from_text(it.get("title",""), merged_summary)
            score = score_article(dom, it.get("title",""), merged_summary, it.get("published","") or datetime.now(timezone.utc).isoformat())

            upsert_article(
                url=url,
                title=it.get("title","").strip(),
                source=dom,
                published_at=it.get("published","") or datetime.now(timezone.utc).isoformat(),
                summary=merged_summary.strip()[:1200],
                score=score,
                countries=countries
            )

    return True
