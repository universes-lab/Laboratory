# DS-B19: данные для просмотра двух пор DS-C31. Архитектура не вычисляется: координаты, сайты и пути берутся из DS-C31 без изменений.
# Запуск: python DS-B19_CLAUDE_B_BUILD.py <Third_Floor_Stage> <выход.json>      (numpy, scipy)
import sys, os, re, json, hashlib, itertools, numpy as np
from scipy.spatial import HalfspaceIntersection, ConvexHull, cKDTree
D, OUT = sys.argv[1:3]; raw = open(os.path.join(D,'DS-C31_CLAUDE_A_COORDS.json'),'rb').read(); J = json.loads(raw); esc = open(os.path.join(D,'DS-C31_DOT_ESCAPE_OUTPUT.txt'),encoding='utf-8').read()
v = lambda x: np.array(x,float); ok = []
def say(n, c, t=''): ok.append(bool(c)); print(('OK   ' if c else 'FAIL ')+n+(': '+t if t else ''))
def ring(r, N):
    if r['kind'] == 'ellipse': t = np.arange(N)*2*np.pi/N; return v(r['C'])+r['p']*np.cos(t)[:,None]*v(r['u'])+r['q']*np.sin(t)[:,None]*v(r['W'])
    S = .55; G = 2*np.pi*(1-S)/(3*np.sqrt(3)); m = N//6; t = np.arange(m)/m; z = []
    for k in range(3):
        f = 2*np.pi*k/3; g = f+np.pi/3; a = f-np.pi/3+t*2*np.pi/3; e = G*v([np.cos(f),np.sin(f)]); z += [e+S*np.c_[np.cos(a),np.sin(a)], e+S*v([np.cos(g),np.sin(g)])+t[:,None]*np.sqrt(3)*G*v([-np.sin(g),np.cos(g)])]
    z = np.vstack(z); return v(r['O'])+z[:,:1]*v(r['ex'])+z[:,1:]*v(r['ey'])
