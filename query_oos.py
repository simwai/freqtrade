import sqlite3
import json

conn = sqlite3.connect('user_data/analysis/results.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

cursor.execute('SELECT run_id, run_time FROM walkforward ORDER BY run_time DESC LIMIT 1')
wf = cursor.fetchone()
print('Run:', wf['run_id'], wf['run_time'])

cursor.execute('''
    SELECT "index", train_timerange, test_timerange, active_parameters_epoch, out_of_sample
    FROM walkforward WHERE run_id = ? ORDER BY "index"
''', (wf['run_id'],))

for row in cursor.fetchall():
    oos_data = json.loads(row['out_of_sample'] or '{}')
    profit = oos_data.get('profit_pct', 'N/A')
    trades = oos_data.get('trades', 'N/A')
    win = oos_data.get('win_rate', 'N/A')
    idx = row['index']
    train = row['train_timerange']
    test = row['test_timerange']
    ep = row['active_parameters_epoch']
    print(f'  W{idx:2d}: {train} -> {test} | Ep: {ep:3d} | OOS: {profit}% | Tr: {trades} | WR: {win}%')

conn.close()