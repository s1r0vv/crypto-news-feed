"""Fetch and parse ordinary RSS feeds. No API keys."""

import html
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

UA = "crypto-news-feed/1.0"
CACHE_SECONDS = 300

_cache = {}


def strip_tags(value):
    return html.unescape(re.sub(r"<[^>]+>", " ", value or "")).strip()


def parse_rss(raw, default_source=""):
    """Turn an RSS document into a list of headline dicts."""
    if isinstance(raw, str):
        raw = raw.encode()
    items = []
    for node in ET.fromstring(raw).iter("item"):
        title = (node.findtext("title") or "").strip()
        source = (node.findtext("source") or default_source).strip()
        if source and title.endswith(" - " + source):
            title = title[: -len(source) - 3]
        try:
            published = int(parsedate_to_datetime(node.findtext("pubDate")).timestamp())
        except (TypeError, ValueError, OverflowError):
            published = 0
        items.append({
            "title": html.unescape(title),
            "url": (node.findtext("link") or "").strip(),
            "source": source,
            "published": published,
            "desc": strip_tags(node.findtext("description"))[:400],
        })
    return items


def _source_name(url):
    return urllib.parse.urlparse(url).netloc.replace("www.", "")


def fetch(url, timeout=15):
    """Download one feed. A failure or an empty document is not cached."""
    hit = _cache.get(url)
    if hit and hit[1] and time.time() - hit[0] < CACHE_SECONDS:
        return hit[1]
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "ru,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            raw = response.read()
        items = parse_rss(raw, _source_name(url))
    except (urllib.error.URLError, ET.ParseError, TimeoutError, ValueError):
        return []
    if items:
        _cache[url] = (time.time(), items)
    return items
