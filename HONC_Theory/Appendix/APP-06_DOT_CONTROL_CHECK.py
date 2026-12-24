from math import gcd,lcm
from itertools import product
# Direct address formula (no material particles); use affine index map for ring.
def calculate(L,K,a,b,ds=0,dr=0,F=0,n2=None,n1=None,d2=0,d1=0,global0=False):
 N=L*K;n2=N if n2 is None else n2;n1=N if n1 is None else n1
 if not F: T=lcm(K//gcd(K,a),N//gcd(N,b)); ring=[(1,b*t%N) for t in range(T)]
 else:
  ring=[]; t=0; sign,off=1,0
  while True:
   ring.append((sign,off));t+=1;off=(off+b)%N
   if t%F==0:sign=-sign;off=(N//2-off)%N
   if (sign,off,t%F,a*t%K)==(1,0,0,0):break
  T=t
 contacts=[(i,j,c%N) for i in range(L) for j,c in [(0,(2*i+1)*K//4),(K//2,-(2*i+1)*K//4)]]
 def at(t,ds=0,dr=0):
  sign,off=ring[t%T]
  for i,j,c in contacts:
   yield (i,(j-a*t-ds)%K), (sign*(c-off)-dr)%N
 pair={}; sb={};rb={}
 for t in range(T):
  for s,r in at(t):
   if s not in sb and r not in rb:pair[s]=r;sb[s]=rb[r]=t
 Tf=max(sb.values())+1
 if global0: sb={s:0 for s in sb};rb={r:0 for r in rb}
 true=false=coh=0;met=set();recognized=set();true_contacts=all_contacts=0;first={}
 for t in range(lcm(T,n2,n1,F or 1)):
  for s,r in at(t,ds,dr):
   if s not in sb or r not in rb:continue
   all_contacts+=1;right=pair[s]==r
   if right:met.add(s);true_contacts+=1
   if (t-sb[s]-d2)%n2==0 and (t-rb[r]-d1)%n1==0:
    if right:true+=1;recognized.add(s);dt=(t-sb[s])%lcm(T,n2,n1,F or 1) or lcm(T,n2,n1,F or 1);first[s]=min(first.get(s,dt),dt)
    else:false+=1;coh+=sb[s]==rb[r]
 return len(pair),T,Tf,len(met),true,false,coh,len(recognized),sorted(set(first.values())),true_contacts,all_contacts
if __name__=="__main__":
 for c in [(4,8,1,1),(6,12,1,3),(6,12,3,1),(3,4,1,3),(5,20,1,3),(2,12,3,8),(6,12,5,7)]:print(c,calculate(*c))
 for c,k in [((4,8,1,1),dict(n2=4,n1=4)),((2,12,3,8),dict(n2=4,n1=3)),((3,4,1,3),dict(dr=4)),((2,4,0,1),dict(ds=2)),((4,8,1,1),dict(ds=4)),((6,12,1,3),dict(dr=6)),((5,20,1,3),dict(ds=10)),((4,8,1,1),dict(ds=1,dr=1)),((4,8,1,1),dict(ds=4,dr=28)),((6,12,1,3),dict(F=8))]:print(c,k,calculate(*c,**k))
 for L,K in [(2,4),(3,4),(2,8),(3,8),(4,8),(2,12),(3,12),(5,4),(4,12)]:
  for a,b in product(range(K),range(L*K)):
   p,T,Tf,m,t,f,coh,rec,first,*_=calculate(L,K,a,b)
   assert f==0 and rec==p and first==[L*K], (L,K,a,b)
 print('2032 base cases pass')
 # test general relative shift claim and L8 generalization under conditions
 for L,K,a,b in [(4,8,1,1),(6,12,1,3),(3,4,1,3),(2,12,3,8),(5,20,1,3)]:
  for k in range(1,L*K):
   r=calculate(L,K,a,b,d1=k)
   if r[5] or r[4]:print("shift of own changes only",L,K,a,b,k,r);break
 for L,K,a,b in [(4,8,1,1),(6,12,1,3),(3,4,1,3),(2,12,3,8),(5,20,1,3)]:
  for dr in range(L*K):
   r=calculate(L,K,a,b,ds=K//2,dr=dr)
   if r[7] and r[7]*L!=r[0]:print("L8 fraction counter",L,K,a,b,dr,r);break

 # Explicit counterexample to generalized absence of false events on relative shift:
 print("shift counter",calculate(2,12,3,8,n2=4,n1=12,d1=3))
 assert calculate(2,12,3,8,n2=4,n1=12,d1=3)[4:8] == (0,4,0,0)
 goods=bad=viol=0
 for L,K in [(2,4),(3,4),(2,8),(4,8),(3,12),(4,12)]:
  for a,b,F in product(range(K),range(L*K),[2,4,8,16]):
   p,T,Tf,m,t,f,coh,r,first,*_=calculate(L,K,a,b,F=F)
   if L*K%T==0:
    goods+=1;assert f==0 and r==p
   else:
    bad+=1;viol+=bool(f or r!=p)
 print("E0",goods,bad,viol); assert (goods,bad,viol)==(3680,2208,1936)
