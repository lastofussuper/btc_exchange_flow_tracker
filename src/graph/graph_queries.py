from __future__ import annotations

from neo4j import GraphDatabase
from pathlib import Path
import pandas as pd

from src.config import LARGE_TRADES_CSV_DIR, NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

CREATE_CONSTRAINT =[
    "CREATE CONSTRAINT exchange_id IF NOT EXISTS FOR (e:Exchange) REQUIRE e.name IS UNIQUE",
    "CREATE CONSTRAINT asset_symbol IF NOT EXISTS FOR (a:Asset) REQUIRE a.symbol IS UNIQUE",
    "CREATE CONSTRAINT trade_event_id IF NOT EXISTS FOR (t:TradeEvent) REQUIRE t.trade_key IS UNIQUE",
    "CREATE CONSTRAINT side_name IF NOT EXISTS FOR (s:Side) REQUIRE s.name IS UNIQUE",
]

def run_query(tx,query:str, params:dict|None=None):
    #tx is an instance of transaction object from Neo4j driver.
    tx.run(query,params or {})

def fetch_csv(csv_path:Path)->Path:
    #update only the latest partition to graphdatabase
    files =[p for p in csv_path.glob('part-*.csv')]
    if not files:
        raise FileNotFoundError(f'no csv file found in {csv_path}')
    return files[0]

def main():
    csv_file =fetch_csv(LARGE_TRADES_CSV_DIR)
    df =pd.read_csv(csv_file)

    if df.empty:
        print('no large trades to load')
        return
    
    driver = GraphDatabase.driver(NEO4J_URI,auth=(NEO4J_USER,NEO4J_PASSWORD))

    with driver.session() as session:
        for stmt in CREATE_CONSTRAINT:
            session.execute_write(run_query, stmt)

        for row in df.to_dict(orient='records'):
            trade_key =f"{row['exchange']}|{row['symbol']}|{row['timestamp_ms']}|{row['price']}|{row['amount']}"

            params = {
            "trade_key": trade_key,
            "trade_id": str(row.get("trade_id", "")),
            "exchange": row["exchange"],
            "symbol": row["symbol"],
            "timestamp": row["timestamp"],
            "timestamp_ms": int(row["timestamp_ms"]),
            "side": row["side"],
            "price": float(row["price"]),
            "amount": float(row["amount"]),
            "cost": float(row["cost"]),
        }
            session.execute_write(
                run_query,
                """
                MERGE (e:Exchange {name: $exchange})
                MERGE (a:Asset {symbol: $symbol})
                MERGE (t:TradeEvent {trade_key: $trade_key})
                MERGE (s:Side {name: $side})

                SET t.trade_id = $trade_id,
                    t.timestamp =$timestamp,
                    t.timestamp_ms =$timestamp_ms,
                    t.price =$price,
                    t.amount =$amount,
                    t.cost =$cost

                MERGE (t)-[:EXECUTED_ON]->(e)
                MERGE (t)-[:ON_ASSET]->(a)
                MERGE (t)-[:HAS_SIDE]->(s)
                
                """,
                params
            )
    driver.close()
    print('deals loaded into neo4j')

if __name__=='__main__':
    main()



