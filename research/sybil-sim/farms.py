# Large fake farms: 50 sybil accounts, densely connected, joined to the honest
# graph by g attack edges (each compromised member vouches for one sybil).
# Reports the breach rate: share of runs where at least K=3 sybils score at or
# above the honest 10th percentile. 200 runs per cell, fixed seeds.
from sr_lib import trial

print("Large farms: 50 sybils, K=3, 200 runs per cell")
print(f"{'graph':<11}{'n':>6}{'attack edges':>14}   breach%   mean AUC")
for shape in ['founder', 'smallworld']:
    for n in [30, 100, 300, 1000]:
        for g in [1, 3, 10]:
            med, breach, auc = trial(n, g, shape, 'founder', ns=50, K=3, T=200)
            print(f"{shape:<11}{n:>6}{g:>14}   {breach*100:>6.0f}   {auc:>8.3f}")
