#!/usr/bin/env python3
"""DS-B12 · Claude_B · two-frame geometric controls K0 / K1. R = 1. numpy, scipy. Static geometry only: no dynamics, no Q3 interior.
Usage: python3 DS-B12_CLAUDE_B_K0_K1.py PATH_TO_Dynamics_Stage   (reads DS-B05_foam_control_data.json for a negative control)
One conditional partition: Voronoi cells of the lattice {i(2,0,0)+u b1+v b2}; lateral columns at distance h shifted by +-2/3 along x."""
import sys, json, itertools, numpy as np
from scipy.spatial import HalfspaceIntersection, ConvexHull
from scipy.optimize import brentq
SRC=sys.argv[1]; H=2.3; WIN=np.array([[-3.2,9.2],[-4.,4.],[-4.,4.]]); KW=1.578247006584918; NAME={0:'A',1:'B',2:'C',3:'D'}; log=[]
def chk(ok,m): log.append(bool(ok)); print(('OK   ' if ok else 'FAIL ')+m)
def basis(h): return np.array([[2,0,0],[2/3,h,0],[-2/3,h/2,h*np.sqrt(3)/2]])
def site(k,h=H): return np.asarray(k)@basis(h)
KEYS=[k for k in itertools.product(range(-7,12),range(-4,5),range(-4,5))]
def idn(k): return NAME[k[0]] if k[1]==k[2]==0 and k[0] in NAME else 'q%+d%+d%+d'%k
# ---------- mesh ----------
def mesh(h=H):
    P=np.array([site(k,h) for k in KEYS]); cells={}
    box=[(np.eye(3)[a]*s,(-WIN[a][1] if s>0 else WIN[a][0]),'window') for a in range(3) for s in (1,-1)]
    for k,p in zip(KEYS,P):
        if np.any(p<WIN[:,0]-3) or np.any(p>WIN[:,1]+3): continue
        d=np.linalg.norm(P-p,axis=1); nb=[j for j in np.argsort(d)[1:60]]; hs=[(P[j]-p,-(P[j]@P[j]-p@p)/2,KEYS[j]) for j in nb]+box; A=np.array([np.r_[n,c]/np.linalg.norm(n) for n,c,_ in hs])
        x0=np.clip(p,WIN[:,0]+1e-3,WIN[:,1]-1e-3)
        if (A[:,:3]@x0+A[:,3]).max()>-1e-9:
            from scipy.optimize import linprog
            r=linprog([0,0,0,-1],A_ub=np.c_[A[:,:3],np.ones(len(A))],b_ub=-A[:,3],bounds=[(None,None)]*3+[(0,None)])
            if r.status or r.x[3]<1e-9: continue
            x0=r.x[:3]
        v=HalfspaceIntersection(A,x0).intersections; v=v[np.lexsort(np.round(v,7).T)]; V=[]
        for q in v:
            if not any(np.linalg.norm(q-w)<1e-7 for w in V): V.append(q)
        V=np.array(V); faces=[]
        for a,(n,c,key) in zip(A,hs):
            on=np.where(np.abs(V@a[:3]+a[3])<1e-7)[0]
            if len(on)<3: continue
            c0=V[on].mean(0); e=V[on[0]]-c0; e/=np.linalg.norm(e); g=np.cross(a[:3],e); o=on[np.argsort(np.arctan2((V[on]-c0)@g,(V[on]-c0)@e))]; ar=sum(np.cross(V[o[t]]-V[o[0]],V[o[t+1]]-V[o[0]]) for t in range(1,len(o)-1)); area=np.linalg.norm(ar)/2
            if area>1e-9: faces.append(dict(neighbour=key if key=='window' else idn(key),area=float(area),vertices=[int(t) for t in o]))
        cells[idn(k)]=dict(site=p.tolist(),vertices=V,faces=faces,volume=float(ConvexHull(V).volume),cut_by_window=any(q['neighbour']=='window' for q in faces))
    return cells
