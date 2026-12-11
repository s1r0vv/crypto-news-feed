import unittest

from newsfeed.collect import collect
from newsfeed.rss import parse_rss

SAMPLE = """<?xml version="1.0"?>
<rss><channel>
  <item>
    <title>Биткоин обновил минимум - ForkLog</title>
    <link>https://example.test/btc</link>
    <source>ForkLog</source>
    <pubDate>Fri, 11 Dec 2026 12:00:00 GMT</pubDate>
    <description>Цена &lt;b&gt;биткоина&lt;/b&gt; снизилась.</description>
  </item>
  <item>
    <title>Solana launches a new client</title>
    <link>https://example.test/sol</link>
    <pubDate>Fri, 11 Dec 2026 11:00:00 GMT</pubDate>
    <description>A network upgrade, nothing else.</description>
  </item>
  <item>
    <title>Биткоин обновил минимум - ForkLog</title>
    <link>https://example.test/btc-copy</link>
    <source>ForkLog</source>
    <pubDate>Fri, 11 Dec 2026 09:00:00 GMT</pubDate>
    <description>The same headline, older.</description>
  </item>
</channel></rss>
"""


class ParseTests(unittest.TestCase):
    def test_strips_html_and_repeated_source(self):
        item = parse_rss(SAMPLE, "example.test")[0]
        self.assertEqual(item["title"], "Биткоин обновил минимум")
        self.assertEqual(item["source"], "ForkLog")
        self.assertNotIn("<", item["desc"])
        self.assertIn("биткоина", item["desc"])


class CollectTests(unittest.TestCase):
    def test_keeps_the_coin_and_drops_a_duplicate_title(self):
        rows = parse_rss(SAMPLE, "example.test")

        def load(_url):
            return rows

        def find(query, lang):
            return []

        got = collect("BTC", feeds=["https://example.test/rss"], load=load, find=find)
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["title"], "Биткоин обновил минимум")
        self.assertEqual(got[0]["lang"], "ru")

    def test_tag_drops_headlines_that_miss_the_word(self):
        rows = parse_rss(SAMPLE, "example.test")
        got = collect("BTC", tag="ETF", feeds=["https://example.test/rss"], load=lambda _url: rows, find=lambda *_: [])
        self.assertEqual(got, [])

    def test_english_backfill_uses_the_translator_when_russian_is_short(self):
        english = [{
            "title": "Bitcoin ETF sees outflows",
            "url": "https://example.test/en",
            "source": "Example",
            "published": 10,
            "desc": "",
        }]

        def find(_query, lang):
            return english if lang == "en" else []

        got = collect(
            "BTC",
            feeds=[],
            load=lambda _url: [],
            find=find,
            translate=lambda texts: ["Оттоки из биткоин-ETF" if text.startswith("Bitcoin") else text for text in texts],
        )
        self.assertEqual(got[0]["lang"], "en")
        self.assertEqual(got[0]["title"], "Оттоки из биткоин-ETF")
        self.assertEqual(got[0]["original"], "Bitcoin ETF sees outflows")


if __name__ == "__main__":
    unittest.main()
