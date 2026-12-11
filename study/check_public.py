"""Check saved public arithmetic and projection without private source archives."""
import hashlib,json,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'results/analysis-text.json';analysis=json.loads(p.read_text())
validation=json.loads((ROOT/'results/validation-text.json').read_text())
assert validation['state']=='pass' and validation['analysis_sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
assert analysis['study_mode']=='source_text_complete_evidence'
assert analysis['primary_probability_study']=='stopped_missing_probabilities'
decisions=analysis['decisions'];assert len(decisions)==5120
ids=sorted({d['id'] for d in decisions},key=lambda i:hashlib.sha256(('solve-verify-heldout-v1:'+i).encode()).hexdigest())
assert set(ids)=={str(i) for i in range(128)}
cal=set(ids[:64]);test=ids[64:];outcomes={}
for d in decisions:
 assert d['split']==('calibration' if d['id'] in cal else 'heldout')
 key=(d['s'],d['v']);by_id=outcomes.setdefault(key,{})
 assert d['id'] not in by_id;by_id[d['id']]=int(d['correct'])
 if d['unparsed']:assert not d['correct']
assert len(outcomes)==40 and all(len(v)==128 for v in outcomes.values())
accuracy=lambda cfg,items:sum(outcomes[cfg][i] for i in items)/len(items)
for row in analysis['rows']:
 weight,budget=row['lambda'],row['budget']
 feasible=[cfg for cfg in outcomes if cfg[0]*(1+weight*cfg[1])<=budget]
 selected=min(feasible,key=lambda c:(-accuracy(c,cal),c[0]*(1+weight*c[1]),c[1],c[0]))
 comparator=(max(s for s,v in feasible if v==0),0)
 assert row['selected']==list(selected) and row['sc_comparator']==list(comparator)
 assert row['heldout_accuracy']==accuracy(selected,test) and row['sc_accuracy']==accuracy(comparator,test)
 diff=[outcomes[selected][i]-outcomes[comparator][i] for i in test]
 assert row['fixes']==diff.count(1) and row['losses']==diff.count(-1) and row['ties']==diff.count(0)
 assert row['difference']==sum(diff)/64
 rng=random.Random(20261212);draws=sorted(sum(rng.choice(diff) for _ in test)/64 for _ in range(10000))
 assert row['bootstrap_95']==[draws[249],draws[9749]]
projection=json.loads((ROOT/'website/data.json').read_text())
assert projection['analysis_sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
assert len(projection['rows'])==21 and len(projection['examples'])==64
for row,public in zip(analysis['rows'],projection['rows']):
 assert all(public[k]==v for k,v in row.items())
 assert public['heldout_fallbacks']==sum(d['verification_fallback'] for d in decisions if d['split']=='heldout' and [d['s'],d['v']]==row['selected'])
for example in projection['examples']:
 assert example['id'] in test
 assert example['decisions']==[d for d in decisions if d['id']==example['id']]
print('Public arithmetic, bootstrap and all 64 projected problem-decision sets pass. Full source-selection reconstruction remains a separate local check.')
