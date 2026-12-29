#!/usr/bin/env python3
"""DS-B11-A1 · Claude_B · small static feasibility test (no dynamics). numpy, scipy. R = 1.
1) G8 + central ball: one power cell per cusp centre (equal weights) and one for the guest (weight w0). 2) One ring of radius R
through two adjacent sites at distance 2R in regular equal-volume cells: margin = min(power to other sites) - min(power to two owners)."""
import numpy as np, itertools
from scipy.optimize import brentq
from scipy.spatial import cKDTree
def G8(beta):
    b=np.radians(beta); D=np.pi/8; cg=np.sin(b)*np.cos(D); sg=np.sqrt(1-cg*cg); c=(sg+1)/2; Rc=c/np.sin(D); tg=sg/cg
    def per(p,q): h=((p-q)/(p+q))**2; return np.pi*(p+q)*(1+3*h/(10+np.sqrt(4-3*h)))
    qf=lambda p: tg*p*np.sqrt(max(p*p/c/c-1,0)); p=brentq(lambda x: per(x,qf(x))-2*np.pi, c*(1+1e-9), 3); q=qf(p); y0=c*q*q/(tg*p*p); f=np.arange(8)*2*D; s=(-1.)**np.arange(8)
    A=Rc*np.c_[np.cos(f),0*f,np.sin(f)]; T=np.cos(b)*np.array([0,1,0])+(s*np.sin(b))[:,None]*np.c_[-np.sin(f),0*f,np.cos(f)]; t=np.linspace(0,2*np.pi,4001)[:-1]; K=[]
    for i in range(8):
        m=(2*i+1)*D; u=np.array([-np.sin(m),0,np.cos(m)]); w=T[i]+T[(i+1)%8]; w/=np.linalg.norm(w); w*=np.sign(T[i]@u); K.append(Rc*np.cos(D)*np.array([np.cos(m),0,np.sin(m)])+np.outer(p*np.cos(t),u)+np.outer(q*np.sin(t)-y0,w))
    return Rc,A,T,K
def torus(A,T):
    e=np.cross(T,[0,1,0]); e/=np.linalg.norm(e); g=np.cross(T,e); U,V=[x.ravel()[:,None] for x in np.meshgrid(np.linspace(0,2*np.pi,241),np.linspace(0,2*np.pi,121))]; r=.5+.5*np.cos(V); return A+r*np.cos(U)*e+r*np.sin(U)*g+.5*np.sin(V)*T
sq=lambda P,a: ((P-a)**2).sum(1)
for beta in (60.14129759,65.,67.):
    Rc,A,T,K=G8(beta); own=[np.minimum(sq(r,A[i]),sq(r,A[(i+1)%8])) for i,r in enumerate(K)]
    lo=Rc*(2-Rc); hT=min((sq(P,0)-sq(P,A[i])).min() for i,P in enumerate(torus(A[i],T[i]) for i in range(8))); hK=min((sq(r,0)-o).min() for r,o in zip(K,own)); share=np.mean([(sq(r,0)<o).mean() for r,o in zip(K,own)])
    a=np.pi/4; M=np.array([[np.cos(a),0,-np.sin(a)],[0,-1,0],[np.sin(a),0,np.cos(a)]]); s8=max(cKDTree(K[(i+1)%8]).query(K[i]@M.T)[0].max() for i in range(8))
    print(f"beta={beta}: w0 >= {lo:.4f} (ball R inside), w0 <= {hT:.4f} (tori), w0 <= {hK:.4f} (rings) -> {'WINDOW' if lo<=min(hT,hK) else 'no window'}; ring share in guest cell at w0=0: {share:.4f}; S8 (det {np.linalg.det(M):.0f}) residual {s8:.1e}")
S={'cubic':[(0,0,0)],'FCC 12':[(0,0,0),(.5,.5,0),(.5,0,.5),(0,.5,.5)],'BCC 14':[(0,0,0),(.5,.5,.5)],'A15 12/14':[(0,0,0),(.5,.5,.5),(.25,0,.5),(.75,0,.5),(.5,.25,0),(.5,.75,0),(0,.5,.25),(0,.5,.75)]}
t=np.linspace(0,2*np.pi,721)
for n,B in S.items():
    P=np.array([np.add(b,g) for g in itertools.product(range(-2,3),repeat=3) for b in B],float); W=np.array(([.00248026247372]*2+[0]*6 if n[0]=='A' else [0]*len(B))*125); o=62*len(B); res={}
    for j in range(len(B)):
        i=o+j; d=np.linalg.norm(P-P[i],axis=1)
        for k in np.argsort(d)[1:15]:
            Q=P*2/d[k]; w=W*4/d[k]**2; m=(Q[i]+Q[k])/2; e=(Q[k]-Q[i])/2; a=np.cross(e,[.3,.5,.81]); a/=np.linalg.norm(a); b=np.cross(e,a); near=[x for x in np.where(np.linalg.norm(Q-m,axis=1)<4.5)[0] if x not in (i,k)]
            def mar(f): p=m+np.outer(np.cos(t),e)+np.outer(np.sin(t),np.cos(f)*a+np.sin(f)*b); return (np.min([sq(p,Q[x])-w[x] for x in near],0)-np.minimum(sq(p,Q[i])-w[i],sq(p,Q[k])-w[k])).min()
            F=np.linspace(0,np.pi,181); f=max(F,key=mar); f=max(np.linspace(f-.02,f+.02,41),key=mar); key=round(float(d[k]),4); res[key]=max(res.get(key,-9),round(float(mar(f)),4))
    print(n,'margin/R^2 by neighbour distance (periods):',res)
print('simultaneous presentation of one ring in both cusps (6 labels, 48 units): long arc 35 units / 4 gaps =',35/4,'; short arc 13 / 2 =',13/2,'; rigid equal gap = 8')
