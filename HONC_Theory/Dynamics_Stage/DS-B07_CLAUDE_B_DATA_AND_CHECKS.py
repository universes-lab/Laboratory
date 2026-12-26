# DS-B07 · Claude_B · data and independent 3D checks for the Qf droplet stand (R = 1).
# Geometry: DS-I01 (Integrator) pose(); volumes/areas: DS-I03 §3. Nothing here assigns time, force or U.
import json, math, numpy as np
from math import cos, sin, pi
PI=pi
# ---------- DS-I01 poses (verbatim logic of DS-I01_Checks.pose, plus TT) ----------
T0,O0=np.array([0.,0,0]),np.array([1.,0,0])
def rot(p,c,axis,a):
    p=np.atleast_2d(p)-c; C,S=cos(a),sin(a); x,y,z=p[:,0],p[:,1],p[:,2]
    v=np.stack([x*C-z*S,y,x*S+z*C],1) if axis=='y' else np.stack([x*C-y*S,x*S+y*C,z],1)
    return v+c
def pose(p,u,mode):
    w=max(u-1,0)*PI; a=min(u,1)*PI
    if mode=='TO':  q=rot(p,T0,'z',a); return rot(q,np.array([-1.,0,0]),'y',w)
    if mode=='TT':  q=rot(p,T0,'z',a); return rot(q,T0,'z',-w)
    q=rot(p,O0,'y',a)
    if mode=='OO': return rot(q,O0,'y',-w)
    return rot(q,np.array([2.,0,0]),'z',w)          # OT ('loci')
def rigid(u,mode):
    B=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1.]]); P=pose(B,u,mode); t=P[0]; R=(P[1:]-t).T
    assert np.allclose(R.T@R,np.eye(3),atol=1e-12) and abs(np.linalg.det(R)-1)<1e-12; return R,t
HIST=['OT','OO','TO','TT']
for h,(mid,end) in {'OT':((2,1),(2,3)),'OO':((2,1),(0,1)),'TO':((0,-1),(-2,-1)),'TT':((0,-1),(0,1))}.items():
    for u,(tx,ox) in ((1,mid),(2,end)):
        R,t=rigid(u,h); assert np.allclose([t[0],(R@O0+t)[0]],[tx,ox],atol=1e-12), (h,u)
# ---------- carriers S in body frame ----------
def torus_pts(nt=240,nf=120):
    th,ph=np.meshgrid(np.linspace(0,2*PI,nt,endpoint=False),np.linspace(0,2*PI,nf,endpoint=False))
    r=0.5+0.5*np.cos(ph); return np.stack([r*np.cos(th),r*np.sin(th),0.5*np.sin(ph)],-1).reshape(-1,3)
def ring_pts(n=4000):
    t=np.linspace(0,2*PI,n,endpoint=False); return np.stack([1+np.cos(t),0*t,np.sin(t)],1)
ST,SR=torus_pts(),ring_pts(); S=np.vstack([ST,SR])
# ---------- DS-I03 §3 numbers ----------
VA=16.0; r=(3*VA/(4*PI))**(1/3)
cmin,cmax=2-r,r-1
VB=8*PI/3
q=1.0
for _ in range(200): f=PI*(3*q*q-2*q**3/3)-VB; d=PI*(6*q-2*q*q); q-=f/d
L=3-2*q; AB=2*VB/q+4*PI*q*q/3; AB_iso=4*PI*(3*VB/(4*PI))**(2/3)
NUM=dict(r=r,c_min=cmin,c_max=cmax,A_sphere=4*PI*r*r,V_crit=4*PI*1.5**3/3,front_cap_max=PI*(cmax-0.5+0.5-cmin)**2*(r-(cmax-cmin)/3) if False else None,
         q=q,L=L,V_caps=PI*q*q*L+4*PI*q**3/3,A_caps=AB,A_iso_B=AB_iso,V_torus_body=PI**2/4,A_torus_surface=PI**2,L_ring=2*PI)
