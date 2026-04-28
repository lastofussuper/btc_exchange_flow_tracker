from __future__ import annotations

import json
from datetime import datetime, timezone
import ccxt
from pathlib import Path
from time import sleep, time

from src.config import EXCHANGE_IDS, SYMBOL, SINCE_DAYS, RAW_DIR, LOG_FILE, LIMIT
from src.logger import setup_logger

def ensure_directory(path: Path)->None:
    path.mkdir(parents=True, exist_ok =True)


def build_exchange(exchange_id: str):
    exchange_class = getattr(ccxt, exchange_id)
    exchange = exchange_class()

    return exchange

def normalize_trade(trade: dict,exchange_id: str)->dict:
    timestamp =trade.get('timestamp')
    iso_time =None
    if timestamp is not None:
        iso_time =datetime.fromtimestamp(timestamp/1000, tz=timezone.utc).isoformat()
    
    return {
            'trade_id': trade.get('id'),
            'exchange': exchange_id,
            'timestamp': timestamp,
            'iso_time': iso_time,
            'side':trade.get('side'),
            'price': float(trade.get('price')) or 0.0,
            'amount': float(trade.get('amount')) or 0.0,
            }

def main()->None:
    ensure_directory(RAW_DIR)
    logger =setup_logger(LOG_FILE)
    now_time =int(time())*1000
    for exchange_id in EXCHANGE_IDS:
        try:
            exchange =build_exchange(exchange_id)
            trades =[]
            since_param =SINCE_DAYS
            
            while True:
                print(exchange_id, "fetching...", since_param)
                params ={}
                if exchange_id =='coinbase':
                    params['until'] =int(time())*1000
                    
                since_param =since_param/1000 if exchange_id =='aster'  else since_param
                
                
                trade =exchange.fetch_trades(SYMBOL, since = since_param,limit =LIMIT,params =params)
                if not trade:
                    break
                sleep(0.5)
                trades.extend(trade)
                since_param =trade[-1]['timestamp']+1
                
                if now_time<=since_param or len(trade)<LIMIT or len(trades)<1000000:
                    break
                
            normalize_trades =[normalize_trade(trade,exchange_id) for trade in trades]
            output_file =RAW_DIR /f'{exchange_id}_trades.json'
            with open(output_file, 'w') as f:
                json.dump(normalize_trades, f, indent =2)
            logger.info(f'Successfully fetched and saved trades for {exchange_id} to {output_file}')

        except Exception as e:
            logger.error(f'Error fetching trades for {exchange_id}: {str(e)}')

if __name__ == "__main__":
    main()