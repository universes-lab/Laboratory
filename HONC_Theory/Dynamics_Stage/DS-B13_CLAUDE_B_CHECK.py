# DS-B13: минимальная проверка признаков принадлежности. R=1. Пена и границы ячеек не строятся.
# Смятое кольцо - условный свидетель Dot (DS-B09-A1), форма не меняется.
import numpy as np
K=1.578247006584918; ok=[]
def chk(name,cond,val=''): ok.append(bool(cond)); print('OK  ' if cond else 'FAIL',name,val)
def crumple(t):
    r=(1+np.cos(t))/2; p=np.pi/2+K*t
    return np.c_[r*np.cos(p),r*np.sin(p),np.sin(t)/2]
def ring(c,e): return lambda t:np.array(c,float)-np.outer(np.cos(t),e)+np.outer(np.sin(t),[0,0,1.])
def mid(c): return lambda t:np.c_[c[0]+.5*np.cos(t),c[1]+.5*np.sin(t),c[2]+0*t]
def link(A,B,n=2000):
    t=-np.pi+2*np.pi*(np.arange(n)+.5)/n; a=A(t); b=B(t+3e-4)
    da=(np.roll(a,-1,0)-np.roll(a,1,0))/2; db=(np.roll(b,-1,0)-np.roll(b,1,0))/2
    r=a[:,None]-b[None]; d=np.linalg.norm(r,axis=2)
    return (np.einsum('ijk,ijk->ij',r,np.cross(da[:,None],db[None]))/d**3).sum()/4/np.pi, d.min()
O=(0,0,0); X=np.array([1.,0,0]); eq=lambda t:np.c_[np.cos(t),np.sin(t),0*t]
print('1. Число зацепления своего кольца со своим тором')
for nm,c,L in (('Q2 стандартное',ring(X,X),1),('Q2 смятое',crumple,1),('Q1 экваториальное',eq,0),('Q1 меридиональное',ring(O,X),0)):
    v=link(c,mid(O))[0]; chk(nm,abs(abs(v)-L)<1e-3,f'|L|={abs(v):.5f}')
print('2. Направление, читаемое с формы кольца')
t=-np.pi+2*np.pi*np.arange(200000)/200000
def form(c):
    x=c(t); d=np.roll(x,-1,0)-x; w=np.linalg.norm(d,axis=1); m=(x+np.roll(x,-1,0))/2
    A=.5*np.cross(x,d).sum(0); return (m*w[:,None]).sum(0)/w.sum(),A,w.sum()/2/np.pi
for nm,c in (('стандартное',ring(X,X)),('смятое',crumple)):
    g,A,l=form(c); ang=np.degrees(np.arccos(abs(A[2])/np.linalg.norm(A)))
    print(f'     {nm}: длина/2pi={l:.6f} центр длины={g.round(4)} смещение={np.linalg.norm(g):.4f}R угол осей={ang:.2f} град')
    if c is crumple: chk('смещение смятого меньше R и направлено поперёк нити',np.linalg.norm(g)<.2 and abs(g[0])<1e-6)
    else: chk('стандарт: смещение R вдоль нити, оси перпендикулярны',abs(g[0]-1)<1e-6 and abs(ang-90)<1e-6)
print('3. То же смятое кольцо, повёрнутое вокруг оси тора: общие точки с кольцом S, кроме каспа')
T=np.linspace(-np.pi+1e-9,np.pi-1e-9,400001); C=crumple(T)
for phi,side in ((0,'поперёк'),(90,'назад, к S'),(270,'вперёд, к E')):
    f=np.radians(phi); x=C[:,0]*np.cos(f)-C[:,1]*np.sin(f); y=C[:,0]*np.sin(f)+C[:,1]*np.cos(f)
    i=np.where((y[:-1]*y[1:]<0)&(abs(T[:-1])<3.13))[0]; r=abs((x[i]+1)**2+C[i,2]**2-1).min()
    chk(f'поворот {phi}: {side}',r>1e-4,f'мин. невязка с окружностью K_S = {r:.4f}')
print('4. Чужое кольцо в каспе тора Q1')
F=ring(-X,-X)
L,d=link(F,mid(O)); chk('чужое кольцо зацеплено с тором Q1, |L|=1',abs(abs(L)-1)<1e-3)
L,d=link(F,eq); chk('своё экваториальное кольцо Q1 не задето',d>.99,f'мин. расстояние {d:.4f}R')
L,d=link(F,ring(O,np.array([0,1.,0]))); chk('меридиональное кольцо поперёк K_f не задето',d>.4,f'мин. расстояние {d:.4f}R')
p=np.array([-.5,0,3**.5/2]); chk('меридиональное в плоскости K_f: пересечение',abs(np.linalg.norm(p)-1)<1e-12 and abs(np.linalg.norm(p+X)-1)<1e-12,'точки (-0.5,0,+-0.866)R')
print('5. Замкнутая цепочка из 8 Qf (плоский восьмиугольник, шаг 2R)')
n=8; q=1/np.sin(np.pi/n); P=[np.array([q*np.cos(2*np.pi*i/n),q*np.sin(2*np.pi*i/n),0]) for i in range(n)]
M=np.array([[link(ring((P[i]+P[(i+1)%n])/2,(P[(i+1)%n]-P[i])/2),mid(P[j]),900)[0] for j in range(n)] for i in range(n)])
I=np.eye(n); S=np.roll(I,1,1)
chk('каждое кольцо зацеплено ровно с двумя торами',np.abs(np.abs(M)-(I+S)).max()<.01)
chk('знаки двух зацеплений противоположны',np.abs(M-(I-S)).max()<.01)
print(f'ИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
