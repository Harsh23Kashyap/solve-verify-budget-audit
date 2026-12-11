"""Fixed source-prefix policies and budget selection; no model calls."""
from collections import Counter

SC_COUNTS=(1,2,4,8,16,32,64,128,256,512)
VERIFY_COUNTS=(1,2,4,8,16)
BUDGETS=(8,16,32,64,128,256,512)
CONFIGS=tuple((s,0) for s in SC_COUNTS)+tuple((s,v) for s in SC_COUNTS[:6] for v in VERIFY_COUNTS)

def cost(config,weight=2):
    s,v=config
    return s*(1+weight*v)

def select(record,config):
    s,v=config
    choices=record['solutions'][:s]
    if len(choices)!=s:raise ValueError('Incomplete solution prefix')
    if v==0 or any(score is None for item in choices for score in item['verification_scores'][:v]):
        votes=Counter(item['answer'] for item in choices)
        best=max(votes.values())
        winners=[item for item in choices if votes[item['answer']]==best]
        selected=winners[0]
        tied=len({item['answer'] for item in winners})>1
    else:
        if any(len(item['verification_scores'])<v for item in choices):raise ValueError('Incomplete verification prefix')
        scores=[sum(item['verification_scores'][:v])/v for item in choices]
        best=max(scores)
        indices=[i for i,value in enumerate(scores) if value==best]
        selected=choices[indices[0]]
        tied=len(indices)>1
    return selected['index'],tied

def calibration_winner(configs,accuracy,weight=2):
    return min(configs,key=lambda cfg:(-accuracy[cfg],cost(cfg,weight),cfg[1],cfg[0]))
