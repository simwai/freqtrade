#!/usr/bin/env python3
"""Debug data loading issue with timerange"""
import sys
sys.path.insert(0, 'M:\\Documents\\Programming\\Python\\freqtrade')

from freqtrade.data.history import load_pair_history
from freqtrade.configuration import Configuration
from freqtrade.enums import RunMode
from freqtrade.configuration.timerange import TimeRange
from pathlib import Path

# Load config using Configuration class
args = {"config": ["user_data/config_benchmark_spot.json"]}
config_obj = Configuration(args, RunMode.BACKTEST)
config = config_obj.get_config()

datadir = Path(config['datadir'])
data_format = config['dataformat_ohlcv']

print(f"Data dir: {datadir}")
print(f"Data format: {data_format}")

# Test with timerange
timerange = TimeRange.parse_timerange("20230101-20240101")

for pair in ['XRP/USDC', 'DOT/USDC', 'DOGE/USDC']:
    try:
        data = load_pair_history(
            pair=pair,
            timeframe='5m',
            datadir=datadir,
            timerange=timerange,
            fill_up_missing=False,
            data_format=data_format,
        )
        print(f"\n{pair}: {len(data)} candles")
        if len(data) > 0:
            print(f"  First date: {data.iloc[0]['date']}")
            print(f"  Last date: {data.iloc[-1]['date']}")
    except Exception as e:
        print(f"\n{pair}: ERROR - {e}")
        import traceback
        traceback.print_exc()