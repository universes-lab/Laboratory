import numpy as np
from scipy.optimize import brentq
from scipy.spatial import cKDTree
from math import *
def geometry(beta_deg):
    N=8; dl=pi/N; b=radians(beta_deg); cg=sin(b)*cos(dl); d=1+sqrt(1-cg*cg); c=d/2; Rc=c/sin(dl); tg=sqrt(1-cg*cg)/cg
    def q(p): return tg*p*sqrt(max(p*p/(c*c)-1,0))
    def per(p,q):
        a,b=max(p,q),min(p,q); h=((a-b)/(a+b))**2; return pi*(a+b)*(1+3*h/(10+sqrt(4-3*h)))
    p=brentq(lambda p:per(p,q(p))-2*pi,c*(1+1e-12),c*60); Q=q(p); y0=c*Q*Q/(tg*p*p)
    rhat=lambda phi:np.array([cos(phi),0,sin(phi)])
    that=lambda phi:np.array([-sin(phi),0,cos(phi)])
    Y=np.array([0,1,0])
    A=np.array([Rc*rhat(2*dl*i) for i in range(N)])
    T=np.array([cos(b)*Y+(-1)**i*sin(b)*that(2*dl*i) for i in range(N)])
    rings=[]
    t=np.arange(720)*2*pi/720
    t=np.concatenate([t,[(atan2(y0/Q,-c/p))%(2*pi),(atan2(y0/Q,c/p))%(2*pi)]])
    for i in range(N):
        pm=2*dl*i+dl; M=rhat(pm)*Rc*cos(dl); u=that(pm); W=T[i]+T[(i+1)%N]; W=W/np.linalg.norm(W)
        if np.sign(T[i]@u)!=np.sign(cg): W=-W
        rings.append(M+np.outer(p*np.cos(t),u)+np.outer(-y0+Q*np.sin(t),W))
    return A,T,np.concatenate(rings), (cg,Rc,p,Q,y0)
def dist(P,A,T,tree):
    out=tree.query(P)[0]
    for a,t in zip(A,T):
        r=P-a; z=r@t; rho=np.linalg.norm(r-z[:,None]*t,axis=1)
        out=np.minimum(out,np.maximum(0,np.hypot(rho-.5,z)-.5))
    return out
def main():
    ntheta=180;nphi=360
    theta=np.arange(ntheta+1)*pi/ntheta; phi=np.arange(nphi)*2*pi/nphi
    tt,pp=np.meshgrid(theta,phi,indexing='ij')
    S=np.stack((np.sin(tt)*np.cos(pp),np.cos(tt),np.sin(tt)*np.sin(pp)),axis=-1).reshape(-1,3)
    for beta in [65,60,67]:
        A,T,K,params=geometry(beta); tree=cKDTree(K)
        print('beta',beta,'cg Rc p q y0',params,'min |ring|',np.linalg.norm(K,axis=1).min(),'f0',dist(np.zeros((1,3)),A,T,tree)[0])
        y=np.linspace(-2.2,2.2,881); dst=dist(np.stack((y*0,y,y*0),axis=-1),A,T,tree); i=np.argmin(dst); print('axis min',dst[i], 'at y',y[i])
        for r in [.65,.8,.85,.9,.95,1,1.05,1.1,1.2,1.3,1.4]:
            vals=dist(r*S,A,T,tree);at=np.argmax(vals); bound=vals[at]+r*(pi/(2*ntheta)+pi/nphi)
            print(r,'max',round(vals[at],8),'upper bound',round(bound,8),'location',r*S[at])
if __name__=='__main__':main()
