"""Evaluate the prospectively registered allocation rules on saved outputs."""
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path
from policies import CONFIGS,SC_COUNTS,BUDGETS,cost,select,calibration_winner
from vendor.minerva_math import is_equiv

ROOT=Path(__file__).resolve().parents[1]
TEXT_MODE='--text-verdict' in sys.argv

def interval(differences):
    rng=random.Random(20261212)
    n=len(differences)
    samples=sorted(sum(differences[rng.randrange(n)] for _ in range(n))/n for _ in range(10000))
    return [samples[249],samples[9749]]

def main():
    destination=ROOT/('results/analysis-text.json' if TEXT_MODE else 'results/analysis.json')
    if destination.exists():raise SystemExit('Analysis already exists; preserve first outcomes.')
    path=ROOT/('sources/prepared-text-records.json' if TEXT_MODE else 'sources/prepared-records.json')
    gate=json.loads((ROOT/('results/structural-text-preflight.json' if TEXT_MODE else 'results/structural-preflight.json')).read_text())
    assert gate['state']=='pass' and gate['correctness_scored'] is False
    assert hashlib.sha256(path.read_bytes()).hexdigest()==gate['prepared_sha256']
    records=json.loads(path.read_text())
    outcomes={};decisions=[];cache={};equivalence_errors=[]
    for record in records:
        ground=record['ground_truth']
        for config in CONFIGS:
            index,tied=select(record,config)
            answer=record['solutions'][index]['answer']
            unparsed=not bool(answer) or record['solutions'][index]['extracted_answer']=='[invalidanswer]'
            key=(record['id'],answer)
            if key not in cache:
                exact=not unparsed and answer==ground
                symbolic=False
                if not unparsed and not exact:
                    try:symbolic=bool(is_equiv(answer,ground))
                    except Exception as error:
                        equivalence_errors.append({'id':record['id'],'answer':answer,'error':type(error).__name__})
                cache[key]=bool(exact or symbolic)
            outcomes[(record['id'],config)]=int(cache[key])
            decisions.append({'id':record['id'],'split':record['split'],'s':config[0],'v':config[1],'selected_index':index,'answer':answer,'ground_truth':ground,'correct':cache[key],'tie':tied,'unparsed':unparsed,'verification_fallback':bool(config[1] and any(score is None for sol in record['solutions'][:config[0]] for score in sol['verification_scores'][:config[1]]))})
        print('Scored problem',record['id'],flush=True)
    calibration=[r['id'] for r in records if r['split']=='calibration']
    heldout=[r['id'] for r in records if r['split']=='heldout']
    assert len(calibration)==len(heldout)==64
    cal={cfg:sum(outcomes[(i,cfg)] for i in calibration)/64 for cfg in CONFIGS}
    test={cfg:sum(outcomes[(i,cfg)] for i in heldout)/64 for cfg in CONFIGS}
    rows=[]
    for weight in (2,1,4):
        for budget in BUDGETS:
            feasible=[cfg for cfg in CONFIGS if cost(cfg,weight)<=budget]
            chosen=calibration_winner(feasible,cal,weight)
            verifier_configs=[cfg for cfg in feasible if cfg[1]>0]
            verifier=calibration_winner(verifier_configs,cal,weight) if verifier_configs else None
            comparator=(max(s for s in SC_COUNTS if s<=budget),0)
            oracle=calibration_winner(feasible,test,weight)
            diff=[outcomes[(i,chosen)]-outcomes[(i,comparator)] for i in heldout]
            rows.append({'lambda':weight,'budget':budget,'selected':chosen,'cost':cost(chosen,weight),'calibration_accuracy':cal[chosen],'heldout_accuracy':test[chosen],'sc_comparator':comparator,'sc_accuracy':test[comparator],'difference':sum(diff)/64,'bootstrap_95':interval(diff),'fixes':diff.count(1),'losses':diff.count(-1),'ties':diff.count(0),'verifier_only_selected':verifier,'verifier_only_accuracy':test[verifier] if verifier is not None else None,'hindsight_oracle':oracle,'hindsight_accuracy':test[oracle]})
    output={'study_mode':gate['score_mode'],'primary_probability_study':'stopped_missing_probabilities','prepared_sha256':gate['prepared_sha256'],'metric':'normalized exact or Minerva symbolic; no Hendrycks fallback','seed':20261212,'bootstrap_draws':10000,'rows':rows,'decisions':decisions,'execution_code_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'parser_coverage':{'retained_solutions':sum(len(r['solutions']) for r in records),'unparsed_solutions':sum(s['extracted_answer']=='[invalidanswer]' or not s['answer'] for r in records for s in r['solutions'])},'unique_correctness_evaluations':len(cache),'equivalence_exceptions':equivalence_errors}
    destination.write_text(json.dumps(output,indent=2)+'\n')
    print('Saved first registered outcome analysis.',flush=True)

if __name__=='__main__':main()
