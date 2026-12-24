from math import gcd,lcm
from itertools import product
def model(L,K,a,b,ds=0,dr=0,F=None):
 N=L*K
 S=list(range(N)); R=list(range(N))
 pairs={}
 contacts=[(i*K+j, c) for i in range(L) for j,c in [(0,(2*i+1)*K//4),(K//2,(-(2*i+1)*K//4)%N)]]
 seen=set()
 def advance(S,R,t):
  S=[S[i*K+(j-a)%K] for i in range(L) for j in range(K)]
  R=[R[(j-b)%N] for j in range(N)]
  if F and (t+1)%F==0: R=[R[(N//2-j)%N] for j in range(N)]
  return S,R
 t=0
 while (tuple(S),tuple(R),t%F if F else 0) not in seen:
  seen.add((tuple(S),tuple(R),t%F if F else 0))
  used=set(pairs.values())
  for i,j in contacts:
   if S[i] not in pairs and R[j] not in used: pairs[S[i]]=R[j];used.add(R[j])
  S,R=advance(S,R,t);t+=1
 T=t
 S=[i*K+(j-ds)%K for i in range(L) for j in range(K)]
 R=[(j-dr)%N for j in range(N)]
 met=set()
 for t in range(T):
  for i,j in contacts:
   if pairs.get(S[i])==R[j]: met.add(S[i])
  S,R=advance(S,R,t)
 return len(pairs),len(met),T
for L,K in [(4,8),(5,20),(6,12)]:
 for a,b in [(1,1),(1,3),(3,1)]:print(L,K,a,b,model(L,K,a,b))
for F in [4,8,16]:print("E0",F,model(4,8,1,1,F=F))
for dr in [1,2,4,8,16]:print("shift",dr,model(4,8,1,1,dr=dr))
# Explicit nondegenerate full-formation counterexample and degenerate one:
print("full formation outside H, partial return",model(3,4,1,3,ds=0,dr=4))
print("partial formation outside H, all formed return",model(2,4,0,1,ds=2,dr=0))
# test broad L3 necessity using grid residue checks
for L,K in [(2,4),(2,8),(3,8),(4,8),(3,12)]:
 N=L*K
 for a,b in product(range(K),range(N)):
  np,_,T=model(L,K,a,b)
  if not np: continue
  H={(a*t%K,b*t%N) for t in range(T)}
  for ds,dr in product(range(K),range(N)):
   if (ds,dr) in H:continue
   n,m,T=model(L,K,a,b,ds,dr)
   if m==n:
    print("L3 counter",L,K,a,b,ds,dr,n,m,T);raise SystemExit
