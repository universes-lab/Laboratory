"""Independent numerical replay of DS-B08 HTML export; no browser or network."""
import json, math, sys
from pathlib import Path
import numpy as np
import subprocess
here=Path(__file__).resolve().parent
source=here/'DS-C12_CLAUDE_A_DATA.npz'
if not source.exists(): source=here.parent/'ds_c12'/'DS-C12_CLAUDE_A_DATA.npz'
profile=np.load(source,allow_pickle=False)
xx,rr=profile['M1_x'],profile['M1_r']
r=lambda x:np.interp(x,xx,rr,left=0,right=0)
x=np.linspace(1,3,20001)
ov=np.trapezoid(np.pi*np.minimum(r(x),r(x-2))**2,x)
print('coaxial overlap (integral):',ov)
assert abs(ov-6.6626)<2e-4
# Independent F-membership of two foreign carrier sample sets in F(L1),
# relative x to T1 = x+2. Strict interior, not a boundary touch.
u=np.linspace(0,2*np.pi,1440,endpoint=False)
v=np.linspace(0,2*np.pi,720,endpoint=False)
U,V=np.meshgrid(u,v)
T=np.stack([(.5+.5*np.cos(V))*np.cos(U),(.5+.5*np.cos(V))*np.sin(U),.5*np.sin(V)],-1).reshape(-1,3)
K=np.stack([1+np.cos(u),np.zeros_like(u),np.sin(u)],-1)
def inF(p):
    x=p[:,0]+2
    return (x>2+1e-8)&(x<3-1e-8)&(p[:,1]**2+p[:,2]**2<r(x)**2-1e-8)
print('T0, K0 strictly in F(L1), sample fraction:',inF(T).mean(),inF(K).mean())
assert inF(T).mean()>.45 and inF(K).mean()>.4
def z(u):return np.array(complex(math.cos(u),math.sin(u)))
def reference(s):
    t=np.array([0.,-2.,-4.],complex); e=np.ones(3,complex); poses=[]; frames=[(t.copy(),e.copy())]
    for k,(pivot,ids,a) in enumerate([(0,[0],s),(0,[1,2],s),(1,[2],-s),(1,[0,1],-s),(0,[0],-s),(0,[1,2],-s),(1,[2],s),(1,[0,1],s)]):
        for m in range(121):
            q=t.copy(); g=e.copy(); w=z(a*np.pi*m/(3*120))
            q[ids]=t[pivot]+(q[ids]-t[pivot])*w;g[ids]*=w
            poses.append((q,g,pivot,ids,k,m/120))
        t,e=q,g;frames.append((t.copy(),e.copy()))
    return frames,poses
def xy(v):return np.array(v)[...,0]+1j*np.array(v)[...,1]
def compare(d,s):
    frames,poses=reference(s); err=0
    assert len(d['frames'])==9 and len(d['poses'])==968
    for df,(t,e) in zip(d['frames'],frames):
        err=max(err,np.max(abs(xy(df['T'])-t)),np.max(abs(xy(df['O'])-(t+e))),np.max(abs(xy(df['e'])-e)))
    for p,(t,e,pivot,ids,k,u) in zip(d['poses'],poses):
        assert p['act']==k+1 and p['pivot']==f'T{pivot}' and p['moving']==[f'L{i}' for i in ids] and abs(p['u']-u)<1e-10
        assert p['cusps']==[[0,1],[1,2],[2]]
        err=max(err,np.max(abs(xy(p['T'])-t)),np.max(abs(xy(p['e'])-e)),abs(p['gap']-(abs(t[0]-t[2])-2)))
    assert err<1e-10
    print('sign',s,'968 export poses & 9 frames, max error:',err)
    assert 'NOT a valid joint partition' in d['shells']['note']
out=json.loads(subprocess.check_output(['node',str(here/'DS-B08_DOT_EXTRACT.js')]))
assert np.max(abs(np.array(out['profile'])-rr))<1e-9
assert out['start']['frame']==0 and not out['start']['interp'] and out['start']['shells']=='sel'
for s in (1,-1):
    cycle=out['cycles'][str(s)]
    compare(cycle['export'],s)
    for cameras in cycle['cams']: assert cameras[0]==cameras[1]==cameras[2]
print('all 1601 profile samples, both sign orders, fixed camera in 3 views: PASS')
html=(here/'Qf_Three_Latchers_Alternating_Pivots_v0_1.html').read_text()
assert all(x in html for x in ['data-sh="off"','data-sh="sel"','data-sh="all"','id="L_interp"','id="diagWarn"','НЕ допустимая','id="exp"'])
print('shell and interpolation controls and warning present in source; live rendering not replayed.')
