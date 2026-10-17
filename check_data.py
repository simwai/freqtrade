import pandas as pd

for pair in ['XRP_USDC', 'DOT_USDC', 'DOGE_USDC', 'ALGO_USDC', 'ATOM_USDC', 'LTC_USDC', 'LINK_USDC', 'BCH_USDC', 'NEO_USDC', 'XTZ_USDC', 'ONT_USDC', 'SAND_USDC', 'CRV_USDC', 'APE_USDC']:
    try:
        df = pd.read_feather(f'user_data/data/binance/{pair}-5m.feather')
        print(f'{pair}: {len(df)} rows, {df.iloc[0]["date"]} to {df.iloc[-1]["date"]}')
    except Exception as e:
        print(f'{pair}: ERROR - {e}')