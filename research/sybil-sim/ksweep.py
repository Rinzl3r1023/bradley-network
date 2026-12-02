import random
from variants import run
print("smallworld n=100; sybils = K; breach% at >=10th percentile; 300 trials")
print("K  victims=1  victims=2  victims=3")
for K in [3,5,8,12]:
    row=[]
    for vn in [1,2,3]:
        rng=random.Random(7+K*31+vn)
        a=[run(100,vn,K,'smallworld',rng) for _ in range(300)]
        row.append(sum(1 for x,_ in a if x>=K)/3)
    print(K, *[f"{r:9.0f}" for r in row])
