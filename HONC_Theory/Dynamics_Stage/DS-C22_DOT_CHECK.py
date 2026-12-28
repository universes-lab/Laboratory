#!/usr/bin/env python3
"""Independent pair-event simulation of DS-C22 model IV.
Conditional model only; one alternating passage history per ring.
"""
from fractions import Fraction as Q

def norm(st, t):
    return tuple((k,max(Q(0),d-t)) for k,d in st)

def next_event(st, ell, slow=None):
    ready={}
    for i in range(8):
        j=(i-1)%8
        if st[i][0]==0 and st[j][0]==1:
            ready[i]=max(st[i][1],st[j][1])
    if not ready:return None
    t=min(ready.values())
    active=tuple(i for i,v in ready.items() if v==t)
    ns=list(st)
    assert len({i for c in active for i in (c,(c-1)%8)})==2*len(active)
    for i in active:
        j=(i-1)%8
        ns[i]=(1,t+ell)
        ns[j]=(0,t+8-ell+(slow[1] if slow and slow[0]==j else 0))
    return t,active,tuple(ns)

def start(ell,w):
    L=max(Q(8),8*ell/w,8*(8-ell)/(8-w))
    psi=w*L/8
    st=[]
    for i in range(8):
        last_own=(i*psi)%L-L
        if last_own+psi>=0:st.append((1,last_own+ell))
        else:st.append((0,last_own+psi+8-ell))
    return tuple(st)

def reach(st,ell,t):
    while True:
        e=next_event(st,ell)
        if e is None or e[0]>t:return st
        st=e[2]

def canonical(seq):
    return min(tuple(seq[i:]+seq[:i]) for i in range(len(seq)))

def orbit(st,ell,slow=None):
    seen={}; rec=[]; last=None
    for _ in range(30000):
        e=next_event(st,ell,slow)
        if e is None:return None
        t,active,st=e
        key=norm(st,t)
        if key in seen:
            k=seen[key]
            loop=rec[k:]
            duration=t-loop[0][0]
            seq=[(loop[i+1][0]-x[0] if i+1<len(loop) else t-x[0],x[1]) for i,x in enumerate(loop)]
            num=sum(0 in a for _,a,_ in loop)
            assert num and all(sum(k==1 for k,d in s)==sum(k==1 for k,d in loop[0][2]) for _,_,s in loop)
            return duration/num,canonical(seq),canonical([norm(s,tt) for tt,_,s in loop]),len(loop)
        seen[key]=len(rec); rec.append((t,active,st))
    raise RuntimeError("cycle not found")

for ell,label,w in [(Q(3),"60.1413",3),(Q(35675130064,10**10),"65",3),(Q(35675130064,10**10),"65",4)]:
    st=reach(start(ell,w),ell,Q(400)); base=orbit(st,ell)
    got=[]
    for q in range(1,16):
        s=list(st);kind,d=s[3];s[3]=(kind,max(d,Q(400))+Q(q,2))
        got.append(orbit(tuple(s),ell))
    assert all(x[0]==base[0] for x in got)
    rj=sum(x[1]==base[1] for x in got);rs=sum(x[2]==base[2] for x in got)
    print(label,"w",w,"base mean",float(base[0]),"same mean 15/15; time-labelled journal",rj,"/15; complete relative state cycle",rs,"/15")
    for d,x in enumerate(got,1):
        if x[1]!=base[1]:
            print("  counterexample delay",d/2,"baseline event groups",len(base[1]),"new",len(x[1]),"baseline simultaneous sizes",sorted(set(len(a) for _,a in base[1])),"new",sorted(set(len(a) for _,a in x[1])))
            break

# Same event projections not same microfraction itinerary.
# Each own passage of a specific mark n follows its earlier return at n-6,
# and its guest passage is shifted by 35, not 3, from its own passage.
own=[8*n for n in range(-8,9)]
long=[t+35 for t in own]
short=[t+3 for t in own]
assert [t for t in long if 0<=t<24]==[t for t in short if 0<=t<24]
print("Identical guest-event journal in [0,24):", [t for t in long if 0<=t<24])
print("At t=3 the same long-arc mark came from own-cusp t=-32, not t=0; actual next own-cusp of mark leaving t=0 is t=48, not t=8.")
