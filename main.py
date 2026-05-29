import requests
import json
import time
import sys
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

INPUT_FILE = "wallets.txt"
OUTPUT_FILE = "results.json"
DELAY = 0.3
MORALIS_KEY = os.getenv("MORALIS_API_KEY")

CHAINS = ["eth", "bsc", "polygon", "arbitrum", "optimism", "base", "avalanche"]

HEADERS = {
    "accept": "application/json",
    "X-API-Key": MORALIS_KEY,
}

def get_balance(address):
    total = 0.0
    for chain in CHAINS:
        url = f"https://deep-index.moralis.io/api/v2.2/wallets/{address}/tokens?chain={chain}&exclude_spam=true&exclude_unverified_contracts=true"
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code == 200:
                for token in r.json().get("result", []):
                    total += token.get("usd_value") or 0
            elif r.status_code == 401:
                print("bad api key")
                sys.exit(1)
            elif r.status_code == 429:
                time.sleep(3)
        except:
            pass
        time.sleep(DELAY)
    return round(total, 4)

def main():
    p = Path(INPUT_FILE)
    if not p.exists():
        print("wallets.txt не найден")
        sys.exit(1)

    wallets = [l.strip().lower() for l in p.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]

    results = []
    for i, wallet in enumerate(wallets, 1):
        print(f"[{i}/{len(wallets)}] {wallet} ...", end=" ", flush=True)
        balance = get_balance(wallet)
        print(f"${balance}")

        if balance > 0:
            results.append({"wallet": wallet, "balance_usd": balance})

    results.sort(key=lambda x: x["balance_usd"], reverse=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    txt_path = OUTPUT_FILE.replace(".json", ".txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        for item in results:
            f.write(f"{item['wallet']}  |  ${item['balance_usd']}\n")

    print(f"\nГотово! Проверено {len(results)} кошельков")
    print(f"json -> {OUTPUT_FILE}")
    print(f"txt  -> {txt_path}")

if __name__ == "__main__":
    main()