# DS-B21: проверка DS-C33 вторым физиком и данные для стенда. Узел не вычисляется заново: латчеры, сайты и пути берутся из DS-C33 и DS-C32 без изменений. R = 1.
# Запуск: python -I DS-B21_CLAUDE_B_BUILD.py <Third_Floor_Stage> <выход.json>      (numpy, scipy). Программы Claude_A и Dot не импортируются; геометрические функции - из моего DS-B20.
import sys, os, re, json, hashlib, itertools, numpy as np
from scipy.spatial import HalfspaceIntersection, cKDTree
D, OUT = sys.argv[1:3]; rd = lambda n: open(os.path.join(D,n),'rb').read(); raw = rd('DS-C33_CLAUDE_A_COORDS.json'); J = json.loads(raw); O = json.loads(rd('DS-C32_CLAUDE_A_COORDS.json')); dot = rd('DS-C33_DOT_CHECK_OUTPUT.txt').decode()
v = lambda x: np.array(x,float); ok = []
def say(n, c, t=''): ok.append(bool(c)); print(('OK   ' if c else 'FAIL ')+n+(': '+t if t else ''))
def info(t): print('ИНФО '+t)
def ring(r, N):
    if r['kind'] == 'ellipse': t = np.arange(N)*2*np.pi/N; return v(r['C'])+r['p']*np.cos(t)[:,None]*v(r['u'])+r['q']*np.sin(t)[:,None]*v(r['W'])
    S = .55; G = 2*np.pi*(1-S)/(3*np.sqrt(3)); m = N//6; t = np.arange(m)/m; z = []
    for k in range(3):
        f = 2*np.pi*k/3; g = f+np.pi/3; a = f-np.pi/3+t*2*np.pi/3; e = G*v([np.cos(f),np.sin(f)]); z += [e+S*np.c_[np.cos(a),np.sin(a)], e+S*v([np.cos(g),np.sin(g)])+t[:,None]*np.sqrt(3)*G*v([-np.sin(g),np.cos(g)])]
    z = np.vstack(z); return v(r['O'])+z[:,:1]*v(r['ex'])+z[:,1:]*v(r['ey'])
N = 7200; names = list(J['tori']); A = v([J['tori'][k]['A'] for k in names]); T = v([J['tori'][k]['T'] for k in names]); T /= np.linalg.norm(T,axis=1)[:,None]; RP = {k:ring(J['rings'][k],N) for k in names}; ge = v(list(J['guests'].values())); gn = list(J['guests']); seg = {k:np.linalg.norm(np.roll(p,-1,0)-p,axis=1) for k,p in RP.items()}; EPS = max(s.max() for s in seg.values())*.5000001; new = names[80:]; NT = len(names)
# --- 1. детали
print('1. Детали'); say('80 торов, колец, списков каспов DS-C32 и два гостя не изменены', NT == 86 and names[:80] == list(O['tori']) and all(J['tori'][k] == O['tori'][k] and J['rings'][k] == O['rings'][k] for k in O['tori']) and J['guests'] == O['guests'] and all(set(J['cusps'][k])-set(new) == set(O['cusps'][k]) for k in O['cusps']), 'новые: '+', '.join(new)); say('86 колец длиной 2πR', max(abs(s.sum()-2*np.pi) for s in seg.values()) < 2e-6)
got = {n:sorted(k for k,p in RP.items() if np.linalg.norm(p-A[i],axis=1).min() < EPS+1e-9) for i,n in enumerate(names)}; cnt = [sum(len(x) == q for x in got.values()) for q in (1,2,3,4)]; say('кольца в каспах по геометрии совпали со списком, четвёртого нет', all(got[n] == sorted(J['cusps'][n]) for n in names) and cnt == [9,59,18,0], f'1/2/3/4 кольца: {cnt}; S1, S2, P1, P2, E1: {[len(got[k]) for k in ("S1","S2","P1","P2","E1")]}')
def dtor(P, i): q = P-A[i]; z = q@T[i]; return np.hypot(np.sqrt(np.maximum((q*q).sum(1)-z*z,0))-.5,z)-.5
def core(i, m=3600): e = np.cross(T[i],[.3,.9,.2]); e /= np.linalg.norm(e); g = np.cross(T[i],e); t = np.arange(m)*2*np.pi/m; return A[i]+.5*np.cos(t)[:,None]*e+.5*np.sin(t)[:,None]*g
tt, kt, kk, kc = [], [], [], []
for a in range(80,NT):
    na = names[a]; ca = core(a)
    for b in range(NT):
        nb = names[b]
        if nb not in J['rings'][na]['threads']: kt.append((float(dtor(RP[na],b).min()),'K_'+na,'T_'+nb))
        if b < 80 and na not in J['rings'][nb]['threads']: kt.append((float(dtor(RP[nb],a).min()),'K_'+nb,'T_'+na))
        if b == a or 80 <= b < a: continue
        tt.append((float(dtor(ca,b).min()-.5),na,nb)); P, Q = RP[na], RP[nb]; com = set(J['rings'][na]['threads'])&set(J['rings'][nb]['threads'])
        if com: c = A[names.index(com.pop())]; P = P[np.linalg.norm(P-c,axis=1) > .1]; kc.append((float(cKDTree(Q).query(P)[0].min()),'K_'+na,'K_'+nb))   # кольца одного каспа сходятся в нём по построению; здесь - вне 0,1R от него
        else: kk.append((float(cKDTree(Q).query(P)[0].min()),'K_'+na,'K_'+nb))
