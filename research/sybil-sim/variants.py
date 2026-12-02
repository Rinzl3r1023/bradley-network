# Variants: attacker makes only as many sybils as it needs (ns = K..5),
# and each compromised/persuaded real member vouches for every sybil.
import random, math, statistics as st
from sr_lib import ws_graph, founder_graph
def run(n,victims_n,ns,shape,rng,offices=0,pct=0.10):
    adj = ws_graph(n,6,0.2,rng) if shape=='smallworld' else founder_graph(n,rng)
    N=n; office_ids=[]
    for o in range(offices):
        oid=N; N+=1; adj[oid]=set(); office_ids.append(oid)
        for v in rng.sample(range(n),3): adj[oid].add(v); adj[v].add(oid)
    syb=list(range(N,N+ns))
    for s in syb: adj[s]=set()
    for s in syb:
        for t in syb:
            if s!=t: adj[s].add(t)
    victims=rng.sample(range(1,n),victims_n)
    for v in victims:
        for s in syb: adj[v].add(s); adj[s].add(v)
    seeds=[0]+office_ids
    trust={v:0.0 for v in adj}
    for s in seeds: trust[s]=1000.0/len(seeds)
    for _ in range(max(1,math.ceil(math.log2(len(adj))))):
        nt={v:0.0 for v in adj}
        for v in adj:
            d=len(adj[v])
            if d:
                sh=trust[v]/d
                for u in adj[v]: nt[u]+=sh
        trust=nt
    score={v:trust[v]/len(adj[v]) for v in adj if adj[v]}
    hs=sorted(score[v] for v in range(n))
    cut=hs[int(pct*len(hs))]; med=hs[len(hs)//2]
    return sum(1 for s in syb if score[s]>=cut), sum(1 for s in syb if score[s]>=med)
if __name__=="__main__":
 print("K=3. Each compromised real member vouches for all sybils. 300 trials.")
 print(f"{'graph':<11}{'n':>5}{'victims':>8}{'sybils':>7}{'offices':>8}   breach%(>=10th pct)  breach%(>=median)")
 for shape in ['founder','smallworld']:
     for n in [30,100,300,1000]:
         for vn in [1,2,3]:
             for off in ([0,5] if n<=300 and vn==1 else [0]):
                 rng=random.Random(99+n+vn*17+off)
                 a=[run(n,vn,3,shape,rng,off) for _ in range(300)]
                 b10=sum(1 for x,_ in a if x>=3)/3; b50=sum(1 for _,y in a if y>=3)/3
                 print(f"{shape:<11}{n:>5}{vn:>8}{3:>7}{off:>8}   {b10:>10.0f}  {b50:>18.0f}")
