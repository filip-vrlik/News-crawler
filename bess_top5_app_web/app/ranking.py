
from datetime import datetime, timezone
from dateutil import parser

SOURCE_WEIGHTS = {
    "energy-storage.news": 1.2,
    "rechargenews.com": 1.1,
    "pv-tech.org": 1.05,
    "euractiv.com": 1.0,
    "reuters.com": 1.1,
    "bloomberg.com": 1.1,
    "ft.com": 1.0
}

def parse_dt(dt_str):
    try:
        dt = parser.parse(dt_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return datetime.now(timezone.utc)

EU_COUNTRIES = [c.lower() for c in [
    "Austria","Belgium","Bulgaria","Croatia","Cyprus","Czech Republic","Denmark","Estonia","Finland","France","Germany",
    "Greece","Hungary","Ireland","Italy","Latvia","Lithuania","Luxembourg","Malta","Netherlands","Poland","Portugal",
    "Romania","Slovakia","Slovenia","Spain","Sweden","Norway","Switzerland","United Kingdom","UK","Scotland","Wales",
    "England","Northern Ireland","Iberia","Baltics","Europe","EU"
]]

KEY_TERMS = [kw.lower() for kw in [
    "bess","battery energy storage","utility-scale storage","grid-scale battery","grid scale storage",
    "mwh","gwh","grid connection","ancillary services","frequency response"
]]

def relevance_score(title, summary):
    t = (title or "").lower()
    s = (summary or "").lower()
    base = 0
    for kw in KEY_TERMS:
        if kw in t: base += 1.5
        if kw in s: base += 0.5
    return min(base, 5.0)

def countries_from_text(title, summary):
    t = (title or "").lower() + " " + (summary or "").lower()
    found = []
    for c in EU_COUNTRIES:
        if c.lower() in t:
            found.append(c)
    return list(dict.fromkeys(found))

def recency_boost(published_at_iso):
    now = datetime.now(timezone.utc)
    dt = parse_dt(published_at_iso) if isinstance(published_at_iso, str) else published_at_iso
    hours = max(1.0, (now - dt).total_seconds() / 3600.0)
    # Half-life ~72h
    return 1.0 / (1.0 + (hours / 72.0))

def domain_weight(domain):
    return SOURCE_WEIGHTS.get(domain, 1.0)

def score_article(domain, title, summary, published_at_iso):
    r = relevance_score(title, summary)
    rec = recency_boost(published_at_iso)
    w = domain_weight(domain)
    return r * rec * w
