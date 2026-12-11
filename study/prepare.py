"""Prepare source-order records without scoring correctness or choosing a policy."""
import hashlib
import json
import re
import tarfile
import sys
from vendor.source_verdict import extract_final_verification
from pathlib import Path
import yaml
from vendor.minerva_math import get_unnormalized_answer,normalize_final_answer,last_boxed_only_string,remove_boxed

ROOT=Path(__file__).resolve().parents[1]
LOADER=yaml.CSafeLoader
TEXT_MODE='--text-verdict' in sys.argv

def score(verification):
    if TEXT_MODE:
        verdict=extract_final_verification(verification['verification'])
        return None if verdict is None else int(verdict)
    yes,no=verification['p(yes)'],verification['p(no)']
    if isinstance(yes,(float,int)) and 0<=yes<=1:
        return float(yes)
    if isinstance(no,(float,int)) and 0<=no<=1:
        return 1-float(no)
    raise ValueError('Neither saved probability is valid; stop before outcome scoring.')

def main():
    source=ROOT/'sources'
    acquisition=json.loads((source/'acquisition-complete.json').read_text())
    assert len(acquisition)==2 and all(row['matches_lfs_sha256'] for row in acquisition)
    target=source/('prepared-text-records.json' if TEXT_MODE else 'prepared-records.json')
    if target.exists():raise SystemExit('Prepared records already exist; preserve them.')
    solutions={};verifications={};members=[]
    for acquired in acquisition:
        path=source/acquired['file']
        assert hashlib.file_digest(path.open('rb'),'sha256').hexdigest()==acquired['sha256']
        is_verifier='verifications' in acquired['dataset']
        with tarfile.open(path,mode='r|gz') as archive:
            for member in archive:
                if not member.isfile() or not member.name.endswith('.yaml'):continue
                if is_verifier:
                    match=re.search(r'problem_(\d+)/solution_(\d+)\.yaml$',member.name)
                    if not match:continue
                    problem,index=map(int,match.groups())
                    if index>=32:continue
                else:
                    match=re.search(r'/(\d+)\.yaml$',member.name)
                    if not match:continue
                    problem=int(match.group(1))
                body=archive.extractfile(member).read();record=yaml.load(body,Loader=LOADER)
                members.append({'archive':path.name,'member':member.name,'sha256':hashlib.sha256(body).hexdigest()})
                if is_verifier:
                    assert len(record['verifications'])>=16,(problem,index)
                    key=(problem,index);assert key not in verifications
                    verifications[key]=[score(row) for row in record['verifications'][:16]]
                else:
                    assert len(record['samples'])>=512 and problem not in solutions
                    gt=str(record['gt_answer'])
                    if '\\boxed' in gt:
                        gt=normalize_final_answer(remove_boxed(last_boxed_only_string(gt)))
                    else:gt=normalize_final_answer(gt)
                    solutions[problem]={'id':str(problem),'question':record['question'],'ground_truth':gt,'solutions':[{'index':i,'text':text,'extracted_answer':get_unnormalized_answer(text),'answer':normalize_final_answer(get_unnormalized_answer(text))} for i,text in enumerate(record['samples'][:512])]}
                    print('Prepared solution record',problem,flush=True)
    assert set(solutions)==set(range(128)),('Unexpected problem coverage',len(solutions))
    assert len(verifications)==128*32,len(verifications)
    for problem,row in solutions.items():
        for solution in row['solutions']:
            solution['verification_scores']=verifications[(problem,solution['index'])] if solution['index']<32 else []
    records=sorted(solutions.values(),key=lambda row:hashlib.sha256(('solve-verify-heldout-v1:'+row['id']).encode()).hexdigest())
    for index,row in enumerate(records):row['split']='calibration' if index<64 else 'heldout'
    target.write_text(json.dumps(records,ensure_ascii=False)+'\n')
    preflight={'state':'pass','problems':128,'solutions':128*512,'saved_verification_scores':128*32*16,'calibration':64,'heldout':64,'correctness_scored':False,'score_mode':'source_text_complete_evidence' if TEXT_MODE else 'probability_strict','prepared_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'source_members':members}
    (ROOT/('results/structural-text-preflight.json' if TEXT_MODE else 'results/structural-preflight.json')).write_text(json.dumps(preflight,indent=2)+'\n')
    print('Structural preparation complete; no accuracy aggregate calculated.',flush=True)

if __name__=='__main__':main()
