# DS-B17: сборка C из готовых деталей DS-B04. Новых форм нет: только перенос целых частей поворотом на 180 градусов.
# Запуск: python DS-B17_CLAUDE_B_ASSEMBLY.py <DS-B04_loaded_gluon_check.json> [выход.json]
import sys, json, itertools, numpy as np
from scipy.spatial import cKDTree
J=json.load(open(sys.argv[1])); v=lambda x:np.array(x,float)
C2y=np.diag([-1.,1,-1]); C2z=np.diag([-1.,-1,1])
def turn(o,M,ren):
    o=dict(o)
    for k in ('A','T','C','u','W','O','ex','ey'):
        if k in o: o[k]=(M@v(o[k])).tolist()
    if 'owner' in o: o['owner']=ren(o['owner']); o['threads']=[ren(x) for x in o['threads']]; o['n']='K_'+o['owner']
    else: o['n']=ren(o['n'])
    return o
def scene(s): g=J['report'][s]['geom']; return {t['n']:t for t in g['tori']},{r['owner']:r for r in g['rings']}
ADD=['U1','U2','U3','MW','W1','W2','W3','W4','D1','D2','D3','MZ','Z1','Z2']            # две боковые ветви TREE целиком
def shift(o,d,ren):                       # перенос целой детали вдоль нити без поворота
    o=dict(o)
    for k in ('A','C','O'):
        if k in o: o[k]=(v(o[k])+d).tolist()
    if 'owner' in o: o['owner']=ren(o['owner']); o['threads']=[ren(x) for x in o['threads']]; o['n']='K_'+o['owner']
    else: o['n']=ren(o['n'])
    return o
def longer(T,R,k):                        # k пар целых L1 на каждом рукаве между развилкой D и ягодой G
    for a,g in (('A','G'),('B','H')):
        d=v(T[a+'3']['A'])-v(T[a+'1']['A']); assert abs(v(T[a+'3']['T'])@v(T[a+'1']['T']))>1-1e-12     # шаг повтора нити: два звена
        for n in [x for x in T if x[0]==g or x=='M'+g]:
            ren=lambda x:{a+'3':a+str(3+2*k)}.get(x,x); T[n]=dict(shift(T[n],k*d,ren),src='перенос TWO'); R[n]=shift(R[n],k*d,ren)
        for j in range(1,k+1):
            for i in (2,3):
                ren=lambda x:x[0]+str(int(x[1:])+2*j); x,y=shift(T[a+str(i)],j*d,ren),shift(R[a+str(i)],j*d,ren); T[x['n']]=dict(x,src='новое L1'); R[x['n']]=y
def build(k=1):
    T,R=scene('TWO'); T={k:dict(t,src='TWO') for k,t in T.items()}; R={k:dict(r,n='K_'+k) for k,r in R.items()}
    longer(T,R,k) if k else None
    t,r=scene('TREE'); a=lambda n:{'B1':'A1','B2':'A2'}.get(n,n+'a'); b=lambda n:{'A1':'B1','A2':'B2'}.get(n,n[:-1]+'b')
    for n in ADD:
        x,y=turn(t[n],C2y,a),turn(r[n],C2y,a); T[x['n']]=dict(x,src='TREE'); R[x['n']]=y           # перенос ветвей TREE на рукав A
        z,w=turn(x,C2z,b),turn(y,C2z,b); T[z['n']]=dict(z,src='TREE'); R[z['n']]=w                 # второй рукав: оборот вокруг оси Qs
    return T,R
def pts(r,N=6000):
    if r['kind']=='ellipse':
        t=np.arange(N)*2*np.pi/N; return v(r['C'])+r['p']*np.cos(t)[:,None]*v(r['u'])+r['q']*np.sin(t)[:,None]*v(r['W'])
    s=.55; d=2*np.pi*(1-s)/(3*np.sqrt(3)); m=N//6; o=[]
    for k in range(3):
        f=2*np.pi*k/3; g=f+np.pi/3; e=np.array([np.cos(g),np.sin(g)]); a=f-np.pi/3+np.arange(m)*2*np.pi/3/m
        o.append(d*np.array([np.cos(f),np.sin(f)])+s*np.c_[np.cos(a),np.sin(a)]); o.append(d*np.array([np.cos(f),np.sin(f)])+s*e+np.arange(m)[:,None]/m*np.sqrt(3)*d*np.array([-np.sin(g),np.cos(g)]))
    z=np.vstack(o); return v(r['O'])+z[:,:1]*v(r['ex'])+z[:,1:]*v(r['ey'])
