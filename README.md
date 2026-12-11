# crypto-news-feed

A small Python collector for crypto headlines. It uses the standard library only: public RSS feeds in, a list of headlines out. No API keys.

This is the feed step of a personal market dashboard. Opening the article and writing a summary are separate and are not part of this repo.

## What it does

For a ticker such as `BTC`:

1. Read a few public RSS feeds and keep items whose title or snippet mentions the coin. Russian headlines usually say «биткоин», not `BTC`, so each ticker has an English name and the Russian spellings that show up in titles.
2. Add a public news-search RSS in Russian, limited to the last 7 days.
3. Sort newest first and drop duplicate titles.
4. If fewer than 8 headlines are left, add English ones. Pass your own `translate` function if you want those titles in Russian. Without it, the English title stays as published.

An empty answer is not cached. A feed that answered is reused for five minutes.

## Run

```bash
python -m newsfeed BTC
python -m newsfeed ETH --tag ETF
python -m newsfeed SOL --json
```

Python 3.11 or newer. No packages to install.

```python
from newsfeed import collect

rows = collect("BTC")
# rows[i] is title, url, source, published, desc, lang
```

To translate the English backfill, pass a function. This repo does not call a translation service for you:

```python
def translate(texts: list[str]) -> list[str]:
    ...

rows = collect("BTC", translate=translate)
```

The default feeds are the public RSS of ForkLog and Bits.media. Replace `DEFAULT_FEEDS` with any other RSS list.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests use a sample feed and do not touch the network.

## License

MIT