for x in (tt,kt,kk,kc): x.sort()
touch = [x for x in tt if abs(x[0]) < 1e-5]; linked = lambda x: any({x[1],x[2]} <= set(r['threads']) for r in J['rings'].values()); rest = [x for x in tt if x not in touch]; un = [x for x in rest if not linked(x)]
say('новые торы никуда не проникают', tt[0][0] > -1e-9 and {frozenset(x[1:]) for x in touch} == {frozenset(x) for x in (('S2','W1'),('W1','W2'),('W2','W3'),('W3','W4'),('W4','W5'))}, f'касаний пять: {", ".join(x[1]+"|"+x[2] for x in touch)}; у моста зазор {rest[0][0]:.4f}R; без общего кольца не ближе {un[0][0]:.3f}R ({un[0][1]}–{un[0][2]})')
say('новые кольца не задевают чужих торов, прежние кольца — новых торов', kt[0][0] > EPS, f'не ближе {kt[0][0]:.3f}R ({kt[0][1]}–{kt[0][2]})'); say('новые кольца не задевают колец', kk[0][0]-2*EPS > 0 and kc[0][0]-2*EPS > 0, f'без общего каспа не ближе {kk[0][0]:.3f}R ({kk[0][1]}–{kk[0][2]}); {len(kc)} пар с общим каспом сходятся только в нём')
# --- 2. свободный радиус
class Free:
    def __init__(s, n): s.m = n; s.tree = cKDTree(np.vstack([RP[k] for k in names[:n]]))
    def __call__(s, P):                          # нижняя оценка: для колец вычтена половина шага выборки
        t = np.stack([dtor(P,i) for i in range(s.m)],1); r, i = s.tree.query(P); r = r-EPS; g = np.linalg.norm(P[:,None]-ge,axis=2)-1; m = np.c_[t.min(1),r,g.min(1)]; k = m.argmin(1); return m.min(1), ['T_'+names[t[a].argmin()] if k[a] == 0 else 'K_'+names[i[a]//N] if k[a] == 1 else 'гость '+gn[g[a].argmin()] for a in range(len(P))]
free = {80:Free(80),86:Free(86)}
def walk(p, h=.004): return np.vstack([p[:1]]+[a+(b-a)*np.linspace(0,1,int(np.ceil(np.linalg.norm(b-a)/h))+1)[1:,None] for a,b in zip(p,p[1:])])
arc = lambda P: np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
def bound(f, p): P = walk(v(p)); d, w = f(P); m = int(d.argmin()); S = arc(P); return dict(length=float(S[-1]), low=float(d[m]-.002), s=float(S[m]), d=float(d[m]), who=w[m])
# --- 3. пены
class Foam:
    def __init__(s, F, n):
        Z = v(F['sites']); s.n, s.m, s.occ, s.L, s.P = len(Z), n, F['occupied'], F['box_side'], F['pore_cells']; s.s, s.w = Z[:,:3], Z[:,3]; s.sh = v(sorted(itertools.product((-1,0,1),repeat=3),key=lambda x:(x != (0,0,0),x)))*s.L; s.im = (s.s[None]+s.sh[:,None]).reshape(-1,3); s.iw = np.tile(s.w,27); s.C = [s.cell(i) for i in range(s.n)]
    def cell(s, i):
        d = s.im-s.s[i]; l = np.linalg.norm(d,axis=1); k = np.where((l > 1e-9) & (l < 6.2))[0]; U = d[k]/l[k,None]; h = (l[k]**2+s.w[i]-s.iw[k])/(2*l[k]); V = []
        for p in HalfspaceIntersection(np.c_[U,-h],np.zeros(3)).intersections:
            if not any(np.linalg.norm(p-q) < 1e-7 for q in V): V.append(p)
        V = v(V); X = []; vol = 0
        for a in range(len(k)):
            on = np.where(abs(V@U[a]-h[a]) < 1e-7)[0]
            if len(on) < 3: continue
            q = V[on]-V[on].mean(0); e = np.cross(U[a],[.31,.52,.79]); e /= np.linalg.norm(e); on = on[np.argsort(np.arctan2(q@np.cross(U[a],e),q@e))]; p = V[on]; ar = np.cross(p,np.roll(p,-1,0)).sum(0)@U[a]/2
            if ar > 1e-9: X.append(dict(id=int(k[a]%s.n),shift=int(k[a]//s.n),f=on.tolist(),area=float(ar),U=U[a],h=float(h[a]))); vol += ar*h[a]/3
        W = V+s.s[i]; viol = ((V**2).sum(1)-s.w[i]-(((W[:,None]-s.im[None])**2).sum(2)-s.iw).min(1)).max(); return dict(V=W,X=X,vol=vol,viol=float(viol))
    def sep(s, i, shift=0):                      # гарантированный запас выпуклой ячейки до всех латчеров и гостей: отделяющая плоскость - плоскость грани
        X = s.C[i]['X']; U = v([f['U'] for f in X]); h = v([f['h'] for f in X]); c = s.s[i]+s.sh[shift]; t = ((A[:s.m]-c)@U.T-h-.5-.5*np.sqrt(np.maximum(0,1-(T[:s.m]@U.T)**2))).max(1); r = min((float(((RP[k]-c)@U.T-h).max(1).min()-EPS),'K_'+k) for k in names[:s.m]); g = float(((ge-c)@U.T-h-1).max(1).min()); return min((float(t.min()),'T_'+names[t.argmin()]),r,(g,'гость'))
    def groups(s, i):
        X = s.C[i]['X']; todo = [a for a,f in enumerate(X) if f['id'] >= len(s.occ)]; out = []
        while todo:
            g = [todo.pop(0)]
            for a in g:
                for b in todo[:]:
                    if len(set(X[a]['f'])&set(X[b]['f'])) > 1: g.append(b); todo.remove(b)
            out.append(g)
        return out
    def belt(s, i, con):
        X = s.C[i]['X']; F = [next((set(f['f']) for f in X if f['id'] == s.occ.index(n)),set()) if n in s.occ else set() for n in con]; return [len(a&b) > 1 for a,b in zip(F,F[1:]+F[:1])]
    def off(s, i, P): X = s.C[i]['X']; return ((P-s.s[i])@v([f['U'] for f in X]).T-v([f['h'] for f in X]))
nm4 = ['пора 1','средняя ячейка','пора 2','третья ячейка']; out = {}; FO = {}; want = dict(A=[2,2,2,1],B=[2,2,2,1],C=[2,3,2,2])
for key, src, fld, n, title in (('A',O,'foam',80,'2. A: канал DS-C32, боковой выход в ячейку 77'),('B',J,'foam_control',80,'3. B: центр третьего плеча тот же, новой арки нет'),('C',J,'foam',86,'4. C: узел с новой аркой')):
    print(title); F = FO[key] = Foam(src[fld],n); vol = v([c['vol'] for c in F.C]); no = len(F.occ); q = F.P; ids = [q[0],q[2],q[1],q[3] if len(q) > 3 else 77]
    say('256 ячеек равного объёма, вершины проверены против 27×256 сайтов', np.ptp(vol) < 1e-7 and abs(vol.sum()-F.L**3) < 1e-6 and max(c['viol'] for c in F.C) < 1e-7 and max(np.linalg.norm(F.s[i]-J['tori'][k]['A']) for i,k in enumerate(F.occ)) < 1e-12, f'{vol.min():.8f}..{vol.max():.8f}R³; занятых {no}, все на своих каспах')
    belted = sorted(i for i in range(no,F.n) if len(F.groups(i)) > 1); say('по два окна и больше имеют только ожидаемые ячейки', belted == sorted(i for i,w in zip(ids,want[key]) if w > 1), f'{belted} из {F.n-no} без адреса'); cells = []
    for i, nm, w in zip(ids,nm4,want[key]):
        X = F.C[i]['X']; G = F.groups(i); sp = F.sep(i); S = sum(f['area'] for f in X); W = []
        for g in G:
            E = {}
            for x in g:
                f = X[x]['f']
                for p,r in zip(f,f[1:]+f[:1]): E[frozenset((p,r))] = E.get(frozenset((p,r)),0)+1
            W.append(dict(faces=g,area=sum(X[x]['area'] for x in g),ids=sorted(X[x]['id'] for x in g),arms=[a for a,z in enumerate(ids) if z != i and any(X[x]['id'] == z and X[x]['shift'] == 0 for x in g)],loop=[sorted(e) for e,k in E.items() if k == 1]))
        o = sum(f['area'] for f in X if f['id'] < no)/S; say(f'{nm} {i}: пуста, окон {w}', sp[0] > 0 and len(W) == w, f'граней {len(X)}, запас {sp[0]:.5f}R у {sp[1]}; окна '+'; '.join(f'{x["area"]:.3f}R² {x["ids"]}' for x in W)+f'; занято {100*o:.0f}% поверхности')
        cells.append(dict(id=i,name=nm,site=F.s[i].tolist(),sep=sp[0],who=sp[1],occ=o,windows=W,faces=[dict(id=f['id'],shift=f['shift'],f=f['f'],area=f['area'],name=F.occ[f['id']] if f['id'] < no else None) for f in X]))
    node = cells[1]; common = []
    for a in (0,2,3): x = [k for k,f in enumerate(node['faces']) if f['id'] == ids[a] and f['shift'] == 0]; y = [f for f in cells[a]['faces'] if f['id'] == ids[1]]; assert len(x) == 1 and len(y) == 1 and abs(y[0]['area']-node['faces'][x[0]]['area']) < 1e-9; common.append(dict(arm=a,face=x[0],area=y[0]['area']))
    ar = [sorted(w['arms']) for w in node['windows']]; say({'A':'пора 2 и ячейка 77 выходят в одно окно','B':'пора 2 и третья ячейка выходят в одно окно','C':'в каждом из трёх окон ровно одно плечо'}[key], sorted(ar) == ([[0],[2],[3]] if key == 'C' else [[0],[2,3]]), 'общие грани с порой 1, порой 2 и третьей ячейкой: '+', '.join(f'{c["area"]:.6f}' for c in common)+'R²')
    if key == 'C': say('окна C и B совпали с контролем Dot', all(str(w['ids']) in dot for c in cells for w in c['windows']) and all(str(w['ids']) in dot for c in out['B']['cells'] for w in c['windows']), 'состав ячеек за каждым окном')
    third = v(O['exits'][2]['path'] if key == 'A' else J['branch']); tb = bound(free[n],third); say('шар R проходит в третью сторону наружу', tb['low'] > 1, f'не меньше {tb["low"]:.4f}R, ближе всего {tb["who"]}')
    nb = sorted({(f['id'],f['shift']) for c in cells for f in c['faces'] if f['id'] >= no and f['id'] not in ids}); near = []
    if key == 'C': near = [dict(id=i,shift=s,sep=F.sep(i,s)[0]) for i,s in nb]; lo = min(near,key=lambda x:x['sep']); say('16 соседних ячеек за окнами действительно пусты', len(near) == 16 and lo['sep'] > 0, f'наименьший запас {lo["sep"]:.5f}R, ячейка {lo["id"]}')
    c0 = v(src[fld]['box_center']); pts = []
    for i,k in enumerate(names[:n]):
        if k in F.occ: continue
        e = np.cross(T[i],[.3,.9,.2]); e /= np.linalg.norm(e); g = np.cross(T[i],e); x, y = [z.ravel()[:,None] for z in np.meshgrid(*[2*np.pi*np.arange(48)/48]*2)]; r = .5+.5*np.cos(y); pts += [A[i]+r*np.cos(x)*e+r*np.sin(x)*g+.5*np.sin(y)*T[i],RP[k][::20]]
    P = np.vstack(pts); P = P[(abs(P-c0) <= F.L/2).all(1)]; hit = np.concatenate([(((x[:,None]-F.im[None])**2).sum(2)-F.iw).argmin(1)%F.n for x in np.array_split(P,max(1,len(P)//3000))]); busy = sorted({int(x) for x in hit if x >= no}); say('рукава и G8 не заходят в четыре ячейки'+(' и в 16 соседних' if near else ''), not set(busy)&(set(ids)|{x['id'] for x in near})); info(f'из {F.n-no} ячеек без адреса не меньше {len(busy)} пересечены остальными деталями: «без адреса» не значит «пусто»')
    keep = sorted(set(range(no))|set(ids)|{x['id'] for x in near}); out[key] = dict(n=n,occupied=F.occ,ids=ids,cells=cells,common=common,third=dict(path=third.tolist(),**tb),near=near,busy=len(busy),empty=F.n-no,geo={str(i):dict(v=F.C[i]['V'].round(6).tolist(),f=[f['f'] for f in F.C[i]['X']]) for i in keep})
# --- 5. маршруты в C
print('5. Маршруты'); F = FO['C']; ids = out['C']['ids']; way = v(J['way']); node = F.s[ids[1]]; fr = free[86]; solid = np.vstack([A,ge])
q = min(((np.linalg.norm(a+(b-a)*t-node),k,t) for k,(a,b) in enumerate(zip(way,way[1:])) for t in [float(np.clip((node-a)@(b-a)/((b-a)@(b-a)),0,1))])); hub = way[q[1]]+q[2]*(way[q[1]+1]-way[q[1]]); w = bound(fr,way); say('прежний проход DS-C32 сохранён', (J['way'] == O['way']) and abs(w['low']-1.0928636) < 2e-4, f'{w["length"]:.4f}R, не меньше {w["low"]:.4f}R (Dot 1.0929)'); info(f'центр узла лежит в {q[0]:.3f}R от этой ломаной; короткий отрезок между ними добавлен к маршрутам 1 и 2 и проверен вместе с ними')
ex = [v(z['path']) for z in J['exits']]; assert np.allclose(ex[2],J['branch']); base = [(0,'к поре 1 и наружу','arm',np.vstack([node,hub,way[:q[1]+1][::-1],ex[0][1:]])),(2,'к поре 2 и наружу','arm',np.vstack([node,hub,way[q[1]+1:],ex[4][1:]])),(3,'в третье плечо и наружу','arm',ex[2]),(0,'между порой 1 и контуром V','side',ex[1]),(2,'между новой аркой и порой 2','side',ex[3])]; routes = []
for arm, nm, kind, p in base:
    u = p[-1]-p[-2]; u /= np.linalg.norm(u); need = max(0,float(((solid-p[-1])@u).max())+4); path = np.vstack([p,p[-1]+need*u]); W = bound(fr,path); P = walk(path); S = arc(P); d, _ = fr(P); i = ids[arm]; inA, inN = F.off(i,P).max(1) <= 1e-9, F.off(ids[1],P).max(1) <= 1e-9; r = dict(arm=arm,name=nm,kind=kind,path=path.tolist(),jsonEnd=float(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()),**W)
    last = int(np.where(inA)[0].max()); f = F.C[i]['X'][int(F.off(i,P[last+1:last+2])[0].argmax())]; r['exit'] = dict(s=float(S[last]),id=f['id'],face=[k for k,x in enumerate(F.C[i]['X']) if x is f][0]); r['far'] = -float(((solid-path[-1])@u).max())
    if kind == 'arm': k = int(np.where(inA)[0].min()); r['face'] = dict(s=float(S[k]),d=float(d[k])); r['pore'] = float(S[np.linalg.norm(P-F.s[i],axis=1).argmin()]); chain = bool((inA|inN)[:last+1].all() and inN[:k-1].all() and inA[k:last+1].all()) and f['id'] not in ids
    else: chain = bool(inA[:last+1].all()) and f['id'] not in ids
    r['profile'] = [[round(float(s),3),round(float(min(x,2.6)),3)] for s,x in zip(S[::20],d[::20])]
    say(('плечо: ' if kind == 'arm' else 'боковой выход: ')+nm, W['low'] > 1 and chain and r['far'] > 3.999, f'не меньше {W["low"]:.4f}R, ближе всего {W["who"]}'+(f'; через общую грань на {r["face"]["s"]:.2f}R, там {r["face"]["d"]:.2f}R' if kind == 'arm' else '')+f'; из ячейки {i} выходит в {f["id"]}; длина {W["length"]:.2f}R'); routes.append(r)
cw = [next(w for w in out['C']['cells'][r['arm']]['windows'] if r['exit']['id'] in w['ids']) for r in routes]
say('пять маршрутов выходят через разные грани', len({(r['arm'],r['exit']['id']) for r in routes}) == 5, str([(ids[r['arm']],r['exit']['id']) for r in routes])); say('концы плеч лежат в дальних окнах, боковые выходы - в тех же окнах пор, что и узел', [1 in w['arms'] for w in cw] == [False,False,False,True,True])
# --- 6. сцепление: маршрут «выйти одним плечом, вернуться другим» против трёх контуров
def link(P, Q):                                  # число зацеплений двух замкнутых ломаных: сумма телесных углов пар отрезков
    n = 0.
    for a,b in zip(P,np.roll(P,-1,0)):
        for c,d in zip(Q,np.roll(Q,-1,0)):
            r = [a-c,a-d,b-d,b-c]; m = [np.cross(r[k],r[(k+1)%4]) for k in range(4)]; L = [np.linalg.norm(x) for x in m]
            if min(L) < 1e-12: continue
            m = [x/l for x,l in zip(m,L)]; n += sum(np.arcsin(np.clip(m[k]@m[(k+1)%4],-1,1)) for k in range(4))*np.sign(np.cross(d-c,b-a)@(a-c))
    return n/(4*np.pi)
print('6. Топология и направления'); con = [v([J['tori'][n]['A'] for n in J['contours'][k]]) for k in ('к поре 1','к поре 2','к третьему плечу')]; arms = [v(r['path']) for r in routes[:3]]; tab = []
for i,j in ((0,1),(0,2),(1,2)):
    a, b = arms[i], arms[j]; ua, ub = [(x[-1]-x[-2])/np.linalg.norm(x[-1]-x[-2]) for x in (a,b)]; fa, fb = a[-1]+60*ua, b[-1]+60*ub; m = fa/np.linalg.norm(fa)+fb/np.linalg.norm(fb); mid = m/np.linalg.norm(m)*90; loop = np.vstack([a,fa,mid,fb,b[::-1][:-1]]); tab.append([link(loop,c) for c in con])
tab = v(tab); say('маршрут через два плеча сцеплен с их контурами и не сцеплен с третьим', np.abs(np.abs(tab)-v([[1,1,0],[1,0,1],[0,1,1]])).max() < 1e-6, str(np.abs(tab).round(6).tolist()))
s = [F.s[i] for i in ids]; U = v([x-s[1] for x in (s[0],s[2],s[3])]); R3 = np.linalg.norm(U,axis=1); U /= R3[:,None]; nrm = np.cross(U[0],U[1]); nrm /= np.linalg.norm(nrm); nrm *= np.sign(nrm@U[2]); tilt = float(np.degrees(np.arcsin(U[2]@nrm))); ang = [float(np.degrees(np.arccos(U[a]@U[b]))) for a,b in ((0,1),(0,2),(1,2))]; dd = float(re.search(r'prior plane degrees ([\d.]+)',dot)[1]); say('третье плечо не лежит в плоскости двух прежних', abs(tilt-dd) < 1e-6 and abs(abs(np.linalg.det(U))-.402285) < 1e-5, f'{tilt:.5f}° (Dot {dd:.5f}°), центр плеча в {R3[2]*(U[2]@nrm):.3f}R от плоскости; углы между плечами {ang[0]:.1f}, {ang[1]:.1f}, {ang[2]:.1f}°, сумма {sum(ang):.1f}°')
json.dump(dict(sha=hashlib.sha256(raw).hexdigest(),source={k:J[k] for k in ('tori','rings','cusps','guests','parts','way','branch','exits','contours')},new=new,box=dict(side=F.L,volume=J['foam']['cell_volume']),shifts=(F.sh/F.L).round().astype(int).tolist(),modes=out,routes=routes,plane=dict(n=nrm.tolist(),tilt=tilt,angles=ang,off=float(R3[2]*(U[2]@nrm)))),open(OUT,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(f'ИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
