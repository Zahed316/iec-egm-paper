"""Recompute both selections only after exclusions and deduplication."""
import csv
import json
from pathlib import Path
import runpy
root=Path(__file__).resolve().parents[1]
data=root/'data'
select=runpy.run_path(str(root/'scripts/15_diagnostic_summary.py'))['select']
rows=json.loads((data/'front_checks.json').read_text())
with (data/'fresh_front.csv').open() as f:
    source=list(csv.DictReader(f))
unique={}
for i,(r,s) in enumerate(zip(rows,source,strict=True),1):
    assert abs(r['eps_change'])<1e-10 and abs(r['N_s']-float(s['N_s']))<1e-12
    if not r['failures']:
        unique.setdefault(tuple(r['x']),dict(s,id=i,**{'UCC':r['UCC']}))
good=list(unique.values())
summary=select(good,'N_s')
summary['cost_range']=[min(r['UCC'] for r in good),max(r['UCC'] for r in good)]
summary['excluded']=[i for i,r in enumerate(rows,1) if r['failures']]
(data/'front_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
