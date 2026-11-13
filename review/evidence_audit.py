"""Reproducible integrity and coverage check, not a correctness judge."""
import csv,hashlib,json
from pathlib import Path
BASE=Path(__file__).resolve().parent/'evidence'

def inspect():
    manifest=json.loads((BASE/'manifest.json').read_text())
    results=json.loads((BASE/'results.json').read_text())
    rubric=json.loads((BASE/'rubric.json').read_text())
    with (BASE/'criterion_review.csv').open(newline='') as f: reviews=list(csv.DictReader(f))
    digest=hashlib.sha256((BASE/'skill_snapshot.md').read_bytes()).hexdigest()
    counts={}; errors=[]; keys=set()
    for r in results:
        k=(r['case_id'],r['condition'])
        counts[str(k)]=counts.get(str(k),0)+1
        unique=(*k,r['repetition'])
        if unique in keys: errors.append('Duplicate: '+str(unique))
        keys.add(unique)
        if r['status']!='ok' or not r.get('response','').strip():errors.append('Empty/error: '+str(unique))
    expected=len(rubric)*2*manifest['repetitions']
    if len(results)!=expected:errors.append(f'Expected {expected} rows but found {len(results)}')
    if digest!=manifest['skill_sha256']:errors.append('Skill source SHA256 does not match manifest')
    # Reviews are human-generated; coverage here verifies only row count and alignment, not correctness.
    # Reviewer added a third negative-control row, marked NOT_EVALUABLE, beyond the original rubric.
    # Validate review coverage by each unique criterion instead of assuming the rubric row count.
    review_groups={}
    for row in reviews:
        k=(row['case_id'],row['condition'],row['criterion'])
        review_groups.setdefault(k,[]).append(row)
    expected_decisions=len(review_groups)*manifest['repetitions']
    for k,rs in review_groups.items():
        if len(rs)!=manifest['repetitions']: errors.append('Incomplete review group: '+str(k))
        if k[0]=='N1_reattach' and 'skill non-activation' in k[2] and any(r['judgment']!='NOT_EVALUABLE' for r in rs): errors.append('Skill selection improperly scored')
    if len(reviews)!=expected_decisions:errors.append(f'Review row count: {len(reviews)} vs expected {expected_decisions}')
    return {'checks_passed':not errors,'errors':errors,'requests':len(results),'expected_requests':expected,'review_rows':len(reviews),'expected_review_rows':expected_decisions,'skill_hash_match':digest==manifest['skill_sha256'],'model_requested':manifest.get('model_requested'),'coverage':counts,'claims_not_tested':manifest.get('not_tested',[])}

if __name__=='__main__': print(json.dumps(inspect(),indent=2))
