"""DS-C09 independent control: DS-B04 geometry, not a physical update law.
Set DSB04_JSON to the original DS-B04_loaded_gluon_check.json if elsewhere.
"""
import json, math, os
from pathlib import Path
import numpy as np
path=Path(os.environ.get('DSB04_JSON',Path(__file__).parent/'DS-B04_loaded_gluon_check.json'))
data=json.loads(path.read_text())
def load(scene, name):
    g=data['report'][scene]['geom']
    ts=[t for t in g['tori'] if t['grp']==name and t['role']=='cycle']
    own={r['owner']:r for r in g['rings']}
    A=np.array([t['A'] for t in ts]); T=np.array([t['T'] for t in ts])
    T=T/np.linalg.norm(T,axis=1)[:,None]
    rr=[own[t['n']] for t in ts]; C=np.array([r['C'] for r in rr])
    U=np.array([r['u'] for r in rr]); V=np.array([r['W'] for r in rr])
    # Ellipse shape as a quadratic tensor; unaffected by parametrization sign.
    H=np.array([r['p']**2*np.outer(u,u)+r['q']**2*np.outer(v,v) for r,u,v in zip(rr,U,V)])
    K=np.cross(U,V); c=A.mean(axis=0)
    return A,T,C,H,K,c
def match(A,T,C,H,K,c,Q,axial=True,oriented=False):
    for i,a in enumerate(A):
        j=np.argmin(np.linalg.norm(A-(Q@(a-c)+c),axis=1))
        if np.linalg.norm(A[j]-(Q@(a-c)+c))>1e-6:return False
        tj=Q@T[i]
        if oriented:
            if axial: tj=np.linalg.det(Q)*tj
            if np.linalg.norm(tj-T[j])>1e-6:return False
            if np.linalg.norm(np.linalg.det(Q)*Q@K[i]-K[j])>1e-6:return False
        elif min(np.linalg.norm(tj-T[j]),np.linalg.norm(tj+T[j]))>1e-6:return False
        if np.linalg.norm(Q@(C[i]-c)+c-C[j])>1e-6:return False
        if np.linalg.norm(Q@H[i]@Q.T-H[j])>1e-6:return False
    return True
def check(name,scene):
    A,T,C,H,K,c=load(scene,name)
    s=C-A; b=np.cross(A-c,s).sum(0)
    if name=='Z':
        x=(A[1]-A[0])/np.linalg.norm(A[1]-A[0]); y=T[0]; z=np.cross(x,y); F=np.stack([x,y,z])
        ops=[F.T@np.diag([a,b,d])@F for a in [-1,1] for b in [-1,1] for d in [-1,1]]
    else:
        z=np.cross(A[0]-c,A[1]-c);z=z/np.linalg.norm(z)
        x=(A[0]-c)/np.linalg.norm(A[0]-c); y=np.cross(z,x);F=np.stack([x,y,z])
        ops=[]
        for k in range(len(A)):
            a=k*2*math.pi/len(A); q=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
            for f in [1,-1]:
                for d in [1,-1]:ops.append(F.T@q@np.diag([1,f,d])@F)
    print(name,'sumS',np.linalg.norm(s.sum(0)),'K',np.round(F@b,8))
    for label,oriented,axial in [('owners',False,True),('oriented axial',True,True),('oriented polar',True,False)]:
        grp=[Q for Q in ops if match(A,T,C,H,K,c,Q,axial,oriented)]
        proper=[Q for Q in grp if np.linalg.det(Q)>0]
        def dim(G):return np.linalg.matrix_rank(sum(G)/len(G),tol=1e-8)
        print(label,len(grp),dim(grp),'proper only',len(proper),dim(proper))
    if name=='Z':
        # Independently derive signed current-pivot selection from a difference in the
        # hypothetical own content. No fixed sign or alternate index in this recurrence.
        a=np.array([-1.,1.]); mark=np.array([0,0]); seq=[a.mean()]
        # External first event, choose left or right; subsequent rule uses current content.
        for first in [0,1]:
            a=np.array([-1.,1.]); mark=np.array([0,0]); seq=[a.mean()]
            for k in range(4):
                p=a[first] if k==0 else (a[np.argmax(mark)] if mark[0]!=mark[1] else a.mean())
                nxt=2*p-a
                mark=(abs(nxt-a)>1e-8).astype(int); a=nxt; seq.append(a.mean())
            print('fresh-candidate seed',first,'center sequence',seq)
        # With one pivot held and separation 2R, a path of two steps each <=2R
        # cannot reach the opposite point on the fixed-radius sphere.
        rho=np.linalg.norm(A[1]-A[0])
        for n in [1,2,3,4]:print('fixed pivot subdivisions',n,'chord',2*rho*math.sin(math.pi/(2*n)))
for name,scene in [('Z','TREE'),('W','TREE'),('G','GQ')]:check(name,scene)
