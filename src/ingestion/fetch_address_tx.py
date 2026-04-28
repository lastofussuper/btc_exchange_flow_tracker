from __future__ import annotations

import json
from pathlib import Path
import requests
import pandas as pd

from src.config import ESPLORA_BASE_URL, MAX_TX_PER_ADDRESS, SEED_FILE, TX_JSON_DIR


def ensure_dir(path: Path)->None:
    path.mkdir(parents=True, exist_ok =True)

def fetch_address_txs(address: str)->list[dict]:

    url =f'{ESPLORA_BASE_URL}/address/{address}/txs'

    response =requests.get(url)
    response.raise_for_status()
    txs = response.json()

    return txs[:MAX_TX_PER_ADDRESS]

def main()->None:
    ensure_dir(TX_JSON_DIR)

    seeds =pd.read_csv(SEED_FILE)
    if seeds.empty:
        print(f"No seed addresses found in {SEED_FILE}")
        return
    for row in seeds.to_dict(orient='records'):
        address =row['address']
        label =row.get('label','seed')

        try:
            txs =fetch_address_txs(address)
            output_path = TX_JSON_DIR /f'{address}_{label}.json'
            with open(output_path, 'w') as f:
                json.dump(txs, f, indent =2, ensure_ascii =False) #so that speical characters in label are preserved not converted to ascii
            print(f"Fetched {len(txs)} transactions for address {address} and saved to {output_path}")
        except Exception as e:
            print(f"Error fetching transactions for address {address}: {str(e)}")

if __name__ == "__main__":
    main()