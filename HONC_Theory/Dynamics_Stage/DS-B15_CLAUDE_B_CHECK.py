# DS-B15: причальное кольцо в каспе A1 каркаса G8. R=1. Каркас берётся из скрипта Dot DS-T14 без изменений.
# Запуск: python DS-B15_CLAUDE_B_CHECK.py <путь к DS-T14_DOT_SPHERICAL_BARRIER_CHECK.py>
import sys, importlib.util, numpy as np
from scipy.spatial import cKDTree
sp=importlib.util.spec_from_file_location('dott14',sys.argv[1]); G=importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
ok=[]
def chk(n,c,v=''): ok.append(bool(c)); print('OK  ' if c else 'FAIL',n,v)
s=2*np.pi*np.arange(1440)/1440
def tube(P,a,t):  # расстояние со знаком до тела рогатого тора
    r=P-a; z=r@t; return np.hypot(np.linalg.norm(r-np.outer(z,t),axis=1)-.5,z)-.5
def tor(a,t,m=200):
    e=np.cross(t,[.3,.9,.2]); e/=np.linalg.norm(e); g=np.cross(t,e)
    u,v=[x.ravel()[:,None] for x in np.meshgrid(2*np.pi*np.arange(m)/m,2*np.pi*np.arange(m)/m)]; r=.5+.5*np.cos(v)
    return a+r*np.cos(u)*e+r*np.sin(u)*g+.5*np.sin(v)*t
circ=lambda a,u,t: a+u-np.outer(np.cos(s),u)+np.outer(np.sin(s),t)      # окружность R через a и a+2u
def link(a,b):
    a=a[::2]; b=b[1::2]; da=(np.roll(a,-1,0)-np.roll(a,1,0))/2; db=(np.roll(b,-1,0)-np.roll(b,1,0))/2
    r=a[:,None]-b[None]; return abs((np.einsum('ijk,ijk->ij',r,np.cross(da[:,None],db[None]))/np.linalg.norm(r,axis=2)**3).sum()/4/np.pi)
def mid(a,t):
    e=np.cross(t,[.3,.9,.2]); e/=np.linalg.norm(e); return a+.5*np.outer(np.cos(s),e)+.5*np.outer(np.sin(s),np.cross(t,e))
def frame(beta):
    A,T,K,_=G.geometry(beta); K=K.reshape(8,722,3); h=A[0]/np.linalg.norm(A[0]); return A,T,K,h,np.cross(T[0],h)
_memo={}
def margins(F,psi):
    q=(id(F[2]),psi)
    if q not in _memo: _memo[q]=_margins(F,psi)
    return _memo[q]
def _margins(F,psi):
    A,T,K,h,v=F; p=np.radians(psi); u=np.cos(p)*h+np.sin(p)*v; E=A[0]+2*u; R=circ(A[0],u,T[0]); TE=tor(E,T[0],120)
    return (min(tube(R,A[j],T[j]).min() for j in range(1,8)), min(cKDTree(R).query(K[j])[0].min() for j in range(1,7)),
            min(min(tube(TE,A[j],T[j]).min(),tube(tor(A[j],T[j],120),E,T[0]).min()) for j in range(8)), min(tube(K[j],E,T[0]).min() for j in range(8))),u,E,R
