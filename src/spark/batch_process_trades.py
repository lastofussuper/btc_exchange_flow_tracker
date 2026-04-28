
from pathlib import Path
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from src.config import (
    RAW_DIR,
    TRADE_EVENTS_CSV_DIR,
    LARGE_TRADES_CSV_DIR,
    LARGE_TRADE_THRESHOLD,
    SYMBOL
)


def ensure_directory(path: Path)->None:
    path.mkdir(parents=True,
               exist_ok=True)

def main()->None:
    spark =(
        SparkSession.builder
        .appName('batch_processing')
        .getOrCreate()
    )

    input_path = RAW_DIR.as_posix()
    df =spark.read.option('multiline','true').json(input_path)
    
    if df.isEmpty():
        raise ValueError('no raw trades found')
    
    typed =(
        df.withColumn('timestamp_ms',F.col('timestamp')).
        withColumn('timestamp',F.to_timestamp(F.col('timestamp')/F.lit(1000)))
        .withColumn('minute_bucket',F.date_trunc('minute',F.col('timestamp')))
        .withColumn(
            'is_large_deal',
            F.when(F.col('amount')>=F.lit(LARGE_TRADE_THRESHOLD),1).otherwise(0))
        .withColumn('symbol',F.lit(SYMBOL))
        .withColumn('cost',F.col('amount')*F.col('price'))
            )            
    

    minutes_typed =(
        typed.groupBy('exchange','symbol','minute_bucket')
        .agg(
            F.count('trade_id').alias('trades_count'),
            F.sum('amount').alias('trades_amount'),
            F.avg('price').alias('avg_price'),
            F.sum('cost').alias('total_cost'),
            F.sum('is_large_deal').alias('large_trades_count')
        )
        .orderBy('minute_bucket')
    )

    large_deals =(
        typed.filter(F.col('is_large_deal')==F.lit(1))
        .select(
            "trade_id",
            "exchange",
            "symbol",
            "timestamp",
            "timestamp_ms",
            "side",
            "price",
            "amount",
            "cost",
        )
        .dropDuplicates(['trade_id','timestamp_ms',
                         'price','amount'])
        .orderBy('timestamp_ms')
    )

    minute_output =str(TRADE_EVENTS_CSV_DIR)
    large_deal_output =str(LARGE_TRADES_CSV_DIR)

    minutes_typed.write.mode('overwrite').option('header',True).csv(minute_output)
    large_deals.write.mode('overwrite').option('header',True).csv(large_deal_output)

    print(f'minute level spark output is saved to {minute_output}')
    print(f'large deals csv output is saved to {large_deal_output}')

    minutes_typed.show(5,truncate =False)
    large_deals.show(5, truncate=False)

    spark.stop()


if __name__=='__main__':
    main()