"""Validate the published counts using the stored experiment records."""
from pathlib import Path
import csv, json
root = Path(__file__).resolve().parent
def read(name):
    with (root / 'results' / name).open(newline='') as f:
        return list(csv.DictReader(f))

walking = read('walking.csv')
assert len(walking) == 6
for method, counts in [('independent', [4200,1806,966]), ('H1', [6,6,18])]:
    group = [r for r in walking if r['approach'] == method]
    assert [int(r['attempts']) for r in group] == counts
    print(method, sum(int(r['passes']) > 0 for r in group), 'of 3 runs passed')
rows = read('matched.csv')
assert len(rows) == 48
for row in rows:
    best = min(('earlier','updated'), key=lambda k: float(row[k+' fall forecast']))
    assert row['choice'] == best
totals = [sum(r[(method or r['choice'])+' result']=='Walking' for r in rows)
          for method in ('earlier','updated',None)]
assert totals == [24,32,33]
print('Push tests out of 48:', totals)
for suffix, expected in [('previous',39),('candidate',63)]:
    trials=json.loads((root / ('walk_first_'+suffix+'.json')).read_text())['rows']
    assert len(trials)==100 and all(t['applied'] for t in trials)
    assert sum(t['status']=='Walking' for t in trials)==expected
print('Earlier 100-case comparison verified.')
