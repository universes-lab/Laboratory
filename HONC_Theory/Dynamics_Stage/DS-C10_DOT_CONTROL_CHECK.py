# DS-C10: independent endpoint arithmetic, no Claude code imported.
# q phases, integer M; two complete latchers represented only by their centre coordinates.
# This does NOT check geometry between snapshots or prescribe physical update.
from itertools import product

def run(qs, M=12, n=24, anchor=True, threshold=None):
    p=[-1,1]; qs=list(qs); moves=[]
    for k in range(n+1):
        counts=[qs.count(0),qs.count(M//2)]
        # P-ya in the model: all N states at a cusp. For N=2, equivalent to local multiplicity 2.
        targets=[i for i,c in enumerate(counts) if c and c==(len(qs) if threshold is None else threshold)]
        if anchor and len(targets)==1:
            i=targets[0]; p[1-i]=2*p[i]-p[1-i]; moves.append((k,i,tuple(p)))
        qs=[(q+1)%M for q in qs]
    return p,moves

M=12
# Initial frame after seeded event k=3; 24 updates at period endpoints.
for q in [(3,3),(9,9),(3,9)]:
    p,m=run(q,M,23)
    print(q, 'anchor:',p,'centre',sum(p)/2,'pivots',[i for _,i,_ in m])
for q in [(3,3),(9,9),(3,9),(3,4)]:
    p,m=run(q,M,23,anchor=False)
    print(q,'clock:',p,'centre',sum(p)/2)
for M in [4,8,12,16,24]:
    cases=0; mobile=0
    for a,b in product(range(M),repeat=2):
        p,m=run((a,b),M,2*M-1)
        cases+=1; mobile+=bool(m)
        assert bool(m)==(a==b)
        assert all(m[i][1]!=m[i-1][1] for i in range(1,len(m)))
        assert abs(sum(p)/2)==(8 if a==b else 0)
    print('M',M,'cases',cases,'mobile',mobile)
# Perturb one of synchronized phases by one grid increment after an arbitrary complete cycle.
for q in [(3,3),(3,4),(3,2)]:
    p,m=run(q,12,23)
    print('phase perturbation',q,'moves',len(m),'sweep centre',sum(p)/2)
# Local indistinguishability: same local multiplicity 1 for single state vs split pair at the same cusp.
for q in [(0,), (0,6), (0,0), (0,0,6)]:
    print('q=',q,'local count at Z1',q.count(0),'global all rule',q.count(0)==len(q),'local count2 rule',q.count(0)==2)
