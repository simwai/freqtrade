import sqlite3
import json

conn = sqlite3.connect('user_data/analysis/results.db')
cursor = conn.cursor()
cursor.execute('SELECT windows_json FROM walkforward ORDER BY run_time DESC LIMIT 1')
row = cursor.fetchone()
data = json.loads(row[0] or '[]')

print(f'Total windows: {len(data)}')
print()

for i, w in enumerate(data, 1):
    profit_pct = w.get('oos_profit_total', 0) * 100
    trades = int(w.get('oos_trades', 0))
    win_rate = w.get('oos_winrate', 0) * 100
    pf = w.get('oos_pf', 0)
    sortino = w.get('oos_sortino', 0)
    calmar = w.get('oos_calmar', 0)
    dd = w.get('oos_dd', 0) * 100
    exp = w.get('oos_expectancy', 0)
    train = w.get('train_range', '?')
    test = w.get('test_range', '?')
    print('W{:2d}: {} -> {} | OOS: {:>7.2f}% | Tr: {:3d} | WR: {:5.1f}% | PF: {:.2f} | Sortino: {:>6.1f} | Calmar: {:>6.1f} | DD: {:>5.1f}% | Exp: {:>7.2f}'.format(
        i, train, test, profit_pct, int(w.get('oos_trades', 0)), win_rate, pf, sortino, calmar, dd, exp
    ))

# Summary
profitable = sum(1 for w in data if w.get('oos_profit_total', 0) > 0)
total_profit = sum(w.get('oos_profit_total', 0) for w in data) * 100
total_trades = sum(int(w.get('oos_trades', 0)) for w in data)

print()
print('Summary: {} windows | {} profitable | Total OOS profit: {:.2f}% | Total trades: {}'.format(
    len(data), sum(1 for w in data if w.get('oos_profit_total', 0) > 0), total_profit, total_trades
))