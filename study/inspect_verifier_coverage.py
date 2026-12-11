"""Source-record coverage only: no solution correctness or policy accuracy."""
import hashlib,json,re,tarfile
from pathlib import Path
import yaml
from vendor.source_verdict import extract_final_verification
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'sources/compressed_MATH128_verifications_GenRM-FT_Llama-3.1-8B-Instruct.tar.gz'
rows=[]
with tarfile.open(path,mode='r|gz') as archive:
 for member in archive:
  if not member.isfile():continue
  hit=re.search(r'problem_(\d+)/solution_(\d+)\.yaml$',member.name)
  if not hit or int(hit[2])>=32:continue
  body=archive.extractfile(member).read();record=yaml.load(body,Loader=yaml.CSafeLoader)
  counts={'probability_available':0,'source_text_available':0,'both_unavailable':0}
  for verification in record['verifications'][:16]:
   valid=lambda v:isinstance(v,(int,float)) and 0<=v<=1
   probability=valid(verification['p(yes)']) or valid(verification['p(no)'])
   verdict=extract_final_verification(verification['verification'])
   counts['probability_available']+=probability
   counts['source_text_available']+=verdict is not None
   counts['both_unavailable']+=not probability and verdict is None
  rows.append({'problem':int(hit[1]),'solution':int(hit[2]),'verifications':len(record['verifications'][:16]),'member_sha256':hashlib.sha256(body).hexdigest(),**counts})
  if len(rows)%256==0:print('Inspected',len(rows),'records',flush=True)
assert len(rows)==4096,len(rows)
summary={key:sum(r[key] for r in rows) for key in ('verifications','probability_available','source_text_available','both_unavailable')}
output={'scope':'All registered first32solutions×first16verifications×128problems; coverage only, no correctness scoring','summary':summary,'rows':rows}
(ROOT/'results/verifier-coverage.json').write_text(json.dumps(output,indent=2)+'\n')
print(json.dumps(summary,indent=2))
