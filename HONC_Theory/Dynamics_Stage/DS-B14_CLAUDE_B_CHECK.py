# DS-B14: одинаковый F1, разная граница собственного остатка, одинаковые пробы. R=1.
# Начало координат - касп головы в F1 (адрес D), ось x - вперёд, ось всех торов z. E: x=2, C: x=-2.
# Локусы: торы, стандартные и смятое кольца из принятых контролей. Пена не строится.
import numpy as np
K=1.578247006584918; n=6000; t=-np.pi+2*np.pi*(np.arange(n)+.5)/n; ok=[]
def chk(name,c,v=''): ok.append(bool(c)); print('OK  ' if c else 'FAIL',name,v)
def circ(c,e,f=(0,0,1.)): return np.array(c,float)+np.outer(np.cos(t),e)+np.outer(np.sin(t),f)
def crumple(x0):
    r=(1+np.cos(t))/2; p=np.pi/2+K*t; return np.c_[x0+r*np.cos(p),r*np.sin(p),np.sin(t)/2]
X=(1.,0,0); Y=(0,1.,0)
def torus(c,m=240):
    u,v=np.meshgrid(2*np.pi*np.arange(m)/m,2*np.pi*np.arange(m)/m); r=.5+.5*np.cos(v)
    return np.c_[(c[0]+r*np.cos(u)).ravel(),(c[1]+r*np.sin(u)).ravel(),(c[2]+.5*np.sin(v)).ravel()]
def dmin(a,b): return min(np.linalg.norm(a[i:i+300,None]-b[None],axis=2).min() for i in range(0,len(a),300))
def in_tube(ring,c):   # >0: точка кольца внутри тела тора; касп даёт 0
    q=ring-np.array(c); return (.25-(np.hypot(q[:,0],q[:,1])-.5)**2-q[:,2]**2).max()
def crosses(pts,c):    # сфера-оболочка пересечена, если есть точки по обе стороны
    d=np.linalg.norm(pts-np.array(c),axis=1); return d.min()<1-1e-6 and d.max()>1+1e-6
# --- кадры головы H и соседа S
F={'F1':dict(T=[(-2,0,0),(0,0,0)],R=[circ((-1,0,0),X),crumple(0)]),
   'F2':dict(T=[(-2,0,0),(0,0,0)],R=[circ((-1,0,0),X),circ((1,0,0),X)]),
   'F3':dict(T=[(0,0,0),(2,0,0)],R=[circ((1,0,0),X),crumple(2)])}
G=lambda y:dict(T=(1.65,y+1,0),R=circ((1.65,y,0),Y))   # гость Q2: плоскость кольца x=1,65
P={'нет пробы':None,'гость-кольцо внутри':G(1.5),'гость-кольцо рядом':G(2.2),
   'Q1-сфера, край внутри':(2.65,.95,0),'Q1-сфера рядом':(2.65,1.9,0)}
def allowed(fr,p):
    f=F[fr]
    if p is None: return True,''
    if isinstance(p,dict):
        for c in f['T']:
            if np.linalg.norm(np.subtract(c,p['T']))<2: return False,'тор-тор'
            if in_tube(p['R'],c)>1e-6: return False,'кольцо гостя в теле тора'
        for r in f['R']:
            if in_tube(r,p['T'])>1e-6: return False,'кольцо в теле тора гостя'
            if dmin(r[::4],p['R'][::4])<1e-2: return False,'кольцо-кольцо'
        return True,''
    for c in f['T']:
        if crosses(torus(c),p): return False,'тор пересекает сферу'
    for r in f['R']:
        if crosses(r,p): return False,'кольцо пересекает сферу'
    return True,''
# --- три границы одной ёмкости при одних локусах (DS-T11): V(1,6), V(1,7), V0 до x=2
def semi(b): return 1.709/((b-.3)*1.2)
def inV(q,b):
    if b==2.: inside=(q[:,0]>=.5)&(q[:,0]<=2+1e-9)&(q[:,1]**2+q[:,2]**2<=37/36)
    else: inside=(q[:,0]>=.3)&(q[:,0]<=b)&((q[:,1]/semi(b))**2+(q[:,2]/1.2)**2<=1)
    return inside&((q**2).sum(1)>=1)
