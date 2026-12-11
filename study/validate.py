"""Reconstruct selections and report arithmetic without importing policy code."""
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TEXT_MODE='--text-verdict' in sys.argv
ANALYSIS=ROOT/('results/analysis-text.json' if TEXT_MODE else 'results/analysis.json')

def main():
    source=ROOT/('sources/prepared-text-records.json' if TEXT_MODE else 'sources/prepared-records.json')
    results=json.loads((ANALYSIS).read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest()==results['prepared_sha256']
    records=json.loads(source.read_text())
    ordered=sorted(records,key=lambda r:hashlib.sha256(('solve-verify-heldout-v1:'+r['id']).encode()).hexdigest())
    assert len(ordered)==128
    by_id={r['id']:r for r in records}
    for i,r in enumerate(ordered):assert r['split']==('calibration' if i<64 else 'heldout')
    decisions={}
    for decision in results['decisions']:
        record=by_id[decision['id']];s,v=decision['s'],decision['v']
        candidates=record['solutions'][:s]
        fallback=bool(v and any(value is None for c in candidates for value in c['verification_scores'][:v]))
        assert decision['verification_fallback']==fallback
        if v and not fallback:
            values=[sum(c['verification_scores'][:v])/v for c in candidates]
            index=values.index(max(values))
            tied=values.count(max(values))>1
        else:
            counts=Counter(c['answer'] for c in candidates)
            largest=max(counts.values())
            index=next(i for i,c in enumerate(candidates) if counts[c['answer']]==largest)
            tied=sum(n==largest for n in counts.values())>1
        assert decision['selected_index']==index
        assert decision['answer']==candidates[index]['answer']
        assert decision['unparsed']==(not bool(candidates[index]['answer']) or candidates[index]['extracted_answer']=='[invalidanswer]')
        if decision['unparsed']:assert not decision['correct']
        assert decision['tie']==tied and decision['split']==record['split']
        key=(s,v);decisions.setdefault(key,{})[record['id']]=int(decision['correct'])
    calibration=[r['id'] for r in ordered[:64]];heldout=[r['id'] for r in ordered[64:]]
    accuracy=lambda cfg,ids:sum(decisions[cfg][i] for i in ids)/len(ids)
    for row in results['rows']:
        weight,budget=row['lambda'],row['budget']
        feasible=[cfg for cfg in decisions if cfg[0]*(1+weight*cfg[1])<=budget]
        rank=lambda cfg:(-accuracy(cfg,calibration),cfg[0]*(1+weight*cfg[1]),cfg[1],cfg[0])
        selected=min(feasible,key=rank)
        comparator=(max(s for s,v in feasible if v==0),0)
        assert list(selected)==row['selected'] and list(comparator)==row['sc_comparator']
        assert accuracy(selected,heldout)==row['heldout_accuracy']
        assert accuracy(comparator,heldout)==row['sc_accuracy']
        assert accuracy(selected,calibration)==row['calibration_accuracy']
        diff=[decisions[selected][i]-decisions[comparator][i] for i in heldout]
        assert diff.count(1)==row['fixes'] and diff.count(-1)==row['losses']
        assert diff.count(0)==row['ties'] and sum(diff)/64==row['difference']
        assert row['cost']==selected[0]*(1+weight*selected[1])<=budget
        rng=random.Random(20261212)
        draws=sorted(sum(rng.choice(diff) for _ in range(64))/64 for _ in range(10000))
        assert row['bootstrap_95']==[draws[249],draws[9749]]
    proof={'analysis_sha256':hashlib.sha256((ANALYSIS).read_bytes()).hexdigest(),'state':'pass','problems':128,'decisions_reconstructed':len(results['decisions']),'allocation_rows_checked':len(results['rows']),'limitations':['Correctness labels use the registered source-derived symbolic metric; this structural check does not independently establish mathematical equivalence.']}
    (ROOT/('results/validation-text.json' if TEXT_MODE else 'results/validation.json')).write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps(proof))

if __name__=='__main__':main()