if __name__=='__main__':
    print('1. Геометрия причала: сектор направлений и зазоры')
    keep=[]
    for b in (60.14129759,65.):
        F=frame(b); keep.append(F); A,T,K,h,v=F
        for i in (0,7):
            c=K[i].mean(0)-A[0]; print(f'   beta={b:.4f}: собственное кольцо K{i+1} уходит из каспа под углом {np.degrees(np.arctan2(c@v,c@h)):.1f} град')
        good=[p for p in range(-180,180) if min(margins(F,p)[0][:2])>0 and margins(F,p)[0][2]>-1e-9 and margins(F,p)[0][3]>0]
        chk(f'beta={b:.4f}: допустимый сектор сплошной',good==list(range(good[0],good[-1]+1)),f'{good[0]}..{good[-1]} град от направления наружу')
        m=margins(F,180)[0]; chk('причал внутрь камеры стандартным кольцом запрещён',m[0]<0,f'заход в чужой тор {m[0]:.3f}R')
        m,u,E,R=margins(F,0); print(f'   наружу: зазоры кольцо-торы {m[0]:.3f}, кольцо-кольца K2..K7 {m[1]:.3f}, тор-торы {m[2]:.3f} (касание T1), кольца G8-тор {m[3]:.3f}')
        LT=[link(R,mid(A[j],T[j])) for j in range(8)]; chk('сцепка: только свой тор и T1',abs(LT[0]-1)<.01 and max(LT[1:])<.01 and abs(link(R,mid(E,T[0]))-1)<.01)
        chk('длина внешнего кольца 2piR; длины колец G8 прежние',all(abs(np.linalg.norm(np.diff(np.r_[k[:720],k[:1]],axis=0),axis=1).sum()-2*np.pi)<2e-3 for k in K))
        # камера
        dmin=min(min(np.linalg.norm(margins(F,p)[3],axis=1).min(),tube(np.zeros((1,3)),margins(F,p)[2],T[0])[0]) for p in good)
        chk('внешний латчер не ближе своего каспа к центру',abs(dmin-np.linalg.norm(A[0]))<1e-3,f'{dmin:.4f}R')
        if b==65.: chk('внутренняя компонента (|X|<0,9R) не затронута',dmin-.9>1,f'запас {dmin-1.9:.3f}R')
        ax=min(np.hypot(*(margins(F,p)[3][:,[0,2]].T)).min() for p in good); ax2=min(tube(np.c_[0*(y:=np.linspace(-4,4,1601)),y,0*y],margins(F,p)[2],T[0]).min() for p in good)
        chk('осевой канал радиуса R внешним латчером не перекрыт',min(ax,ax2)>1,f'кольцо {ax:.3f}R, тор {ax2:.3f}R от оси')
        # 8 причалов сразу и вторая организация из двух латчеров
        H=[a/np.linalg.norm(a) for a in A]; X=[circ(A[i],H[i],T[i]) for i in range(8)]; EE=[A[i]+2*H[i] for i in range(8)]
        d=min(cKDTree(X[i]).query(X[j])[0].min() for i in range(8) for j in range(i)); q=min(tube(X[i],EE[j],T[j]).min() for i in range(8) for j in range(8) if i!=j); w=min(np.linalg.norm(EE[i]-EE[j]) for i in range(8) for j in range(i))
        chk('восемь причалов наружу совместимы между собой',min(d,q)>0 and w>2,f'кольца {d:.3f}, кольцо-тор {q:.3f}, центры торов {w:.3f}')
        E2=E+2*u; R2=circ(E,u,T[0]); chk('хвост: второй внешний латчер',min(min(tube(R2,A[j],T[j]).min() for j in range(8)),min(cKDTree(R2).query(k)[0].min() for k in K))>0)
    print('2. Разбивка на сайтах каспов, центра и внешнего тора (60,1413 град, вес центра -0,1)')
    F=frame(60.14129759); A,T,K,h,v=F; m,u,E,R=margins(F,0); S=np.r_[A,[E],[[0,0,0]]]; W=np.r_[np.zeros(9),-.1]
    D=lambda P:((P[:,None]-S[None])**2).sum(2)-W
    def marg(P,own): d=D(P); return (np.delete(d,own,1).min(1)-d[:,own].min(1)).min()
    g=np.random.default_rng(0).normal(size=(40000,3)); ball=g/np.linalg.norm(g,axis=1)[:,None]
    r=[marg(K[i],[i,(i+1)%8]) for i in range(8)]; print(f'   кольца G8 {min(r):.4f}; внешнее кольцо в ячейках T1 и E {marg(R,[0,8]):.4f}; внешний тор {marg(tor(E,T[0]),[8]):.4f}; торы G8 {min(marg(tor(A[i],T[i]),[i]) for i in range(8)):.4f}; гость {marg(ball,[9]):.4f}')
    chk('все локусы и гость в своих ячейках',min(r)>0 and marg(R,[0,8])>-1e-9 and marg(tor(E,T[0]),[8])>-1e-9)
    print('3. Граф прохождений: сколько независимых циклов у связной сборки')
    def cycles(n,to):  # to[i] - чей касп проходит кольцо i
        par=list(range(n)); f=lambda x:x if par[x]==x else f(par[x])
        for i,j in enumerate(to): par[f(i)]=f(j)
        comp={}; 
        for i in range(n): comp.setdefault(f(i),0); 
        seen=set(); c={k:0 for k in comp}
        for i in range(n):
            x=i
            for _ in range(n): x=to[x]
            if x not in seen:
                c[f(x)]+=1; y=x
                while y not in seen: seen.add(y); y=to[y]
        return c
    rng=np.random.default_rng(2); full=True
    for _ in range(3000):
        n=rng.integers(2,20); to=[(i+rng.integers(1,n))%n for i in range(n)]; full&=all(x==1 for x in cycles(n,to).values())
    chk('3000 случайных сборок: в каждой связной части ровно один цикл',full)
    print('4. События в каспе A1 (фрагмент K8, K1, K2 и внешние X, Y; G8 целиком не считалась)')
    pat=lambda L:set(np.r_[0,np.cumsum(L)[:-1]]%48)
    U=pat([8]*6); V=pat([7,6,8,9,10,8])
    for nm,P in (('8,8,8,8,8,8',U),('7,6,8,9,10,8',V)):
        both=lambda d:sum(((k)%48 in P) and ((k-d)%48 in P) for k in range(48)); print(f'   серии {nm}: смен сразу в двух каспах: G8 (дуга 35) {both(35)}, внешнее стандартное кольцо (дуга 24) {both(24)}')
    chk('стандартное внешнее кольцо с равными сериями: все 6 смен сквозные, с другим рисунком ни одной',sum((k-24)%48 in U for k in U)==6 and sum((k-24)%48 in V for k in V)==0)
    def run(px,coupled,tail,hold=None,n=1200,off=0):
        P=dict(K8=U,K1=U,K2=U,X=px,Y=U); ph=dict(K8=3,K1=0,K2=-3,X=24+off,Y=48+off)
        C={'A1':{'K8':35,'K1':0},'A2':{'K1':35,'K2':0}}
        if coupled: C['A1']['X']=24
        if tail: C['E']={'X':0,'Y':24}
        J={k:[] for k in ('K8','K1','K2','X','XE')}; rounds=0; where={'K8':35,'K1':0,'X':24,'K2':0}; own=0
        for t in range(1,n):
            adv={k for k in P if not(hold and hold[0]==k and hold[1]<=t<hold[1]+hold[2])}
            vis=lambda k,a:(ph[k]+1-a)%48 in P[k]; r=0
            while True:
                bad={k for k in adv for c in C.values() if k in c and vis(k,c[k]) and any(o not in adv or not vis(o,a) for o,a in c.items())}
                if not bad: break
                adv-=bad; r+=1
            rounds=max(rounds,r)
            for k in adv:
                if k in where and vis(k,where[k]): J[k].append(t)
                if k=='X' and vis(k,0): J['XE'].append(t)
                ph[k]+=1
        return J,rounds
    def shift(a,b): 
        d=[(x,y) for x,y in zip(a,b) if x!=y]; return d[0] if d else None
    mean=lambda j:np.mean(np.diff(j[-37:]))
    base={}
    for nm,px,cp,off in (('раздельные, без связи',U,0,5),('совпали, без связи',U,0,0),('совпали, связаны',U,1,0),('другой рисунок, связаны',V,1,0)):
        J,_=run(px,cp,0,off=off); H,_=run(px,cp,0,('X',200,3),off=off); base[nm]=(J,H)
        print(f"   {nm}: A1 K8 {J['K8'][3:7]} K1 {J['K1'][3:7]} X {J['X'][3:7]} | средний интервал K1 {mean(J['K1']):.2f}, X {mean(J['X']):.2f} | задержка X на 3: первая сдвинутая смена K1 {shift(J['K1'],H['K1'])}, K2 {shift(J['K2'],H['K2'])}")
    a,b=base['совпали, без связи'],base['совпали, связаны']
    chk('до сбоя журналы A1 одинаковы, после сбоя X различны',all(a[0][k]==b[0][k] for k in ('K8','K1','X')) and a[1]['K1']==a[0]['K1'] and b[1]['K1']!=b[0]['K1'])
    chk('другой рисунок меняет темп каспа G8',abs(mean(base['другой рисунок, связаны'][0]['K1'])-8)>.1)
    print('5. Внешний латчер в составе второй организации (хвост Y в его собственном каспе)')
    for nm,px in (('равные серии',U),('7,6,8,9,10,8',V)):
        J,r=run(px,1,1); H,r2=run(px,1,1,('Y',200,3)); q=J['K1'][-7:]; z=shift(J['K1'],H['K1']); e=shift(J['XE'],H['XE'])
        print(f"   {nm}: сквозных смен X {len(set(J['X'])&set(J['XE']))} из {len(J['X'])}; интервал K1 {mean(J['K1']):.2f}; сбой Y: касп E {e}, касп A1 {z}; кругов переспроса до {max(r,r2)}")
    print(f'ИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
