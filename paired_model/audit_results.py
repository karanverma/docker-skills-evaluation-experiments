"""Summarize paired model results without treating heuristics as correctness.
Usage: python audit_results.py results.json [optional_manual_scores.json]
"""
import sys,json,csv,collections,pathlib
rows=json.loads(pathlib.Path(sys.argv[1]).read_text())
assert isinstance(rows,list)
by=collections.defaultdict(dict)
for r in rows:
    assert r['condition'] in ('with_skill','without_skill')
    by[(r['case_id'],r['repetition'])][r['condition']]=r
pairs=[(k,v) for k,v in by.items() if len(v)==2 and all(x['status']=='ok' for x in v.values())]
print('Requests:',len(rows),'successes:',sum(x['status']=='ok' for x in rows),'complete pairs:',len(pairs),'of',len(by))
for (name,rep),group in sorted(by.items()):
    states=', '.join(f'{cond}: {r["status"]}' for cond,r in sorted(group.items()))
    print(name,'#'+str(rep),states)
if len(sys.argv)>2:
    scores=json.loads(pathlib.Path(sys.argv[2]).read_text())
    print('\nManual checklist (reviewer assessment, not measured ground truth):')
    for s in scores:
        print(s['case_id'],s['condition'],f'{sum(v=="met" for v in s["criteria"].values())}/{len(s["criteria"])} marked met', 'caveat:',s.get('caveat',''))