M=mesh(); vol=sum(c['volume'] for c in M.values()); box=float(np.prod(WIN[:,1]-WIN[:,0]))
sym=max(abs(f['area']-next((g['area'] for g in M[f['neighbour']]['faces'] if g['neighbour']==n),9e9)) for n,c in M.items() for f in c['faces'] if f['neighbour']!='window')
chk(abs(vol-box)<1e-8*box and sym<1e-8,f"разбивка: {len(M)} областей, сумма объёмов {vol:.9f} = окно {box:.3f}; все внутренние грани взаимны, площади совпадают до {sym:.1e}")
V0=np.sqrt(3)*H*H; full=[c['volume'] for c in M.values() if not c['cut_by_window']]
chk(max(abs(v-V0) for v in full)<1e-9 and not any(M[a]['cut_by_window'] for a in 'ABCD'),f"объёмы A, B, C, D и всех {len(full)} необрезанных областей равны √3·h² = {V0:.9f} R³ (области конгруэнтны сдвигом)")
nf={a:len(M[a]['faces']) for a in 'ABCD'}; ax={p:next(f['area'] for f in M[p[0]]['faces'] if f['neighbour']==p[1]) for p in ('AB','BC','CD')}
chk(set(nf.values())=={14} and min(ax.values())>.1,f"каждый продольный адрес: 14 граней; общие грани A|B, B|C, C|D площадью {ax['BC']:.6f} R²")
# ---------- carriers (DS-B09-A1, unchanged) ----------
th=np.linspace(0,2*np.pi,24001)[:-1]
circ=lambda i: np.c_[2*i+1+np.cos(th),0*th,np.sin(th)]
def wit(i): t=th-np.pi; r=(1+np.cos(t))/2; f=np.pi/2+KW*t; return np.c_[2*i+r*np.cos(f),r*np.sin(f),np.sin(t)/2]
def obl(i): e=np.array([.5,np.sqrt(3)/2]); x=.8*(1+np.cos(th)); return np.c_[2*i+x*e[0],x*e[1],1.181586833871*np.sin(th)]
FR={'K0':{'F0':dict(T={'Q':2},K={'Q':('c',2)}),'F1':dict(T={'Q':3},K={'Q':('c',2)})},
    'K1':{'F0':dict(T={'S':1,'H':2},K={'S':('c',1),'H':('c',2)}),'F1':dict(T={'S':2,'H':3},K={'S':('c',2),'H':('w',3)})},
    'K1+P':{'F0':dict(T={'P':0,'S':1,'H':2},K={'P':('c',0),'S':('c',1),'H':('c',2)}),'F1':dict(T={'P':1,'S':2,'H':3},K={'P':('c',1),'S':('c',2),'H':('w',3)})}}
curve=lambda k:{'c':circ,'w':wit,'o':obl}[k[0]](k[1])
allow=lambda k:[k[1],k[1]+1] if k[0]=='c' else [k[1]]
def sites(h): return np.array([site(k,h) for k in KEYS])
def ring_margin(P,al,h=H):
    """min over curve of (distance^2 to nearest forbidden site - distance^2 to nearest allowed site); Lipschitz-corrected between samples"""
    S=sites(h); own=np.min([((P-[2*i,0,0])**2).sum(1) for i in al],0); ok=[k not in [(i,0,0) for i in al] for k in KEYS]; near=S[ok]; near=near[np.linalg.norm(near-P.mean(0),axis=1)<7]
    v=np.min(((P[:,None]-near[None])**2).sum(2),1)-own; st=np.linalg.norm(np.roll(P,-1,0)-P,axis=1).max(); G=max(np.linalg.norm(near[None]-np.array([[2*i,0,0] for i in al])[:,None],axis=2).max(),1)
    return float(v.min()),float(2*G*st/2),P[int(v.argmin())]
