"""Ticker spellings used to recognise an asset in a headline.

Russian news rarely prints the ticker, so each coin also has an English name
and the spellings that show up in Russian titles.
"""

# symbol -> (English name, Russian spellings)
NAMES = {
    "BTC": ("Bitcoin", ["биткоин", "биткойн", "биткоина", "биткоину"]),
    "ETH": ("Ethereum", ["эфир", "эфириум", "ethereum"]),
    "SOL": ("Solana", ["солана", "solana"]),
    "BNB": ("BNB", ["bnb", "binance coin"]),
    "SUI": ("Sui", ["sui"]),
    "XRP": ("XRP", ["xrp", "ripple"]),
    "DOGE": ("Dogecoin", ["догикоин", "dogecoin", "doge"]),
    "ADA": ("Cardano", ["кардано", "cardano"]),
    "TON": ("Toncoin", ["toncoin", "тон", "ton"]),
    "AVAX": ("Avalanche", ["avalanche", "avax"]),
    "LINK": ("Chainlink", ["chainlink"]),
    "TRX": ("TRON", ["tron", "трон"]),
    "PEPE": ("Pepe", ["pepe"]),
    "LTC": ("Litecoin", ["лайткоин", "litecoin"]),
    "DOT": ("Polkadot", ["polkadot", "полкадот"]),
    "NEAR": ("NEAR Protocol", ["near"]),
    "ZEC": ("Zcash", ["zcash", "зкэш"]),
}
