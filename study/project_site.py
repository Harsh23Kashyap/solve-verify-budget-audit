"""Publish checked compact evidence, leaving downloaded archives private."""
import hashlib
import json
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TEXT_MODE='--text-verdict' in sys.argv

def main():
    analysis_path=ROOT/('results/analysis-text.json' if TEXT_MODE else 'results/analysis.json')
    validation_path=ROOT/('results/validation-text.json' if TEXT_MODE else 'results/validation.json')
    analysis=json.loads(analysis_path.read_text())
    validation=json.loads(validation_path.read_text())
    assert validation['state']=='pass'
    assert validation['analysis_sha256']==hashlib.sha256(analysis_path.read_bytes()).hexdigest()
    # Each displayed example is a deterministic held-out problem, never a
    # hand-picked success. Keep all policy decisions so budget controls agree.
    records=json.loads((ROOT/('sources/prepared-text-records.json' if TEXT_MODE else 'sources/prepared-records.json')).read_text())
    heldout=[r for r in records if r['split']=='heldout']
    examples=[]
    for record in heldout:
        decisions=[d for d in analysis['decisions'] if d['id']==record['id']]
        selected_indices=sorted({d['selected_index'] for d in decisions})
        examples.append({'id':record['id'],'question':record['question'],'ground_truth':record['ground_truth'],'decisions':decisions,'selected_answers':[{'index':i,'answer':record['solutions'][i]['answer']} for i in selected_indices]})
    for row in analysis['rows']:
        selected=row['selected']
        row['heldout_fallbacks']=sum(d['verification_fallback'] for d in analysis['decisions'] if d['split']=='heldout' and [d['s'],d['v']]==selected)
    output={'title':'When verification earns its budget','study_mode':analysis['study_mode'],'primary_probability_study':analysis['primary_probability_study'],'scope':'A separately registered complete-evidence text-verdict source-prefix replay of released MATH128 answers, not new model inference.','verifier_coverage':json.loads((ROOT/'results/verifier-coverage.json').read_text())['summary'],'rows':analysis['rows'],'examples':examples,'metric':analysis['metric'],'analysis_sha256':hashlib.sha256(analysis_path.read_bytes()).hexdigest(),'validation_sha256':hashlib.sha256(validation_path.read_bytes()).hexdigest(),'bootstrap_draws':analysis['bootstrap_draws'],'seed':analysis['seed'],'limitations':['64 held-out problems; source-order prefixes, not repeated random subsets.','The verifier candidate pool is capped at 32; self-consistency can use up to 512 answers.','The cost proxy is not measured latency, energy or FLOPs.','The source-derived answer metric omits the additional Hendrycks fallback.','Calibration and held-out problems come from one released benchmark; this is not evidence of cross-domain deployment performance.']}
    site=ROOT/'website';site.mkdir(exist_ok=True)
    (site/'data.json').write_text(json.dumps(output,ensure_ascii=False,separators=(',',':'))+'\n')
    print('Projected all held-out problems and registered budget rows from validated outputs.')

if __name__=='__main__':main()