def tube(P,A,T): q=P-A; z=q@T; return np.hypot(np.sqrt(np.maximum((q*q).sum(-1)-z*z,0))-.5,z)-.5
def tor(A,T,m=120):
    e=np.cross(T,[.3,.9,.2]); e/=np.linalg.norm(e); g=np.cross(T,e); a,b=[x.ravel()[:,None] for x in np.meshgrid(2*np.pi*np.arange(m)/m,2*np.pi*np.arange(m)/m)]; r=.5+.5*np.cos(b)
    return A+r*np.cos(a)*e+r*np.sin(a)*g+.5*np.sin(b)*T
def check(T,R,old=()):
    # old: наборы имён, внутри которых пары уже проверены в DS-B04
    N=list(T); A={n:v(T[n]['A']) for n in N}; X={n:v(T[n]['T']) for n in N}; P={n:pts(R[n]) for n in N}; S={n:tor(A[n],X[n]) for n in N}
    new=lambda a,b:not any(a in o and b in o for o in old); q=dict(pairs=0,tt=(9,),rt=(9,),rr=(9,),touch=[])
    for a,b in itertools.combinations(N,2):
        if not new(a,b): continue
        q['pairs']+=1; g=min(tube(S[a],A[b],X[b]).min(),tube(S[b],A[a],X[a]).min()) if np.linalg.norm(A[a]-A[b])<4 else np.linalg.norm(A[a]-A[b])-2
        link=b in R[a]['threads'] or a in R[b]['threads']
        if link: q['touch'].append((a,b,round(float(g),4)))
        else: q['tt']=min(q['tt'],(float(g),a,b))
        for r,t in ((a,b),(b,a)):
            if t not in R[r]['threads']: q['rt']=min(q['rt'],(float(tube(P[r],A[t],X[t]).min()),'K_'+r,t))
        if not set(R[a]['threads'])&set(R[b]['threads']): q['rr']=min(q['rr'],(float(cKDTree(P[a]).query(P[b])[0].min()),'K_'+a,'K_'+b))
    q['cusp']={n:[k for k in N if n in R[k]['threads']] for n in N}
    p={n:n for n in N}; f=lambda x:x if p[x]==x else f(p[x]); E=0
    for n in N:
        for t in R[n]['threads']:
            if t!=n: E+=1; p[f(n)]=f(t)
    c=len({f(n) for n in N}); q['graph']=(len(N),E,c,E-len(N)+c); q['guests']={}
    for g in 'GH':
        if g+'1' in T:
            c=np.mean([A[g+str(i)] for i in range(1,9)],0); mine={g+str(i) for i in range(1,9)}
            d=lambda s:min(min(tube(c[None],A[n],X[n])[0],np.linalg.norm(P[n]-c,axis=1).min()) for n in s)-1
            q['guests'][g]=(c,float(d(mine)),float(d(set(N)-mine)))
    return q
if __name__=='__main__':
    for k in (0,1):
        T,R=build(k); side=lambda s:{n for n in T if n[-1]==s}
        # уже проверенные вместе группы: две ветви TREE с Qs и развилками; хребет TWO с Qs; ягода с мостом и своим концом нити
        two={n for n in T if T[n]['src']=='TWO'}; end={g:{n for n in T if n[0]==g or n=='M'+g}|{a+str(3+2*k-i) for i in (0,1,2)} for a,g in (('A','G'),('B','H'))}
        old=[two,side('a')|{'Qs','A1','A2'},side('b')|{'Qs','B1','B2'},end['G'],end['H']]; q=check(T,R,old)
        print(f"\n=== {'Прямое наложение: рукав 3 звена' if not k else 'Нить удлинена на 2 целых L1: рукав 5 звеньев'} ===")
        print('Qs и Q2, стрелок, компонент, целых циклов:',q['graph'],'; Q2:',len(T)-1,'; колец:',len(R))
        print('Новых пар:',q['pairs']); print('  тор-тор min',q['tt']); print('  кольцо-тор min',q['rt']); print('  кольцо-кольцо min',q['rr']); print('  сцепленные новые пары:',q['touch'])
        h=[sum(len(c)==j for c in q['cusp'].values()) for j in (0,1,2,3,4)]; print('Каспы с 0/1/2/3/4 кольцами:',h)
        for g,(c,m,o) in q['guests'].items(): print(f'Гость в {g}: запас до своего каркаса {m:.5f}R, до остального {o:.3f}R')
        print('Симметрия C2 вокруг оси Qs, невязка центров:',f"{max(min(np.linalg.norm(C2z@v(T[n]['A'])-v(T[m]['A'])) for m in T) for n in T):.0e}")
    for j in (1,3): print(f'Каспы по {j}:',{n:c for n,c in q['cusp'].items() if len(c)==j})
    print('Свободно по одному месту (Qs, нити, ветви):',[n for n,c in q['cusp'].items() if len(c)==2 and n[0] in 'QABUD'])
    if len(sys.argv)>2: json.dump(dict(tori=T,rings=R,cusps=q['cusp'],guests={g:x[0].tolist() for g,x in q['guests'].items()}),open(sys.argv[2],'w'),ensure_ascii=False)
