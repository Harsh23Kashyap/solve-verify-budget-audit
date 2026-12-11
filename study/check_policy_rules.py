"""Small authored checks of budget feasibility and deterministic tie rules."""
from policies import CONFIGS,SC_COUNTS,BUDGETS,cost,select,calibration_winner

record={'solutions':[
 {'index':0,'answer':'a','verification_scores':[0.1,0.9]},
 {'index':1,'answer':'b','verification_scores':[0.9,0.1]},
 {'index':2,'answer':'b','verification_scores':[0.3,0.3]},
 {'index':3,'answer':'a','verification_scores':[0.3,0.3]},
]}
assert select(record,(4,0))==(0,True)
assert select(record,(2,1))==(1,False)
assert select(record,(2,2))==(0,True)
for weight in (1,2,4):
 for budget in BUDGETS:
  feasible=[cfg for cfg in CONFIGS if cost(cfg,weight)<=budget]
  winner=calibration_winner(feasible,{cfg:0.5 for cfg in feasible},weight)
  assert winner==(1,0)
  comparator=max(s for s in SC_COUNTS if s<=budget)
  assert comparator==budget
assert [cfg for cfg in CONFIGS if cfg[1] and cost(cfg,4)<=8]==[(1,1)]
assert not [cfg for cfg in CONFIGS if cfg[1] and cost(cfg,4)<=4]
try:select(record,(8,0))
except ValueError:pass
else:raise AssertionError('Incomplete prefix accepted')
print('Authored tie, feasibility, full-budget baseline and missing-prefix checks passed.')
# A missing verdict uses the same-S majority and still consumes its budget.
missing={'solutions':[{'index':0,'answer':'a','verification_scores':[0,None]}, {'index':1,'answer':'b','verification_scores':[1,1]}]}
assert select(missing,(2,1))==(1,False)
assert select(missing,(2,2))==(0,True)
assert cost((2,2))==10
print('Complete-evidence fallback and charged-cost checks passed.')
