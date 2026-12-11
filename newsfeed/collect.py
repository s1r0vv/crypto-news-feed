"""Build a headline list for one coin.

Order:

1. Public RSS feeds, kept only when the title or snippet mentions the coin.
2. A news-search RSS in Russian, limited to the last 7 days.
3. Newest first, duplicate titles dropped.
4. If fewer than 8 Russian headlines remain, add English ones.
   Titles are translated only when the caller passes a translate function.
"""

import re
from concurrent.futures import ThreadPoolExecutor

from newsfeed.names import NAMES
from newsfeed.rss import fetch
from newsfeed.search import search

# Public crypto RSS feeds. Replace this list with any feeds you want.
DEFAULT_FEEDS = [
    "https://forklog.com/feed",
    "https://bits.media/rss2/",
]


def mentions(item, words):
    """True when any word starts in the title or the short RSS snippet.

    Only the left edge is checked, so a Russian stem still matches its case
    endings: биткоин matches биткоина.
    """
    text = (item["title"] + " " + item.get("desc", "")).lower()
    return any(re.search(r"(?<![\wа-яё])" + re.escape(word.lower()), text) for word in words if word)


def _unique(items):
    seen, out = set(), []
    for item in sorted(items, key=lambda row: -row["published"]):
        key = item["title"].lower()[:60]
        if key in seen or not key.strip():
            continue
        seen.add(key)
        out.append(item)
    return out


def collect(symbol, tag="", feeds=None, translate=None, load=None, find=None, limit=40):
    """Return up to `limit` headlines for `symbol`.

    translate: optional callable, list[str] -> list[str], used for the English
    backfill and for a tag written in another language. Omit it to keep the
    original English titles.
    load / find: optional replacements for the RSS fetch and the search fetch,
    used by tests.
    """
    symbol = symbol.upper().strip()
    tag = tag.lstrip("#").strip()
    english, russian = NAMES.get(symbol, (symbol, []))
    words = [symbol, english, *russian]
    feeds = DEFAULT_FEEDS if feeds is None else list(feeds)
    load = load or fetch
    find = find if find is not None else search

    with ThreadPoolExecutor(max_workers=4) as pool:
        pulled = [item for batch in pool.map(load, feeds) for item in batch]

    if tag:
        tag_words = [tag]
        if translate:
            translated_tag = translate([tag])
            if translated_tag:
                tag_words.append(translated_tag[0])
        picked = [item for item in pulled if mentions(item, words) and mentions(item, tag_words)]
        native = russian[0] if russian else english
        picked += find(f"{tag} {native}", "ru")
        picked += find(f'{tag} "{english}"', "ru")
    else:
        picked = [item for item in pulled if mentions(item, words)]
        query = " OR ".join(dict.fromkeys([f'"{english}"', *russian[:2]]))
        picked += find(query + " криптовалюта", "ru")

    out = [{**item, "lang": "ru"} for item in _unique(picked)]

    if len(out) < 8:
        english_rows = find(f'"{english}" {tag or "crypto"}', "en")[: max(0, 25 - len(out))]
        titles = [row["title"] for row in english_rows]
        translated = translate(titles) if translate else titles
        if not translated or len(translated) != len(english_rows):
            translated = titles
        for row, title in zip(english_rows, translated):
            extra = {**row, "lang": "en"}
            if title != row["title"]:
                extra["title"] = title
                extra["original"] = row["title"]
            out.append(extra)
        out = _unique(out)

    return out[:limit]
