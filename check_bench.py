import sqlite3
conn = sqlite3.connect('user_data/analysis/results.db')
cur = conn.cursor()
cur.execute('SELECT COUNT(*) FROM benchmarks WHERE timerange="20230101-20240101" AND timeframe="5m"')
print(f'Benchmarks for 20230101-20240101/5m: {cur.fetchone()[0]}')
conn.close()