def frame(f):
    r=dict(tori={},rings={}); T=f['T']; Cv={n:curve(k) for n,k in f['K'].items()}
    for n,i in T.items():
        ds=[]
        for q in M[NAME[i]]['faces']:                       # support of the horn torus (axis z) versus every face plane
            m=(np.asarray(M[q['neighbour']]['site'])-M[NAME[i]]['site']); d=np.linalg.norm(m)/2; u=m/(2*d); ds.append((d-(.5+.5*np.hypot(u[0],u[1])),q['neighbour']))
        z=sorted(ds); r['tori']['T_'+n]=dict(address=NAME[i],min_gap_to_faces=float(z[0][0]),touching=[b for a,b in z if a<1e-12],next_gap=float(next(a for a,b in z if a>=1e-12)))
    for n,k in f['K'].items():
        P=Cv[n]; mg,err,_=ring_margin(P,allow(k)); L=float(np.linalg.norm(np.roll(P,-1,0)-P,axis=1).sum()); res=dict(form={'c':'circle radius R','w':'surface witness DS-B09-A1'}[k[0]],presented_in=[NAME[i] for i in allow(k)],margin=mg,sampling_error_bound=err,length=L,named_cusps=[],min_implicit_outside_named=9.)
        near=np.argmin([((P-[2*i,0,0])**2).sum(1) for i in allow(k)],0); res['share_of_length']={NAME[i]:round(float((near==j).mean()),6) for j,i in enumerate(allow(k))}
        for m,i in T.items():
            d=P-[2*i,0,0]; R_=np.linalg.norm(d,axis=1); rho=np.hypot(d[:,0],d[:,1]); F=rho**2+d[:,2]**2-rho
            if R_.min()<1e-3: res['named_cusps'].append('T_'+m)
            res['min_implicit_outside_named']=min(res['min_implicit_outside_named'],float(F.min()))
        if k[0]=='w': d=np.linalg.norm(P-[2*k[1],0,0],axis=1); res['max_R_from_own_cusp']=float(d.max()); res['min_x_gap_to_end_faces']=float(1-np.abs(P[:,0]-2*k[1]).max())
        r['rings']['K_'+n]=res
    n=list(T); tt={}
    for a,b in itertools.combinations(n,2): tt[f'T_{a}|T_{b}']=float(2*abs(T[a]-T[b])-2)      # equators face each other along x
    r['torus_gaps']=tt; rr={}
    for a,b in itertools.combinations(n,2):
        c=[2*i for i in T.values()]; X,Y=Cv[a][::12],Cv[b][::12]; sh=[q for q in c if min(np.linalg.norm(X-[q,0,0],axis=1).min(),9)<1e-2 and np.linalg.norm(Y-[q,0,0],axis=1).min()<1e-2]
        for q in sh: X=X[np.linalg.norm(X-[q,0,0],axis=1)>.05]; Y=Y[np.linalg.norm(Y-[q,0,0],axis=1)>.05]
        rr[f'K_{a}|K_{b}']=dict(shared_cusp=[NAME[q//2] for q in sh],min_distance_elsewhere=float(np.sqrt(((X[:,None]-Y[None])**2).sum(2).min())))
    r['ring_pairs']=rr; pres={m:sorted({NAME[T[m]]}|{NAME[i] for i in allow(f['K'][m])}) for m in T}; U=sorted(set(sum(pres.values(),[])))
    r['accounting']=dict(presentation=pres,unique_addresses=U,unique_count=len(U),torus_addresses=len(set(T.values())),presentation_incidences=sum(map(len,pres.values())),postulated_whole_capacities=2*len(T),occupied_address_volume=float(len(U)*V0),shortfall_if_capacities_exclusive=2*len(T)-len(U)); return r
def step(a,b,meshA=M):
    bad=[]
    for n in a['T']:
        p,q=NAME[a['T'][n]],NAME[b['T'][n]]
        if p!=q and not any(f['neighbour']==q and f['area']>1e-9 for f in meshA[p]['faces']): bad.append(f'T_{n}: {p}→{q} без общей грани')
        if b['T'][n] not in [a['T'][n]]+allow(a['K'][n]): bad.append(f'T_{n}: новый адрес не предъявлен своим Q2 в исходном кадре')
    return bad
OUT={}
for K,fr in FR.items():
    OUT[K]={}
    for n,f in fr.items():
        r=OUT[K][n]=frame(f); R=r['rings'].values(); tag=f'{K} {n}'
        chk(all(t['min_gap_to_faces']>-1e-12 for t in r['tori'].values()) and len({t['address'] for t in r['tori'].values()})==len(r['tori']),f"{tag}: каждый тор в своей ячейке "+', '.join(f"{a}→{t['address']} (касание граней с {'/'.join(t['touching'])} в точке экватора, до прочих граней ≥ {t['next_gap']:.4f}R)" for a,t in r['tori'].items()))
        chk(all(x['margin']>x['sampling_error_bound'] and abs(x['length']-2*np.pi)<1e-6 for x in R),f"{tag}: кольца только в разрешённых адресах, "+', '.join(f"{a}: {'–'.join(x['presented_in'])} (запас {x['margin']:.4f}R², погрешность шага {x['sampling_error_bound']:.4f}; длина 2π{x['length']-2*np.pi:+.0e})" for a,x in r['rings'].items()))
        chk(all(x['min_implicit_outside_named']>-1e-12 for x in R) and all(v>=0 for v in r['torus_gaps'].values()) and all(v['min_distance_elsewhere']>1e-3 for v in r['ring_pairs'].values()),f"{tag}: проникновений нет; каспы "+', '.join(a+':'+'+'.join(x['named_cusps']) for a,x in r['rings'].items())+(f"; торы: зазоры {r['torus_gaps']}" if r['torus_gaps'] else '')+('; кольца вне общего каспа ≥ '+', '.join(f"{v['min_distance_elsewhere']:.4f}" for v in r['ring_pairs'].values()) if r['ring_pairs'] else ''))
    s=step(fr['F0'],fr['F1']); chk(not s,f"{K}: смена адресов торов через настоящую общую грань; ID и сетка обоих кадров одни и те же")
    a,b=OUT[K]['F0']['accounting'],OUT[K]['F1']['accounting']; print('     учёт',K,'F0:',a,'\n     учёт',K,'F1:',b)
w=OUT['K1']['F1']['rings']['K_H']; chk(w['max_R_from_own_cusp']<=1+1e-12 and w['min_x_gap_to_end_faces']>0,f"K1 F1: смятое K_H строго внутри ячейки D: max|X−O| = {w['max_R_from_own_cusp']:.9f}R, до торцевых граней ≥ {w['min_x_gap_to_end_faces']:.5f}R")
# ---------- boundary of the construction ----------
g=lambda h: ring_margin(circ(1),[1,2],h)[0]; hs=brentq(g,2.05,2.3,xtol=1e-10); hx=(np.sqrt(3)+np.sqrt(3+32/9))/2; _,_,pt=ring_margin(circ(1),[1,2],2.1)
S=sites(2.1); o=np.linalg.norm(S-pt,axis=1); thief=[idn(KEYS[j]) for j in np.argsort(o)[:4]]
chk(abs(hs-hx)<1e-6 and g(2.1)<0,f"граница параметра: h* = {hs:.7f}R (аналитически (√3+√(59/9))/2 = {hx:.7f}); при h = 2,1 запас {g(2.1):.4f}R², коллизия: точка ({pt[0]-3:+.3f}; {pt[1]:.3f}; {pt[2]:+.3f}) от центра кольца, ближе всех {thief[:2]}")
# ---------- negative controls ----------
J=json.load(open(SRC+'/DS-B05_foam_control_data.json')); same=J['sites']; loc={m:[next(c['id'] for c in J['modes'][m] if c.get('site') and np.allclose(c['site'],s)) for s in same] for m in ('unequal','equal')}; vols={m:[round(c['volume'],3) for c in J['modes'][m][:4]] for m in loc}
chk(loc['unequal']==loc['equal'] and vols['unequal']!=vols['equal'],f"отвергнуто как шаг: DS-B05 A→B — сетка другая (объёмы {vols['unequal']} → {vols['equal']}), адреса и носители те же")
perm={'A':'A','B':'C','C':'B','D':'D'}; mism=[a for a in perm if not np.allclose(M[a]['site'],M[perm[a]]['site'])]; chk(mism==['B','C'],f'отвергнуто: перенумерация ID без изменения геометрии (не совпали {mism})')
bad=step(dict(T={'S':1},K={'S':('c',1)}),dict(T={'S':3},K={'S':('c',3)})); chk(len(bad)==2,'отвергнуто: перескок — '+'; '.join(bad))
mo,_,po=ring_margin(obl(3),[3]); chk(mo<0,f"отвергнуто: косой локус v0.1 в ячейке D (запас {mo:.3f}R²)")
m1=ring_margin(circ(3),[3])[0]; chk(m1<0,f"отвергнуто: каноническое K_H в кадре сжатия (запас для одной ячейки D {m1:.3f}R²)")
c0=np.asarray(M['B']['vertices']); fn={f['neighbour'] for f in M['B']['faces']}; edge=[n for n,c in M.items() if n!='B' and n not in fn and sum(np.linalg.norm(c0-v,axis=1).min()<1e-7 for v in c['vertices'])>0]; print(f'     смежность: у B {len(fn)} соседей по грани положительной площади (наименьшая {min(f["area"] for f in M["B"]["faces"]):.4f} R²), касаний только ребром или вершиной {len(edge)}')
# ---------- correction to DS-B11-A1: share of ring LENGTH in the guest cell, equal weights ----------
def share(beta):
    b=np.radians(beta); D=np.pi/8; cg=np.sin(b)*np.cos(D); sg=np.sqrt(1-cg*cg); c=(sg+1)/2; Rc=c/np.sin(D); tg=sg/cg; per=lambda p,q:(lambda h:np.pi*(p+q)*(1+3*h/(10+np.sqrt(4-3*h))))(((p-q)/(p+q))**2); qf=lambda p:tg*p*np.sqrt(max(p*p/c/c-1,0)); p=brentq(lambda x:per(x,qf(x))-2*np.pi,c*(1+1e-9),3); q=qf(p); y0=c*q*q/(tg*p*p)
    T=lambda s:np.array([-s*0,np.cos(b),s*np.sin(b)]); u=np.array([-np.sin(D),0,np.cos(D)]); T1=np.cos(b)*np.array([0,1,0])+np.sin(b)*np.array([0,0,1]); T2=np.cos(b)*np.array([0,1,0])-np.sin(b)*np.array([-np.sin(2*D),0,np.cos(2*D)]); W=T1+T2; W/=np.linalg.norm(W); W*=np.sign(T1@u); t=np.linspace(0,2*np.pi,400001)[:-1]; P=Rc*np.cos(D)*np.array([np.cos(D),0,np.sin(D)])+np.outer(p*np.cos(t),u)+np.outer(q*np.sin(t)-y0,W); A=[Rc*np.array([np.cos(2*D*i),0,np.sin(2*D*i)]) for i in (0,1)]; g=(P**2).sum(1)<np.min([((P-a)**2).sum(1) for a in A],0); ds=np.hypot(p*np.sin(t),q*np.cos(t)); return g.mean(),(ds*g).sum()/ds.sum()
s=share(65.); print(f'     поправка к DS-B11-A1, 65°: доля отсчётов {s[0]:.4f}, доля длины кольца {s[1]:.4f}')
print(f'ИТОГО: {sum(log)} OK, {len(log)-sum(log)} FAIL')
occ={'A','B','C','D'}; js=dict(source='DS-B12 Claude_B 2026-12-29; conditional partition, not a physical Q3 size; ID is an address label only',R=1,h=H,lattice_basis=basis(H).tolist(),window=WIN.tolist(),cell_volume=V0,h_min=hs,address_key='A..D = longitudinal addresses x = 0, 2, 4, 6; q(i,u,v) = conditional background regions',same_mesh_in_all_frames=True,
  cells={n:dict(kind='longitudinal address' if n in occ else 'conditional Q3 region',site=[round(x,10) for x in c['site']],volume=c['volume'],cut_by_window=c['cut_by_window'],vertices=np.round(c['vertices'],10).tolist(),faces=c['faces']) for n,c in M.items()},
  carriers={K:{n:dict(tori={'T_'+a:dict(address=NAME[i],cusp=[2*i,0,0],axis=[0,0,1],major=.5,minor=.5) for a,i in f['T'].items()},rings={'K_'+a:(dict(form='circle',centre=[2*k[1]+1,0,0],radius=1,plane='xz') if k[0]=='c' else dict(form='surface witness',O=[2*k[1],0,0],k=KW)) for a,k in f['K'].items()}) for n,f in fr.items()} for K,fr in FR.items()},results=OUT)
json.dump(js,open('DS-B12_CLAUDE_B_K0_K1.json','w'),ensure_ascii=False,separators=(',',':'))
