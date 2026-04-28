from pathlib import Path
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'data'
RAW_DIR = DATA_DIR / 'raw_trades'
PROCESS_DIR = DATA_DIR / 'processed'



TRADE_EVENTS_CSV_DIR = PROCESS_DIR /'trade_events_csv'
LARGE_TRADES_CSV_DIR = PROCESS_DIR / 'large_trade_events_csv'
LOG_FILE = BASE_DIR / 'logs.log'

EXCHANGE_IDS = [exchange_id.strip() for exchange_id in os.getenv('EXCHANGE_IDS').split(',')]
SYMBOL = str(os.getenv('SYMBOL'))
SINCE_DAYS = int(datetime.now().timestamp()-int(os.getenv('LAST_N_DAYS'))*24*3600)*1000 #ms timestamp of N days ago
LIMIT =int(os.getenv('LIMIT'))
LARGE_TRADE_THRESHOLD = float(os.getenv('LARGE_TRADE_THRESHOLD'))

NEO4J_URI = str(os.getenv('NEO4J_URI'))
NEO4J_USER = str(os.getenv('NEO4J_USER'))
NEO4J_PASSWORD = str(os.getenv('NEO4J_PASSWORD'))
