#!/usr/bin/env python3
"""Independent full named 6-fraction event history at beta=60.14129759°.
Conditional F model: FIFO queues, mutually ready paired events, immediate release.
"""
from fractions import Fraction as Q
from collections import deque
N=8
def init(t0=Q(400)):
    ring=[]
    for i in range(N):
        ph=(3*i)%8
        lg=[]; sh=[]
        for k in range(-10,80):
            o=Q(ph+8*k); g=o+35
            if o<=t0<g: lg.append((g,k%6))
            elif g<=t0<o+48:sh.append((o+48,k%6))
        assert len(lg)+len(sh)==6
        ring.append([deque(lg),deque(sh)])
    return ring
def clone(st):
    return [[deque(q) for q in r] for r in st]
def next_event(st):
    avail=[]
    for i in range(N):
        j=(i-1)%N
        if st[i][1] and st[j][0]:
            avail.append((max(st[i][1][0][0],st[j][0][0][0]),i))
    if not avail: return None
    t=min(x[0] for x in avail)
    edges=tuple(i for d,i in avail if d==t)
    moves=[(i,st[i][1].popleft(),st[(i-1)%N][0].popleft()) for i in edges]
    for i,own,guest in moves:
        st[i][0].append((t+35,own[1]))
        st[(i-1)%N][1].append((t+13,guest[1]))
    assert all(len(r[0])+len(r[1])==6 and len({m for q in r for _,m in q})==6 for r in st)
    return t,edges,tuple((i,own[1],guest[1]) for i,own,guest in moves)
def delay(st,i,q,pos,dt):
    t,m=st[i][q][pos];st[i][q][pos]=(t+dt,m)
def represent(st,t,labels):
    return tuple(tuple(tuple((max(Q(0),d-t),m) if labels else max(Q(0),d-t) for d,m in q) for q in r) for r in st)
def periods(st,t0):
    st=clone(st); unseen=[None,None]; keys=[{},{}]
    for n in range(5000):
        t,es,ms=next_event(st)
        for k,labels in enumerate([False,True]):
            if unseen[k] is not None:continue
            key=represent(st,t,labels)
            if key in keys[k]:unseen[k]=(t-keys[k][key][0],n-keys[k][key][1])
            else:keys[k][key]=(t,n)
        if all(v is not None for v in unseen):return unseen
    return unseen
r0=init(); r1=clone(r0); delay(r1,3,0,-1,Q(3,2))
W=sum(len(r[0]) for r in r0); assert W==35
# compare before/after; delay of latest entrant at last own pass, not next due event
for n in range(200):
    a=next_event(r0);b=next_event(r1)
    assert sum(len(r[0]) for r in r0)==sum(len(r[0]) for r in r1)==35
    if a[:2]!=b[:2]:
        print('same upper events',n,'then',a[:2],b[:2],'; labels:',a[2],b[2]);break
else:raise AssertionError
print('unperturbed cycle (unlabelled vs fully labelled):',periods(init(),400))
# Exact examples of two registered kasps for same ring (when two different
# fractions are ready), not a claim that physical overlap is allowed.
found=None
for i in range(8):
    for q in range(2):
        for d in range(1,16):
            st=init();delay(st,i,q,0,Q(d,2))
            for n in range(150):
                t,edges,m=next_event(st)
                dual=[(c+1,(c+1)%8+1) for c in edges if (c+1)%8 in edges]
                if dual:
                    found=(i+1,q,str(Q(d,2)),str(t),tuple(c+1 for c in edges),dual,m);break
            if found:break
        if found:break
    if found:break
print('simultaneous two ports of a ring after one delay:',found)
