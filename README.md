# BTC Exhange Flow Tracker

A demo end-to-end project that ingests BTC-USDT trade data from ccxt and aggregate data using Pyspark, and stores the data in Neo4j for graph-based exploration.

1. Pulls recent BTC/USDT trades from binance via CCXT
2. Save raw trades batches in json files
3. Use pyspark to aggregate trades into market features
4. Flag large trades above a configurable threshold
5. Loads large trade event into neo4j
6. A lightweight streamlit dashboard

## Tech Stack
- Python
- CCXT
- Pyspark
- Neo4j
- Streamlit
- Docker Compose
<img width="951" height="622" alt="visualisation" src="https://github.com/user-attachments/assets/74102692-0712-4a69-9dea-436c29c76248" />
