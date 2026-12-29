# DS-B16: две полные загруженные G8 и одно трёхкасповое кольцо X. R=1.
# Запуск: python DS-B16_CLAUDE_B_CHECK.py <DS-T14_DOT_SPHERICAL_BARRIER_CHECK.py> [выходной.json]
# Каркас G8 берётся из скрипта Dot DS-T14, кольцо X из DS-T03 §2; обе геометрии не меняются.
import sys, json, numpy as np
from scipy.spatial import cKDTree
G={'__name__':'dot'}; exec(open(sys.argv[1]).read(),G)
S=.55; D=2*np.pi*(1-S)/(3*np.sqrt(3)); RHO=D+S; PHI=25.
U=[np.array([np.cos(2*np.pi*k/3),np.sin(2*np.pi*k/3),0]) for k in range(3)]; N=[np.array([-u[1],u[0],0]) for u in U]
ok=[]
def chk(n,c,v=''): ok.append(bool(c)); print('OK  ' if c else 'FAIL',n,v)
def ringX(m=2880):                       # граница оболочки трёх дисков радиуса S; параметр - длина дуги
    la=S*2*np.pi/3; q=la+np.sqrt(3)*D; o=[]
    for x in (np.arange(m)*2*np.pi/m+la/2)%(2*np.pi):
        k=int(x//q); y=x-k*q; c=2*np.pi*k/3; a=c-np.pi/3+min(y,la)/S
        o.append(D*U[k%3]+S*np.array([np.cos(a),np.sin(a),0])+max(0,y-la)*np.array([-np.sin(a),np.cos(a),0]))
    return np.array(o)
def tor(a,t,m=240):
    e=np.cross(t,[.3,.9,.2]); e/=np.linalg.norm(e); g=np.cross(t,e)
    u,v=[x.ravel()[:,None] for x in np.meshgrid(2*np.pi*np.arange(m)/m,2*np.pi*np.arange(m)/m)]; r=.5+.5*np.cos(v)
    return a+r*np.cos(u)*e+r*np.sin(u)*g+.5*np.sin(v)*t
def tube(P,a,t):                         # расстояние со знаком до тела рогатого тора
    r=P-a; z=r@t; return np.hypot(np.sqrt(np.maximum((r*r).sum(1)-z*z,0))-.5,z)-.5
def mid(a,t,m=720):
    s=2*np.pi*(np.arange(m)+.37)/m; e=np.cross(t,[.3,.9,.2]); e/=np.linalg.norm(e); return a+.5*np.outer(np.cos(s),e)+.5*np.outer(np.sin(s),np.cross(t,e))
def link(a,b):
    da=(np.roll(a,-1,0)-np.roll(a,1,0))/2; db=(np.roll(b,-1,0)-np.roll(b,1,0))/2; r=a[:,None]-b[None]
    return abs((np.einsum('ijk,ijk->ij',r,np.cross(da[:,None],db[None]))/np.linalg.norm(r,axis=2)**3).sum()/4/np.pi)
def build(beta,phi=PHI):
    A,T,K,par=G['geometry'](beta); K=K.reshape(8,722,3)[:,:720]; r=A[0]/np.linalg.norm(A[0]); B0=np.c_[r,np.cross(T[0],r),T[0]]
    C=[RHO*U[0]]; X=[N[0]]; R=[ringX()]; g=[]; M_=[]
    for k,f in ((1,phi),(2,-phi)):       # k=1: сборка A, k=2: сборка B
        f=np.radians(f); u,n=U[k],N[k]; out=-(np.cos(f)*u+np.sin(f)*np.cross(n,u)); M=np.c_[out,np.cross(n,out),n]@B0.T; c=RHO*u-M@A[0]
        C+=list(A@M.T+c); X+=list(T@M.T); R+=[q@M.T+c for q in K]; g.append(c); M_.append(M)
    return np.array(C),np.array(X),R,np.array(g),M_,par
name=['X']+[f'A{i}' for i in range(8)]+[f'B{i}' for i in range(8)]
own=[[0,1,9]]+[[1+i,1+(i+1)%8] for i in range(8)]+[[9+i,9+(i+1)%8] for i in range(8)]   # касп(ы), которые проходит кольцо j
def report(beta,js=None):
    print(f'\n=== beta = {beta} ==='); C,X,R,g,M,par=build(beta); n=17; TS=[tor(C[i],X[i]) for i in range(n)]
    eT=1.5*np.pi/240; eR=np.pi*max(par[2],1)/720
    L=[np.linalg.norm(np.roll(r,-1,0)-r,axis=1).sum() for r in R]
    chk('длина 17 колец 2piR',max(abs(np.array(L)-2*np.pi))<2e-3,f'наибольшее отклонение ломаной {max(abs(np.array(L)-2*np.pi)):.1e}R; X точно 2pi s+3 sqrt3 d = {2*np.pi*S+3*np.sqrt(3)*D:.12f}')
    # касательная = ось тора в каждом назначенном каспе; расстояние до каспа
    w=0; h=0
    for j,r in enumerate(R):
        for i in own[j]:
            q=np.argmin(np.linalg.norm(r-C[i],axis=1)); t=r[(q+1)%len(r)]-r[q-1]; w=max(w,1-abs(t@X[i])/np.linalg.norm(t)); h=max(h,np.linalg.norm(r[q]-C[i]))
    chk('35 каспов-прохождений: кольцо в каспе и касательно к оси',h<6e-3 and w<2e-4,f'шаг выборки: {h:.1e}R, 1-cos {w:.1e}')
    use=[sum(i in o for o in own) for i in range(n)]; chk('колец в каспе: A0 и B0 по 3, X 1, остальные по 2',use[0]==1 and use[1]==use[9]==3 and all(use[i]==2 for i in range(n) if i not in(0,1,9)))
    # 2D-2D
    tt=np.full((n,n),np.inf)
    for i in range(n):
        for j in range(n):
            if i!=j: tt[i,j]=tube(TS[i],C[j],X[j]).min()
    tt=np.minimum(tt,tt.T); near={(1+i,1+(i+1)%8) for i in range(8)}|{(9+i,9+(i+1)%8) for i in range(8)}; near={tuple(sorted(p)) for p in near}
    tri=[(0,1),(0,9),(1,9)]; P=[(i,j) for i in range(n) for j in range(i+1,n)]
    a=min(tt[p] for p in near); b=min(tt[p] for p in tri); rest=[p for p in P if p not in near and p not in tri]; c=min(rest,key=lambda p:tt[p]); cross=min((p for p in rest if p[0]<9<=p[1] or p[0]==0),key=lambda p:tt[p])
    print(f'  тор-тор, {len(P)} пар: 16 соседних внутри G8 (касание прежнего каркаса) {a:.4f}; три хозяина X {b:.4f} (точно >= 0.02908); остальные {len(rest)}: min {tt[c]:.4f} {name[c[0]]}-{name[c[1]]}; новые (не хозяева) min {tt[cross]:.4f} {name[cross[0]]}-{name[cross[1]]}')
    chk('тор-тор: проникновений нет',a>-1e-3 and b>.02908 and tt[c]-eT>0,f'поправка выборки {eT:.4f}')
    # 1D-2D
    rt=np.array([[tube(R[j],C[i],X[i]).min() for i in range(n)] for j in range(n)]); own_=min(rt[j,i] for j in range(n) for i in own[j]); f=min(((j,i) for j in range(n) for i in range(n) if i not in own[j]),key=lambda p:rt[p]); nw=min(((j,i) for j in range(n) for i in range(n) if i not in own[j] and (j==0 or i==0 or (j<9)!=(i<9))),key=lambda p:rt[p])
    print(f'  кольцо-тор, 289 пар: 35 назначенных {own_:.1e}; остальные 254: min {rt[f]:.4f} K_{name[f[0]]}-T_{name[f[1]]}; новые min {rt[nw]:.4f} K_{name[nw[0]]}-T_{name[nw[1]]}')
    chk('кольцо-тор: входа в тело нет',own_>-1e-9 and rt[f]-eR>0,f'поправка {eR:.4f}')
    # 1D-1D
    tr=[cKDTree(r) for r in R]; rr={}; share={}
    for i,j in P:
        s=set(own[i])&set(own[j]); q=R[i]
        if s:
            q=q[np.min([np.linalg.norm(q-C[k],axis=1) for k in s],0)>.1]; share[i,j]=tr[j].query(q)[0].min()
        else: rr[i,j]=tr[j].query(q)[0].min()
    m=min(rr,key=rr.get); nn=min((p for p in rr if p[0]==0 or p[0]<9<=p[1]),key=rr.get)
    print(f'  кольцо-кольцо, 136 пар: с общим каспом {len(share)}, вне 0.1R от каспа min {min(share.values()):.4f}; без общего каспа {len(rr)}: min {rr[m]:.4f} {name[m[0]]}-{name[m[1]]}; новые min {rr[nn]:.4f} {name[nn[0]]}-{name[nn[1]]}')
    chk('кольцо-кольцо: встречи только в назначенных каспах',len(share)==20 and min(share.values())>0 and rr[m]-2*eR>0)
    nl=[np.cross(R[j][0]-R[j][240 if j else 960],R[j][120 if j else 480]-R[j][360 if j else 1440]) for j in range(n)]; nl=[v/np.linalg.norm(v) for v in nl]
    chk('в каждом общем каспе плоскости колец различны (общая только касательная)',all(np.linalg.norm(np.cross(nl[i],nl[j]))>.05 for i,j in share),f'min sin {min(np.linalg.norm(np.cross(nl[i],nl[j])) for i,j in share):.3f}')
    # гости
    for q,s in ((0,'A'),(1,'B')):
        dT=[tube(g[q][None],C[i],X[i])[0]-1 for i in range(n)]; dK=[np.linalg.norm(r-g[q],axis=1).min()-1 for r in R]; me=range(1+8*q,9+8*q); fo=[i for i in range(n) if i not in me]
        print(f'  гость {s}: запас до своего каркаса: торы {min(dT[i] for i in me):.5f}, кольца {min(dK[i] for i in me):.4f}; до чужого: торы {min(dT[i] for i in fo):.4f}, кольца {min(dK[i] for i in fo):.4f}')
        chk(f'гость {s} помещается, чужие локусы не ближе 1.9R к его центру',min(dT+dK)-eR>0 and min(min(dT[i],dK[i]) for i in fo)-eR>.9)
    chk('два гостя не пересекаются',np.linalg.norm(g[0]-g[1])>2,f'расстояние центров {np.linalg.norm(g[0]-g[1]):.4f}R')
    # сцепки
    Q=[r[::len(r)//720] for r in R]; LK=np.array([[link(Q[j],mid(C[i],X[i])) for i in range(n)] for j in range(n)]); W=np.array([[float(i in own[j]) for i in range(n)] for j in range(n)])
    chk('матрица сцепок 17x17: ровно 35 единиц на назначенных местах',abs(LK-W).max()<.02,f'невязка {abs(LK-W).max():.4f}')
    H=max(link(Q[i],Q[j]) for i in range(1,9) for j in range(9,17)); chk('лишних сцепок колец A с кольцами B нет',H<.02,f'{H:.4f}')
    # разбивка
    dd=np.linalg.norm(C[:,None]-C[None],axis=2); print('  расстояния каспов: хозяева X',np.round([dd[p] for p in tri],4),'; соседи G8',round(dd[1,2],4),'; шары R вокруг адресов перекрываются в',int((dd[np.triu_indices(n,1)]<2-1e-9).sum()),'парах')
    sites=np.r_[C,g]; Rc=par[1]; lo=Rc*(2-Rc); sq=lambda P,a:((P-a)**2).sum(1)
    up=min((sq(R[j],g[q])-np.minimum(sq(R[j],C[own[j][0]]),sq(R[j],C[own[j][1]]))).min() for q in (0,1) for j in range(1+8*q,9+8*q))
    print(f'  степенная разбивка, вес центра w0: шар гостя требует w0 >= {lo:.4f}, кольца G8 требуют w0 <= {up:.4f} ->','окно есть' if lo<=up else 'КОНФЛИКТ')
    w=np.r_[np.zeros(17),[(lo+min(up,0))/2 if lo<=up else 0]*2]; pw=lambda P:((P[:,None]-sites[None])**2).sum(2)-w
    def mar(P,o): d=pw(P); return (np.delete(d,o,1).min(1)-d[:,o].min(1)).min()
    v=np.random.default_rng(0).normal(size=(40000,3)); v/=np.linalg.norm(v,axis=1)[:,None]
    z=dict(rings=min(mar(R[j],own[j]) for j in range(1,17)),tori=min(mar(TS[i],[i]) for i in range(17)),guests=min(mar(g[q]+v,[17+q]) for q in (0,1)))
    lab=pw(R[0]).argmin(1); fr={name[i]:round(float((lab==i).mean()),4) for i in np.unique(lab)}
    print(f"  при w0={w[-1]:.4f}: запас колец G8 {z['rings']:.4f}, торов {z['tori']:.1e}, гостей {z['guests']:.4f}; длина K_X по ячейкам {fr}")
    if lo<=up: chk('кроме K_X все локусы и гости в разрешённых ячейках',min(z.values())>-1e-3)
    if js: json.dump(dict(units='R=1',beta=beta,phi=PHI,names=name,cusps=C.round(10).tolist(),axes=X.round(10).tolist(),guests=g.round(10).tolist(),M_A=M[0].round(12).tolist(),M_B=M[1].round(12).tolist(),ring_passes=own,ringX=dict(s=S,d=D,rho=RHO),rings=[r[::len(r)//240].round(6).tolist() for r in R],flavour_own=['сладкий','кислый','солёный','горький']*2,flavour_neighbour=['горький','солёный','сладкий','кислый']*2),open(js,'w'),ensure_ascii=False)
    return tt,rt
def graph(arrows,V):
    p=list(range(V)); f=lambda x:x if p[x]==x else f(p[x])
    for a,b in arrows: p[f(a)]=f(b)
    c=len({f(i) for i in range(V)}); return len(arrows),c,len(arrows)-V+c
if __name__=='__main__':
    cyc=[(1+i,1+(i+1)%8) for i in range(8)]; cyB=[(a+8,b+8) for a,b in cyc]
    print('=== Граф: узлы - полные латчеры, стрелка - прохождение чужого каспа ===')
    for nm,ar,V in (('A: одна G8 + X',cyc+[(0,1)],9),('B: две G8 + обычное X',cyc+cyB+[(0,1)],17),('C: две G8 + X через три каспа',cyc+cyB+[(0,1),(0,9)],17)):
        e,c,b=graph(ar,V); print(f'  {nm}: латчеров {V}, стрелок {e}, компонент {c}, независимых циклов {b}')
    chk('только C: одна компонента и два цикла',graph(cyc+cyB+[(0,1),(0,9)],17)==(18,1,2) and graph(cyc+cyB+[(0,1)],17)[1]==2)
    report(65.,sys.argv[2] if len(sys.argv)>2 else None); report(60.14129759)
    print('\n=== Семейство поз при 65 град: A повёрнута на phi, B на -phi вокруг осей своих портовых торов ===')
    for f in range(-60,86,5):
        C,X,R,g,M,par=build(65.,f); TS=[tor(C[i],X[i],48) for i in range(17)]; tri={(0,1),(0,9),(1,9)}
        a=min(min(tube(TS[i],C[j],X[j]).min(),tube(TS[j],C[i],X[i]).min()) for i in range(17) for j in range(9,17) if i<9 and (i,j) not in tri)
        b=min(tube(R[j][::4],C[i],X[i]).min() for j in range(17) for i in range(17) if i not in own[j] and (j==0 or i==0 or (j<9)!=(i<9)))
        c=min(cKDTree(np.vstack(R[9:])).query(np.vstack(R[1:9]))[0].min(),min(cKDTree(R[0]).query(R[j])[0].min() for j in range(1,17) if j not in(1,8,9,16)))
        e=min(tube(TS[0],C[j],X[j]).min() for j in range(2,9)); print(f'  phi={f:4d}: новые зазоры тор-тор {min(a,e):.3f}, кольцо-тор {b:.3f}, кольцо-кольцо {c:.3f}')
    print(f'\nИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