class Free:                                      # расстояние от точки до ближайшего тора, кольца или гостя; для колец вычтена половина шага выборки
    def __init__(s, tori, rings, guests, N=7200):
        s.n = list(tori); s.A = v([tori[k]['A'] for k in s.n]); s.T = v([tori[k]['T'] for k in s.n]); s.T /= np.linalg.norm(s.T,axis=1)[:,None]; P = [ring(rings[k],N) for k in s.n]; s.e = max(np.linalg.norm(np.roll(p,-1,0)-p,axis=1).max() for p in P)*.5000001; s.tree = cKDTree(np.vstack(P)); s.N = N; s.g = v(list(guests.values())) if guests else None; s.gn = list(guests or {})
    def __call__(s, P, who=False):
        q = P[:,None]-s.A; z = np.einsum('ijk,jk->ij',q,s.T); t = np.hypot(np.sqrt(np.maximum((q*q).sum(2)-z*z,0))-.5,z)-.5; r, i = s.tree.query(P); r = r-s.e; g = np.linalg.norm(P[:,None]-s.g,axis=2)-1 if s.g is not None else np.full((len(P),1),9e9); m = np.c_[t.min(1),r,g.min(1)]; d = m.min(1)
        if not who: return d
        k = m.argmin(1); return d, ['T_'+s.n[t[a].argmin()] if k[a] == 0 else 'K_'+s.n[i[a]//s.N] if k[a] == 1 else 'гость '+s.gn[g[a].argmin()] for a in range(len(P))]
def walk(path, h=.004): return np.vstack([a+(b-a)*np.linspace(0,1,int(np.ceil(np.linalg.norm(b-a)/h))+1)[:,None] for a,b in zip(path,path[1:])])
def along(path, P):                              # доля длины ломаной для точек walk
    s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return s
# --- 1. ячейки
F = J['foam']; Z = v(F['sites']); s, w = Z[:,:3], Z[:,3]; L = F['box_side']; occ = F['occupied']; n = len(s); sh = v(sorted(itertools.product((-1,0,1),repeat=3),key=lambda x:(x != (0,0,0),x)))*L; im = (s[None]+sh[:,None]).reshape(-1,3); iw = np.tile(w,27)
def cell(i):
    d = im-s[i]; l = np.linalg.norm(d,axis=1); k = np.where((l > 1e-9) & (l < 6.2))[0]; U = d[k]/l[k,None]; h = (l[k]**2+w[i]-iw[k])/(2*l[k]); V = []
    for p in HalfspaceIntersection(np.c_[U,-h],np.zeros(3)).intersections:
        if not any(np.linalg.norm(p-q) < 1e-8 for q in V): V.append(p)
    V = v(V); X = []; vol = 0
    for a in range(len(k)):
        on = np.where(abs(V@U[a]-h[a]) < 1e-8)[0]
        if len(on) < 3: continue
        q = V[on]-V[on].mean(0); e = np.cross(U[a],[.31,.52,.79]); e /= np.linalg.norm(e); on = on[np.argsort(np.arctan2(q@np.cross(U[a],e),q@e))]; p = V[on]; ar = np.cross(p,np.roll(p,-1,0)).sum(0)@U[a]/2
        if ar > 1e-9: X.append((int(k[a]),on.tolist(),float(ar),U[a],float(h[a]))); vol += ar*h[a]/3
    dd = ((V+s[i])[:,None]-im[None])**2; viol = float(((((V+s[i])-s[i])**2).sum(1)-w[i]-(dd.sum(2)-iw).min(1)).max()); return V+s[i], X, vol, viol
C = [cell(i) for i in range(n)]; vol = v([c[2] for c in C]); say('256 ячеек равного объёма заполняют период', np.ptp(vol) < 1e-8 and abs(vol.sum()-L**3) < 1e-6, f'{vol.min():.9f}..{vol.max():.9f}R^3'); say('каждая вершина проверена против всех 27x256 сайтов', max(c[3] for c in C) < 1e-7, f'наибольшее нарушение {max(c[3] for c in C):.0e}R^2')
names = list(J['tori']); A = v([J['tori'][k]['A'] for k in names]); T = v([J['tori'][k]['T'] for k in names]); T /= np.linalg.norm(T,axis=1)[:,None]; RP = {k:ring(J['rings'][k],7200) for k in names}; ge = v(list(J['guests'].values()))
say('21 занятый сайт стоит на каспе своего латчера', len(occ) == 21 and max(np.linalg.norm(s[i]-J['tori'][k]['A']) for i,k in enumerate(occ)) < 1e-12)
def inside(i, shift):                            # запас ячейки до всех 75 торов, колец и двух гостей: >0 - ячейка от них отделена
    U = v([f[3] for f in C[i][1]]); h = v([f[4] for f in C[i][1]]); c = s[i]+shift; t = ((A-c)@U.T-h-.5-.5*np.sqrt(np.maximum(0,1-(T@U.T)**2))).max(1); r = min((((p-c)@U.T-h).max(1).min(),k) for k,p in RP.items()); g = ((ge-c)@U.T-h-1).max(1).min(); return float(t.min()), names[t.argmin()], float(r[0]), r[1], float(g)
# --- 2. поры, окна, соседи
free = Free(J['tori'],J['rings'],J['guests']); rays = {(int(a),int(b)):v([float(x) for x in e.split()]) for a,b,e in re.findall(r'^(\d) (\d) ray direction \[[^\]]*\] endpoint \[([^\]]*)\]',esc,re.M)}; say('четыре луча Dot прочитаны из DS-C31_DOT_ESCAPE_OUTPUT.txt', len(rays) == 4); dot = {(1,1):(139,1.1059503260280126),(1,2):(117,1.1076454631302604),(2,1):(175,1.1076125792143803),(2,2):(93,1.0356569898467225)}
pores = []; ids = []
for k, (i, z) in enumerate(zip(F['pore_cells'],J['pores']),1):
    V, X, _, _ = C[i]; faces = [dict(id=f[0]%n, shift=int(f[0]//n), f=f[1], area=round(f[2],4), name=occ[f[0]%n] if f[0]%n < 21 else None) for f in X]; emp = [a for a,f in enumerate(faces) if f['name'] is None]; ids.append({f['id'] for f in faces}); grp = {}
    for a in emp:                                # окна - связные группы граней с пустыми ячейками (общее ребро)
        for b in emp:
            if b < a and len(set(faces[a]['f'])&set(faces[b]['f'])) >= 2: grp.setdefault(a,set()).add(b); grp.setdefault(b,set()).add(a)
    seen, W = set(), []
    for a in emp:
        if a in seen: continue
        st, g = [a], []
        while st:
            x = st.pop()
            if x in seen: continue
            seen.add(x); g.append(x); st += list(grp.get(x,()))
        W.append(g)
    t = inside(i,0); say(f'пора {k}: 15 граней, два отдельных окна', len(faces) == 15 and len(W) == 2, f'занятых соседей {15-len(emp)}, окна по {len(W[0])} и {len(W[1])} граней, площадь {sum(faces[a]["area"] for a in W[0]):.2f} и {sum(faces[a]["area"] for a in W[1]):.2f}R^2'); say(f'пора {k}: ни одного тора, кольца и гостя внутри', min(t[0],t[2],t[4]) > 0, f'запас до торов {t[0]:.5f}R (T_{t[1]}), до колец {t[2]:.5f}R (K_{t[3]})')
    ways = []
    for q, wo in enumerate(z['ways_out'],1):
        path = v(wo+[rays[k,q]]); P = walk(path); d, who = free(P,True); low = float(d.min()-.002); S = along(path,P); m = int(d.argmin()); U = v([f[3] for f in X]); h = v([f[4] for f in X]); out = np.where(((P-s[i])@U.T-h).max(1) > 0)[0][0]; e = int(((P[out]-s[i])@U.T-h).argmax()); u = path[-1]-path[-2]; u /= np.linalg.norm(u); far = float(((np.vstack([A,ge])-path[-1])@u).max()); wi = [a for a,g in enumerate(W) if e in g][0]
        knot = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        ways.append(dict(path=path.tolist(), dotFrom=len(wo)-1, length=float(S[-1]), low=low, min=dict(s=float(S[m]),d=float(d[m]),who=who[m]), exit=dict(s=float(S[out]),face=e,cell=faces[e]['id'],window=wi), endJson=float(knot[len(wo)-1])))
        say(f'пора {k}, проход {q}: шар R выходит за всю сборку', low > 1 and abs(low-dot[k,q][1]) < 2e-4 and faces[e]['id'] == dot[k,q][0] and far <= -3.999, f'нижняя оценка {low:.4f}R у {who[m]} (Dot {dot[k,q][1]:.4f}), первая грань - ячейка {faces[e]["id"]}, запас проекций за концом {-far:.2f}R')
    say(f'пора {k}: два прохода идут через разные окна', ways[0]['exit']['window'] != ways[1]['exit']['window'])
    pores.append(dict(cell=i, v=V.round(8).tolist(), faces=faces, windows=W, ways=ways, sep=[t[0],t[2]], site=z['site'], contour=z['contour']))
say('у ячеек 21 и 22 общей грани нет', 22 not in ids[0] and 21 not in ids[1])
wn = [(p['cell'],f['id'],f['shift'],inside(f['id'],sh[f['shift']])) for p in pores for f in p['faces'] if f['name'] is None]; hit = [(a,b) for a,b,_,t in wn if min(t[0],t[2],t[4]) < 0]
print('ИНФО ячейки-окна против всех 75 латчеров: '+', '.join(f'{b} (к поре {1 if a == 21 else 2}) {min(t[0],t[2],t[4]):+.3f}R у {t[1] if t[0] <= t[2] else "K_"+t[3]}' for a,b,_,t in wn))
# --- 3. где в примере на деле проходят остальные 54 латчера
c0 = v(F['box_center']); oth = [k for k in names if k not in occ]; pts = []
for k in oth:
    a, t = v(J['tori'][k]['A']), T[names.index(k)]; e = np.cross(t,[.3,.9,.2]); e /= np.linalg.norm(e); g = np.cross(t,e); x, y = [q.ravel()[:,None] for q in np.meshgrid(*[2*np.pi*np.arange(48)/48]*2)]; r = .5+.5*np.cos(y); pts += [a+r*np.cos(x)*e+r*np.sin(x)*g+.5*np.sin(y)*t, RP[k][::20]]
who = np.repeat(np.arange(len(pts)),[len(q) for q in pts]); pts = np.vstack(pts); keep = (abs(pts-c0) <= L/2).all(1); pin, who = pts[keep], who[keep]; lab = np.concatenate([(((x[:,None]-im[None])**2).sum(2)-iw).argmin(1)%n for x in np.array_split(pin,max(1,len(pin)//3000))])
busy = sorted({int(x) for x in lab if x > 22}); ent = sorted({(('T_' if q%2 == 0 else 'K_')+oth[q//2], occ[x]) for x, q in zip(lab,who) if x < 21}); edge = sorted({c for r, c in ent if not (r[0] == 'K' and c in J['rings'][r[2:]]['threads'])})
say('остальные 54 латчера не заходят в поры', not {21,22}&set(lab.tolist())); print('ИНФО край проверенной области: в ячейки '+', '.join(edge)+' чужие детали заходят не через касп: '+', '.join(f'{r} в {c}' for r, c in ent if not (r[0] == 'K' and c in J['rings'][r[2:]]['threads']))+'; у этих соседей в примере нет своих сайтов')
say('формально пустые ячейки примера не все пусты в полной сборке', len(busy) > 0, f'внутри куба остальные латчеры проходят не меньше чем через {len(busy)} из 233')
# --- 4. сравнение просветов: пути и контуры из JSON
base = {k:J['tori'][k] for k in names[:62]}; br = {k:J['rings'][k] for k in names[:62]}; Q = J['compare']; bb = Q['B1_B1']; sets = dict(C30=(Free(base,br,None),Q['C30'],(.445,.453)), B1=(Free({**base,**bb['tori']},{**br,**bb['rings']},None),bb,(.587,.623)), C31=(Free(J['tori'],J['rings'],None),J['pores'][0],(1.100,1.118))); cmp_ = {}
for k, (f, z, (lo,up)) in sets.items():
    P = walk(v(z['path']),.01); d, who = f(P,True); m = int(d.argmin()); S = along(None,P); say(f'сравнение {k}: путь из JSON даёт нижнюю границу DS-C31', abs(d[m]-.005-lo) < .0015, f'{d[m]-.005:.3f}R у {who[m]}; граница сверху по DS-C31 {up:.3f}R'); cmp_[k] = dict(path=z['path'], contour=z['contour'], lo=lo, up=up, length=float(S[-1]), min=dict(s=float(S[m]),d=float(d[m]),who=who[m]))
json.dump(dict(sha=hashlib.sha256(raw).hexdigest(), source=dict(tori=J['tori'],rings=J['rings'],cusps=J['cusps'],guests=J['guests'],parts=J['parts']), extra=dict(tori=bb['tori'],rings=bb['rings']), box=dict(side=L,center=F['box_center'],volume=F['cell_volume'],occupied=occ,busy=busy,edge=edge), shifts=(sh/L).round().astype(int).tolist(), cells=[dict(v=c[0].round(7).tolist(),f=[f[1] for f in c[1]]) for c in C], pores=pores, windowHit=[list(x) for x in hit], compare=cmp_), open(OUT,'w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print(f'ИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
