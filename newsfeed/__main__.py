"""Print headlines for one ticker.

    python -m newsfeed BTC
    python -m newsfeed ETH --tag ETF
"""

import argparse
import json

from newsfeed.collect import collect


def main():
    parser = argparse.ArgumentParser(description="Collect crypto headlines for one ticker.")
    parser.add_argument("symbol", help="ticker, for example BTC")
    parser.add_argument("--tag", default="", help="extra word the headline must mention, for example ETF")
    parser.add_argument("--json", action="store_true", help="print the raw list")
    args = parser.parse_args()
    rows = collect(args.symbol, args.tag)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    if not rows:
        print("No headlines.")
        return
    for row in rows:
        mark = "EN" if row.get("lang") == "en" else "RU"
        print(f"[{mark}] {row['source']}: {row['title']}")


if __name__ == "__main__":
    main()
