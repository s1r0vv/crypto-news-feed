"""Optional headline search over a public news-search RSS.

This is a normal RSS search, cached like any other feed. If the search
refuses the request, the collector keeps whatever the publisher feeds returned.
"""

import urllib.parse

from newsfeed.rss import fetch

SEARCH_URL = "https://news.google.com/rss/search"


def search(query, lang="ru"):
    region = {"ru": ("ru", "RU", "RU:ru"), "en": ("en-US", "US", "US:en")}[lang]
    url = SEARCH_URL + "?" + urllib.parse.urlencode({
        "q": query + " when:7d",
        "hl": region[0],
        "gl": region[1],
        "ceid": region[2],
    })
    return fetch(url)