h=cmax-cmin; NUM['front_cap_max']=PI*h*h*(r-h/3); NUM['front_cap_max_frac']=NUM['front_cap_max']/VA
V1=4*PI/3; Vcap=PI*0.5**2*(1-0.5/3); Vint=2*Vcap; Vuni=2*V1-Vint
NUM.update(P_V1=V1,P_Vint=Vint,P_Vuni=Vuni,P_A_union=2*(4*PI-2*PI*0.5),P_A_lens=2*(2*PI*0.5),P_neck_r=math.sqrt(3)/2,
           P_A_sphere_sameV=4*PI*(3*Vuni/(4*PI))**(2/3),P_two_sep_ratio=2*4*PI/(4*PI*(2)**(2/3)),P_free_vs_torus=Vuni-PI**2/4)
assert abs(Vint-5*PI/12)<1e-12 and abs(Vuni-9*PI/4)<1e-12
ref=dict(r=1.563185284,c_min=0.436814716,c_max=0.563185284,A_sphere=30.706532683,V_crit=14.137166941,front_cap_max=0.076311254,q=1.081753493,L=0.836493013,A_caps=20.390572966,A_iso_B=19.947869933)
for k,v in ref.items(): assert abs(NUM[k]-v)<5e-9,(k,NUM[k],v)
assert abs(NUM['front_cap_max_frac']*100-0.476945)<5e-7 and abs(NUM['V_caps']-VB)<1e-12
# ---------- containment margins in body frame (invariant under the common rigid motion) ----------
def sphere_margin(c):
    C=np.array([c,0,0]); return r-np.max(np.linalg.norm(S-C,axis=1))
def capsule_margin():
    a,b=np.array([0.5-L/2,0,0]),np.array([0.5+L/2,0,0]); ab=b-a; t=np.clip(((S-a)@ab)/(ab@ab),0,1); return q-np.max(np.linalg.norm(S-(a+np.outer(t,ab)),axis=1))
POL={'back':lambda ex:cmin,'mid':lambda ex:0.5,'front':lambda ex:cmax,'plusx':lambda ex:0.5+(cmax-0.5)*ex,'minusx':lambda ex:0.5-(cmax-0.5)*ex}
def cap(hh,rr): hh=min(max(hh,0),2*rr); return PI*hh*hh*(rr-hh/3)
NU=81
rows={}
for hst in HIST:
    for i in range(NU):
        u=2*i/(NU-1); R,t=rigid(u,hst); Sw=S@R.T+t; Tw=t; Ow=R@O0+t; e=R@np.array([1.,0,0]); ex=float(e[0])
        mS,MS=float(Sw[:,0].min()),float(Sw[:,0].max())
        rec=dict(u=u,T=Tw.tolist(),O=Ow.tolist(),e=e.tolist(),R=R.tolist(),t=t.tolist(),xmin=mS,xmax=MS,A={},B={})
        for pn,pf in POL.items():
            c=pf(ex); Cb=np.array([c,0,0]); Cw=R@Cb+t
            fx=Cw[0]+r-MS; bx=mS-(Cw[0]-r); fe=c+r-2; be=-1-(c-r)
            rec['A'][pn]=dict(c=c,C=Cw.tolist(),margin=float(sphere_margin(c)),front_x=float(fx),back_x=float(bx),front_e=float(fe),back_e=float(be),
                               capV_front_x=cap(fx,r),capV_back_x=cap(bx,r),capV_front_e=cap(fe,r),capV_back_e=cap(be,r))
        a_w=R@np.array([0.5-L/2,0,0])+t; b_w=R@np.array([0.5+L/2,0,0])+t; ax=b_w-a_w
        supx=lambda s:max(a_w[0]*s,b_w[0]*s)+q          # support of capsule in direction s*x
        rec['B']=dict(a=a_w.tolist(),b=b_w.tolist(),margin=float(capsule_margin()),front_x=float(max(a_w[0],b_w[0])+q-MS),back_x=float(mS-(min(a_w[0],b_w[0])-q)),
                      front_e=float(0.5+L/2+q-2),back_e=float(-1-(0.5-L/2-q)))
        lo_u=min(Tw[0],Ow[0])-1; hi_u=max(Tw[0],Ow[0])+1
        dT=np.linalg.norm(ST@R.T+t-Tw,axis=1).max(); dO=np.linalg.norm(SR@R.T+t-Ow,axis=1).max()
        rec['P']=dict(front_x=float(hi_u-MS),back_x=float(mS-lo_u),margin_T=float(1-dT),margin_O=float(1-dO),front_e=0.0,back_e=0.0)
        rows.setdefault(hst,[]).append(rec)
