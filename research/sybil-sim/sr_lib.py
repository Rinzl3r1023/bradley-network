# SybilRank-style poisoning simulation (first pass). Analysis only; synthetic graphs.
import random, math, statistics as st
def ws_graph(n,k,p,rng):
    # Watts-Strogatz small-world honest graph
    adj={i:set() for i in range(n)}
    for i in range(n):
        for j in range(1,k//2+1):
            a,b=i,(i+j)%n
            if rng.random()<p:
                b=rng.randrange(n)
                while b==a or b in adj[a]: b=rng.randrange(n)
            adj[a].add(b); adj[b].add(a)
    return adj
def founder_graph(n,rng):
    # launch reality: one founder (node 0) vouches for most people; few other ties
    adj={i:set() for i in range(n)}
    for i in range(1,n):
        adj[0].add(i); adj[i].add(0)
        if rng.random()<0.5:
            j=rng.randrange(1,n)
            if j!=i: adj[i].add(j); adj[j].add(i)
    return adj
def run(n,g,ns,shape,seeds_kind,K,rng,offices=0,target='random'):
    adj = ws_graph(n,6,0.2,rng) if shape=='smallworld' else founder_graph(n,rng)
    N=n
    # offices: extra trusted seed orgs, each vouching for `m` honest members (or none)
    office_ids=[]
    for o in range(offices):
        oid=N; N+=1; adj[oid]=set(); office_ids.append(oid)
        for v in rng.sample(range(n), 3):   # an office knows 3 members of the graph
            adj[oid].add(v); adj[v].add(oid)
    honest=list(range(N))
    # sybil region: dense among themselves
    syb=list(range(N,N+ns))
    for s in syb: adj[s]=set()
    for s in syb:
        for t in rng.sample(syb, min(8,ns-1)):
            if t!=s: adj[s].add(t); adj[t].add(s)
    # attack edges: g compromised/persuaded honest members each vouch for one sybil
    if target=='random': victims=rng.sample(range(1,n), min(g,n-1))
    else: victims=sorted(range(1,n), key=lambda v:-len(adj[v]))[:g]  # well-connected members
    for i,v in enumerate(victims):
        s=syb[i%ns]; adj[v].add(s); adj[s].add(v)
    seeds=[0]+office_ids if seeds_kind!='multi' else [0]+rng.sample(range(1,n),min(4,n-1))+office_ids
    total=1000.0
    trust={v:0.0 for v in adj}
    for s in seeds: trust[s]=total/len(seeds)
    iters=max(1,math.ceil(math.log2(len(adj))))   # O(log n) early-terminated power iteration
    for _ in range(iters):
        nt={v:0.0 for v in adj}
        for v in adj:
            d=len(adj[v])
            if d==0: continue
            share=trust[v]/d
            for u in adj[v]: nt[u]+=share
        trust=nt
    score={v:(trust[v]/len(adj[v]) if adj[v] else 0.0) for v in adj}
    hs=sorted(score[v] for v in range(n))
    cut=hs[int(0.10*len(hs))]     # weight-bearing = scores at least the honest 10th percentile
    accepted=sum(1 for s in syb if score[s]>=cut and score[s]>0)
    # AUC
    ss=[score[s] for s in syb]; wins=0; tot=0
    for h in rng.sample(range(n),min(n,60)):
        for x in ss:
            tot+=1; wins+= 1 if score[h]>x else (0.5 if score[h]==x else 0)
    return accepted, wins/tot
def trial(n,g,shape,seeds_kind,offices=0,target='random',ns=50,K=3,T=200):
    rng=random.Random(1234+n*7+g*13+offices)
    acc=[];auc=[]
    for _ in range(T):
        a,u=run(n,g,ns,shape,seeds_kind,K,rng,offices,target); acc.append(a); auc.append(u)
    breach=sum(1 for a in acc if a>=K)/T
    return st.median(acc), breach, st.mean(auc)
