import numpy as np
from pathlib import Path
# use published geometry functions only, independent membership comparisons
src=Path('DS-B11-A1_CLAUDE_B_FEASIBILITY.py').read_text(); exec(src.split('for beta in (')[0])
for beta in (60.14129759,65.,67.):
    Rc,A,T,K=G8(beta)
    rt=[]; rk=[]; vals=[]
    for i,r in enumerate(K):
        P=torus(A[i],T[i]); d=sq(P,A[i]); others=np.min([sq(P,a) for j,a in enumerate(A) if j!=i],axis=0); rt.append(float((others-d).min()))
        own=np.minimum(sq(r,A[i]),sq(r,A[(i+1)%8])); others=np.min([sq(r,a) for j,a in enumerate(A) if j not in (i,(i+1)%8)],axis=0); rk.append(float((others-own).min()))
        h=sq(r,0)-own; index=int(h.argmin()); vals.append((float(h[index]),index,float(index*360/len(r))))
    lo=Rc*(2-Rc); print(beta,'ball lower',lo,'tor-other margin',min(rt),'ring-other margin',min(rk),'center versus allowed pair witness min',min(vals))
    if beta==60.14129759:
        w0=-.1
        print('at w0=-0.1 center vs ball margin',w0-lo,'rings vs center margin',min(vals)[0]-w0,'tori vs center margin',-lo-w0)
# exact lower bound on 6 cyclic gaps given two arcs 35 (four),13(two)
print('witness t406 gaps:',[35/4]*4+[13/2]*2,'min',13/2,'total',4*35/4+2*13/2)
for w in range(1,8):
    ell=3.5675130064
    print(w,max(8,8*ell/w,8*(8-ell)/(8-w)))
# stronger: all eight cusp weights independently variable; central ball imposes wi-w0 <= Rc*(Rc-2)
for beta in (60.14129759,65.,67.):
    Rc,A,T,K=G8(beta); P=K[0][3000]; bound=Rc*(Rc-2); needed=[float(np.dot(P-a,P-a)-np.dot(P,P)) for a in A[[0,1]]]
    # analytic minimum of tor/other-cusp power margin with equal weights: support function of a horn torus
    mt=[]
    for i in range(8):
        for j in range(8):
            if i==j: continue
            D=A[j]-A[i]; n=np.linalg.norm(D); perp=np.linalg.norm(D-np.dot(D,T[i])*T[i]); mt.append(n*n-n-perp)
    print(beta,'unequal-weight upper each wi-w0',bound,'required at ring witness',needed,'impossible gap',min(needed)-bound,'analytic other-cusp tor margin',min(mt))