# ---------- voxel quadrature in 3D (independent of the analytic formulas) ----------
def voxel_checks(n=240):
    out={}
    lo,hi=np.array([-1.2,-1.65,-1.65]),np.array([2.2,1.65,1.65])        # contains sphere(c,r) for c in [cmin,cmax], the capsule and the torus
    g=[np.linspace(lo[k],hi[k],n,endpoint=False)+(hi[k]-lo[k])/n/2 for k in range(3)]; dv=np.prod((hi-lo)/n)
    X,Y,Z=np.meshgrid(*g,indexing='ij')
    tor=(np.sqrt(X**2+Y**2)-0.5)**2+Z**2<0.25
    out['V_torus_body']=float(tor.sum()*dv)
    for pn,c in (('back',cmin),('mid',0.5),('front',cmax)):
        inH=(X-c)**2+Y**2+Z**2<r*r
        out['A_'+pn]=dict(V=float(inH.sum()*dv),V_minus_torus=float((inH&~tor).sum()*dv),torus_outside=int((tor&~inH).sum()),
                          capV_front_x=float((inH&(X>2)).sum()*dv),capV_back_x=float((inH&(X<-1)).sum()*dv))
    t=np.clip((X-(0.5-L/2))/L,0,1); dd=(X-(0.5-L/2)-t*L)**2+Y**2+Z**2; inC=dd<q*q
    out['B']=dict(V=float(inC.sum()*dv),V_minus_torus=float((inC&~tor).sum()*dv),torus_outside=int((tor&~inC).sum()),capV_front_x=float((inC&(X>2)).sum()*dv),capV_back_x=float((inC&(X<-1)).sum()*dv))
    inT=X**2+Y**2+Z**2<1; inO=(X-1)**2+Y**2+Z**2<1
    out['P']=dict(V_T=float(inT.sum()*dv),V_O=float(inO.sum()*dv),V_int=float((inT&inO).sum()*dv),V_uni=float((inT|inO).sum()*dv),
                  V_uni_minus_torus=float(((inT|inO)&~tor).sum()*dv),torus_outside_T=int((tor&~inT).sum()))
    out['n']=n; out['dv']=dv; return out
VOX=voxel_checks()
# ---------- area by triangulated mesh ----------
def mesh_area(f,nu=400,nv=200):
    uu,vv=np.meshgrid(np.linspace(0,2*PI,nu+1),np.linspace(0,PI,nv+1)); P=f(uu,vv)
    a=P[:-1,:-1];b=P[:-1,1:];c=P[1:,1:];d=P[1:,:-1]
    return float((np.linalg.norm(np.cross(b-a,c-a),axis=-1).sum()+np.linalg.norm(np.cross(c-a,d-a),axis=-1).sum())/2)