B=(1.6,1.7,2.)
print('1. Одинаковая ёмкость и передний слой')
rng=np.random.default_rng(1); q=rng.uniform((.2,-1.3,-1.3),(2.1,1.3,1.3),(4000000,3)); box=1.9*2.6*2.6
for b in B: v=inV(q,b).mean()*box; chk(f'V(x<={b}): объём = 4pi/3',abs(v-4*np.pi/3)<.02,f'{v:.3f} R^3 (Монте-Карло)')
print(f'     спорный слой 1,6<x<=1,7: {np.pi*.1*1.2*semi(1.7):.4f} R^3; целая ячейка {4*np.pi/3:.4f} R^3')
print('2. Где стоят пробы относительно границы (доля длины/наличие объёма)')
def sph(c,m=400000):
    u=rng.normal(size=(m,3)); u*=(rng.random(m)**(1/3)/np.linalg.norm(u,axis=1))[:,None]; return u+np.array(c)
pos={}
for k,p in P.items():
    if p is None: continue
    s=p['R'] if isinstance(p,dict) else sph(p); pos[k]=[inV(s,b).any() for b in B[:2]]; print('    ',k,'| касается V(1,6):',pos[k][0],'| V(1,7):',pos[k][1])
chk('обе "внутренние" пробы касаются только спорного слоя',all(pos[k]==[False,True] for k in ('гость-кольцо внутри','Q1-сфера, край внутри')))
chk('обе "рядом" вне обеих границ',all(pos[k]==[False,False] for k in ('гость-кольцо рядом','Q1-сфера рядом')))
print('3. Допуск только по локусам (граница V в правило не входит)')
res={}
for k,p in P.items():
    res[k]=[allowed(f,p) for f in F]; print('    ',k.ljust(24),' '.join(f'{f}:{"да" if a else "НЕТ ("+w+")"}' for f,(a,w) in zip(F,res[k])))
chk('F1 и F2 допустимы при всех пробах',all(r[0][0] and r[1][0] for r in res.values()))
chk('F3: "внутри" запрещены, "рядом" допустимы',[r[2][0] for r in res.values()]==[True,False,True,False,True])
print('4. Целостность при гостевом кольце')
def link(a,b):
    a=a[::4];b=b[2::4];da=(np.roll(a,-1,0)-np.roll(a,1,0))/2;db=(np.roll(b,-1,0)-np.roll(b,1,0))/2
    r=a[:,None]-b[None];return (np.einsum('ijk,ijk->ij',r,np.cross(da[:,None],db[None]))/np.linalg.norm(r,axis=2)**3).sum()/4/np.pi
mid=lambda c:np.array(c)+np.c_[.5*np.cos(t),.5*np.sin(t),0*t]
g=P['гость-кольцо внутри']
for f in ('F1','F2'):
    r=F[f]['R'][1]; a,b,c=link(r,mid((0,0,0))),link(g['R'],mid(g['T'])),link(r,g['R'])
    chk(f'{f}: своё зацепление H, своё гостя, H с гостем',abs(abs(a)-1)<.01 and abs(abs(b)-1)<.01 and abs(c)<.01,f'|L|={abs(a):.3f}, {abs(b):.3f}, {abs(c):.3f}')
print('5. Правило ПК: кольцо разворачивается только в уже собственную область')
fwd=F['F2']['R'][1]; D=(fwd**2).sum(1)<=1+1e-9; out={}
for b in B: out[b]=(~(D|inV(fwd,b))).mean(); print(f'     граница x<={b}: вне собственной области {100*out[b]:.1f}% длины кольца F2')
chk('F2 допустим по ПК только при границе до x=2',out[1.6]>0 and out[1.7]>0 and out[2.]==0)
print('6. Одиночный Q2 и голова нити при одном смятом F1: куда развернётся кольцо (линия адресов)')
KS=circ((-1,0,0),X)
def cont(head,own,rule):
    s=[]
    for nm,sg in (('E',1),('C',-1)):
        free=not(head and np.abs(np.linalg.norm(circ((sg,0,0),X)-np.array((-1,0,0)),axis=1)-1).max()<1e-9)  # совпадение с K_S
        if free and (rule=='локусы' or own==nm): s.append(nm)
    return s or ['стоп']
T={(h,o,r):cont(h,o,r) for h in (0,1) for o in 'EC' for r in ('локусы','ПК')}
for h in (0,1):
    for o in 'EC': print('    ','голова  ' if h else 'одиночка','остаток к',o,'| по локусам:',T[h,o,'локусы'],'| по ПК:',T[h,o,'ПК'])
chk('по локусам сторона остатка ничего не меняет',all(T[h,'E','локусы']==T[h,'C','локусы'] for h in (0,1)))
chk('по ПК меняет в обеих камерах',all(T[h,'E','ПК']!=T[h,'C','ПК'] for h in (0,1)))
print(f'ИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