sph=lambda uu,vv:np.stack([r*np.sin(vv)*np.cos(uu),r*np.sin(vv)*np.sin(uu),r*np.cos(vv)],-1)
def caps(uu,vv):
    # profile along x: hemisphere(q) – cylinder(L) – hemisphere(q), parametrised by arclength s in [0,1] (vv/pi)
    s=vv/PI; Ltot=PI*q+L; arc=s*Ltot
    x=np.where(arc<PI*q/2,-q*np.cos(arc/q),np.where(arc<PI*q/2+L,arc-PI*q/2,L+q*np.sin((arc-PI*q/2-L)/q)))
    rho=np.where(arc<PI*q/2,q*np.sin(arc/q),np.where(arc<PI*q/2+L,q,q*np.cos((arc-PI*q/2-L)/q)))
    return np.stack([x,rho*np.cos(uu),rho*np.sin(uu)],-1)
def union_area(nu=800,nv=400):
    uu,vv=np.meshgrid(np.linspace(0,2*PI,nu+1),np.linspace(0,PI,nv+1)); P=np.stack([np.sin(vv)*np.cos(uu),np.sin(vv)*np.sin(uu),np.cos(vv)],-1)
    a=P[:-1,:-1];b=P[:-1,1:];c=P[1:,1:];d=P[1:,:-1]; ar=(np.linalg.norm(np.cross(b-a,c-a),axis=-1)+np.linalg.norm(np.cross(c-a,d-a),axis=-1))/2
    cen=(a+b+c+d)/4; outside=np.linalg.norm(cen-np.array([1,0,0]),axis=-1)>1   # sphere T: part outside ball O
    return float(2*ar[outside].sum()), float(2*ar[~outside].sum())
_ua,_la=union_area()
AREA=dict(A_mesh=mesh_area(sph),B_mesh=mesh_area(caps,400,800),P_union_mesh=_ua,P_lens_mesh=_la)
# ---------- admissible centre set of the sphere (body frame): {C : max_S |C-p| <= r} ----------
def maxdist(C):
    return np.max(np.linalg.norm(S[::7]-C,axis=1))
gx=np.linspace(0.42,0.58,33); gy=np.linspace(-0.45,0.45,37); gz=np.linspace(-0.45,0.45,37)
adm=[[x,y,z] for x in gx for y in gy for z in gz if maxdist(np.array([x,y,z]))<=r]
adm=np.array(adm)
ADM=dict(n=len(adm),x=[float(adm[:,0].min()),float(adm[:,0].max())],y=[float(adm[:,1].min()),float(adm[:,1].max())],z=[float(adm[:,2].min()),float(adm[:,2].max())],
         pts=np.round(adm[::3],4).tolist())
out=dict(task='DS-B07 Qf droplet stand data (Claude_B 2026-12-26); main mode P = paired droplets per DS-I03-A1, A/B = merge controls',units='R=1',geometry='DS-I01 Integrator: T=(0,0,0), O=(1,0,0), horn torus a=b=1/2 axis z, ring radius 1 in xz plane; poses OT/OO/TO (DS-I01 pose) and TT',
         numbers=NUM,voxel=VOX,area=AREA,admissible_centres=ADM,policies={'back':'c=2-r','mid':'c=1/2','front':'c=r-1','plusx':'c=1/2+(r-3/2)(e.x), continuous choice','minusx':'c=1/2-(r-3/2)(e.x)'},
         U='not defined (DS-I03 §3, §5 C): no reproducible occupied set U supplied',
         poses=rows)
json.dump(out,open('/home/claude/ls/ds07/DS-B07_droplet_data.json','w'),ensure_ascii=False)
print(json.dumps({k:v for k,v in NUM.items()},indent=0)); print(json.dumps(VOX,indent=0)); print(AREA); print({k:v for k,v in ADM.items() if k!='pts'})
print('P', {k:v for k,v in NUM.items() if k.startswith('P_')}, VOX['P'], AREA); print('margins', {p:rows['OT'][0]['A'][p]['margin'] for p in POL}, rows['OT'][0]['B']['margin'])
for hst in HIST: print(hst,[(round(x['u'],2),round(x['A']['front']['front_x'],4),round(x['A']['front']['back_x'],4),round(x['B']['front_x'],4)) for x in rows[hst][::20]])
