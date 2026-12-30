# DS-B20: проверка DS-C32 вторым физиком и данные для стенда. Архитектура не вычисляется: латчеры, сайты и пути берутся из DS-C32 без изменений. R = 1.
# Запуск: python -I DS-B20_CLAUDE_B_BUILD.py <Third_Floor_Stage> <выход.json>      (numpy, scipy). Программы Claude_A и Dot не импортируются.
import sys, os, re, json, hashlib, itertools, numpy as np
from scipy.spatial import HalfspaceIntersection, cKDTree
D, OUT = sys.argv[1:3]; rd = lambda n: open(os.path.join(D,n),'rb').read(); raw = rd('DS-C32_CLAUDE_A_COORDS.json'); J = json.loads(raw); O = json.loads(rd('DS-C31_CLAUDE_A_COORDS.json')); dot = rd('DS-C32_DOT_CHECK_OUTPUT.txt').decode()
v = lambda x: np.array(x,float); ok = []; pr = lambda s: s.replace("'",'′')
def say(n, c, t=''): ok.append(bool(c)); print(('OK   ' if c else 'FAIL ')+n+(': '+t if t else ''))
def info(t): print('ИНФО '+t)
def ring(r, N):
    if r['kind'] == 'ellipse': t = np.arange(N)*2*np.pi/N; return v(r['C'])+r['p']*np.cos(t)[:,None]*v(r['u'])+r['q']*np.sin(t)[:,None]*v(r['W'])
    S = .55; G = 2*np.pi*(1-S)/(3*np.sqrt(3)); m = N//6; t = np.arange(m)/m; z = []
    for k in range(3):
        f = 2*np.pi*k/3; g = f+np.pi/3; a = f-np.pi/3+t*2*np.pi/3; e = G*v([np.cos(f),np.sin(f)]); z += [e+S*np.c_[np.cos(a),np.sin(a)], e+S*v([np.cos(g),np.sin(g)])+t[:,None]*np.sqrt(3)*G*v([-np.sin(g),np.cos(g)])]
    z = np.vstack(z); return v(r['O'])+z[:,:1]*v(r['ex'])+z[:,1:]*v(r['ey'])
N = 7200; names = list(J['tori']); A = v([J['tori'][k]['A'] for k in names]); T = v([J['tori'][k]['T'] for k in names]); T /= np.linalg.norm(T,axis=1)[:,None]; RP = {k:ring(J['rings'][k],N) for k in names}; ge = v(list(J['guests'].values())); gn = list(J['guests']); seg = {k:np.linalg.norm(np.roll(p,-1,0)-p,axis=1) for k,p in RP.items()}; EPS = max(s.max() for s in seg.values())*.5000001; new = names[75:]
# --- 1. детали
print('1. Детали'); say('75 торов, колец, списков каспов DS-C31 и два гостя не изменены', len(names) == 80 and names[:75] == list(O['tori']) and all(J['tori'][k] == O['tori'][k] and J['rings'][k] == O['rings'][k] for k in O['tori']) and J['guests'] == O['guests'] and all(set(J['cusps'][k])-set(new) == set(O['cusps'][k]) for k in O['cusps']), 'новые: '+', '.join(new)); say('80 колец длиной 2πR', max(abs(s.sum()-2*np.pi) for s in seg.values()) < 2e-6)
got = {n:sorted(k for k,p in RP.items() if np.linalg.norm(p-A[i],axis=1).min() < EPS+1e-9) for i,n in enumerate(names)}; cnt = [sum(len(x) == q for x in got.values()) for q in (1,2,3,4)]; say('кольца в каспах по геометрии совпали со списком', all(got[n] == sorted(J['cusps'][n]) for n in names) and cnt == [8,56,16,0], f'1/2/3/4 кольца: {cnt}; у P1 и S1 по {len(got["P1"])} и {len(got["S1"])}')
def dtor(P, i): q = P-A[i]; z = q@T[i]; return np.hypot(np.sqrt(np.maximum((q*q).sum(1)-z*z,0))-.5,z)-.5
def core(i, m=3600): e = np.cross(T[i],[.3,.9,.2]); e /= np.linalg.norm(e); g = np.cross(T[i],e); t = np.arange(m)*2*np.pi/m; return A[i]+.5*np.cos(t)[:,None]*e+.5*np.sin(t)[:,None]*g
tt, kt, kk, kc = [], [], [], []
for a in range(75,80):
    ca = core(a)
    for b in range(80):
        if b == a or (b > 74 and b < a): continue
        tt.append((float(dtor(ca,b).min()-.5),names[a],names[b]))
    for b in range(80):
        if names[b] not in J['rings'][names[a]]['threads']: kt.append((float(dtor(RP[names[a]],b).min()),'K_'+names[a],'T_'+names[b]))
        if b < 75 and names[a] not in J['rings'][names[b]]['threads']: kt.append((float(dtor(RP[names[b]],a).min()),'K_'+names[b],'T_'+names[a]))
        if b != a and not (b > 74 and b < a):
            P, Q = RP[names[a]], RP[names[b]]; com = set(J['rings'][names[a]]['threads'])&set(J['rings'][names[b]]['threads'])
            if com: c = A[names.index(com.pop())]; P = P[np.linalg.norm(P-c,axis=1) > .1]; kc.append((float(cKDTree(Q).query(P)[0].min()),'K_'+names[a],'K_'+names[b]))   # кольца одного каспа сходятся в нём по построению; здесь - вне 0,1R от него
            else: kk.append((float(cKDTree(Q).query(P)[0].min()),'K_'+names[a],'K_'+names[b]))
tt.sort(); kt.sort(); kk.sort(); kc.sort(); touch = [x for x in tt if abs(x[0]) < 1e-5]
say('новые торы никуда не проникают', tt[0][0] > -1e-9 and {frozenset(x[1:]) for x in touch} == {frozenset(x) for x in (('P1','V1'),('V1','V2'),('V3','V4'),('V4','S1'))}, f'касаний четыре: {", ".join(x[1]+"|"+x[2] for x in touch)}; следующий зазор {tt[4][0]:.4f}R ({tt[4][1]}–{tt[4][2]}), до прежних латчеров {min(x for x in tt[4:] if x[2] not in new)[0]:.3f}R')
own = [x for x in kt if x[1][2:] in new and x[2][2:] in new]; old = [x for x in kt if x not in own]; say('новые кольца не задевают чужих торов, прежние кольца — новых торов', kt[0][0] > EPS, f'между новыми {own[0][0]:.3f}R ({own[0][1]}–{own[0][2]}), с прежними {old[0][0]:.3f}R ({old[0][1]}–{old[0][2]})'); say('новые кольца не задевают колец', kk[0][0]-2*EPS > 0 and kc[0][0]-2*EPS > 0, f'без общего каспа не ближе {kk[0][0]:.3f}R ({kk[0][1]}–{kk[0][2]}), до прежних {min(x for x in kk if x[2][2:] not in new)[0]:.3f}R; {len(kc)} пар с общим каспом сходятся только в нём')
# --- 2. свободный радиус
class Free:
    def __init__(s, n): s.m = n; s.tree = cKDTree(np.vstack([RP[k] for k in names[:n]]))
    def __call__(s, P):                          # нижняя оценка: для колец вычтена половина шага выборки
        t = np.stack([dtor(P,i) for i in range(s.m)],1); r, i = s.tree.query(P); r = r-EPS; g = np.linalg.norm(P[:,None]-ge,axis=2)-1; m = np.c_[t.min(1),r,g.min(1)]; k = m.argmin(1); return m.min(1), ['T_'+names[t[a].argmin()] if k[a] == 0 else 'K_'+names[i[a]//N] if k[a] == 1 else 'гость '+gn[g[a].argmin()] for a in range(len(P))]
free = {'with':Free(80),'without':Free(75)}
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
names3 = ['пора 1','средняя ячейка','пора 2']; con = [p['contour'] for p in J['pores']]; way = v(J['way']); out = {}; FO = {}
for key, fld, n in (('without','foam_control',75),('with','foam',80)):
    print('2. Без арки' if n == 75 else '3. С аркой'); F = FO[key] = Foam(J[fld],n); vol = v([c['vol'] for c in F.C]); no = len(F.occ); a, b, m = F.P; tri = [a,m,b]
    say('256 ячеек равного объёма, вершины проверены против 27×256 сайтов', np.ptp(vol) < 1e-7 and abs(vol.sum()-F.L**3) < 1e-6 and max(c['viol'] for c in F.C) < 1e-7, f'{vol.min():.8f}..{vol.max():.8f}R³; занятых {no}, каспы совпали с сайтами {max(np.linalg.norm(F.s[i]-J["tori"][k]["A"]) for i,k in enumerate(F.occ)):.0e}R')
    two = [i for i in range(no,F.n) if len(F.groups(i)) > 1]; say('опоясаны именно '+('две поры' if n == 75 else 'три ячейки канала'), sorted(two) == sorted([a,b] if n == 75 else tri), f'{two} из {F.n-no} без адреса'); cells = []
    for i, nm, c in zip(tri,names3,con):
        X = F.C[i]['X']; G = F.groups(i); q = F.sep(i); bl = F.belt(i,c); full = all(bl); ar = [round(sum(X[x]['area'] for x in g),4) for g in G]; S = sum(f['area'] for f in X); occA = sum(f['area'] for f in X if f['id'] < no)
        want = not (n == 75 and i == m); say(f'{nm} {i}: пуста; '+('пояс замкнут, окон два' if want else 'пояс не замкнут, окно одно'), q[0] > 0 and full == want and len(G) == (2 if want else 1), f'граней {len(X)}, запас {q[0]:.6f}R у {q[1]}; окна {ar}R², ячейки за ними {[sorted(X[x]["id"] for x in g) for g in G]}; занято {100*occA/S:.0f}% поверхности')
        loops = []
        for g in G:                              # граница окна: рёбра, принадлежащие ровно одной грани группы
            E = {}
            for x in g:
                f = X[x]['f']
                for p,r in zip(f,f[1:]+f[:1]): E[frozenset((p,r))] = E.get(frozenset((p,r)),0)+1
            loops.append([sorted(e) for e,k in E.items() if k == 1])
        cells.append(dict(id=i,name=nm,contour=c,belt=bl,faces=[dict(id=f['id'],shift=f['shift'],f=f['f'],area=round(f['area'],6),name=F.occ[f['id']] if f['id'] < no else None) for f in X],windows=G,loops=loops,sep=q[0],who=q[1],site=F.s[i].tolist(),occ=occA/S))
    common = [next(f for f in F.C[m]['X'] if f['id'] == z and f['shift'] == 0) for z in (a,b)]; cross = []
    # путь режется гранями на три куска; ячейка выпукла, поэтому кусок лежит в ней, если в ней лежат его концы и вершины
    S = arc(way); pc = []
    for f in common:
        g = (way-F.s[m])@f['U']-f['h']; k = [q for q in range(len(way)-1) if g[q]*g[q+1] < 0]; assert len(k) == 1; q = k[0]; t = g[q]/(g[q]-g[q+1]); pc.append((float(S[q]+t*(S[q+1]-S[q])),way[q]+t*(way[q+1]-way[q])))
    part = [np.vstack([way[S < pc[0][0]],pc[0][1]]),np.vstack([pc[0][1],way[(S > pc[0][0]) & (S < pc[1][0])],pc[1][1]]),np.vstack([pc[1][1],way[S > pc[1][0]]])]; mx = max(F.off(i,p).max() for i,p in zip(tri,part)); W = bound(free[key],way)
    say(f'путь {a}–{m}–{b} целиком лежит в трёх ячейках', mx < 1e-9, f'длина {W["length"]:.4f}R; концы и вершины каждого куска внутри своей выпуклой ячейки'); say('шар R проходит весь путь', W['low'] > 1.0925 and abs(W['low']-1.0928636) < 2e-4, f'свободный радиус не меньше {W["low"]:.4f}R, запас {W["low"]-1:.4f}R, ближе всего {W["who"]} на {W["s"]:.2f}R')
    cr = free[key](v([p for _,p in pc]))[0]; dq = [float(x) for x in re.findall(r'middle common face \d+ ([\d.]+)',dot)][:2] if n == 75 else [float(x) for x in re.findall(r'middle common face \d+ ([\d.]+)',dot)][2:]
    say('обе общие грани совпали с контролем Dot', all(abs(f['area']-x) < 1e-6 for f,x in zip(common,dq)) and cr.min() > 1, ', '.join(f'{f["area"]:.6f}R², свободно {c:.3f}R в точке прохода' for f,c in zip(common,cr)))
    nb = sorted({(f['id'],f['shift']) for i in tri for f in F.C[i]['X'] if f['id'] >= no and f['id'] not in tri}); sp = {i:F.sep(i,s) for i,s in nb}; lo = min(sp,key=lambda i:sp[i][0]); say(f'{len(nb)} соседних ячеек за окнами действительно пусты', all(q[0] > 0 for q in sp.values()) and (n == 75 or len(nb) == 13), f'наименьший запас {sp[lo][0]:.6f}R, ячейка {lo}')
    c0 = v(J[fld]['box_center']); pts, lab = [], []
    for i,k in enumerate(names[:n]):
        if k in F.occ: continue
        e = np.cross(T[i],[.3,.9,.2]); e /= np.linalg.norm(e); g = np.cross(T[i],e); x, y = [q.ravel()[:,None] for q in np.meshgrid(*[2*np.pi*np.arange(48)/48]*2)]; r = .5+.5*np.cos(y); pts += [A[i]+r*np.cos(x)*e+r*np.sin(x)*g+.5*np.sin(y)*T[i],RP[k][::20]]
    P = np.vstack(pts); P = P[(abs(P-c0) <= F.L/2).all(1)]; hit = np.concatenate([(((x[:,None]-F.im[None])**2).sum(2)-F.iw).argmin(1)%F.n for x in np.array_split(P,max(1,len(P)//3000))]); busy = sorted({int(x) for x in hit if x >= no}); say('рукава и G8 не заходят в канал и в соседей за окнами', not set(busy)&(set(tri)|{i for i,_ in nb})); info(f'из {F.n-no} ячеек без адреса не меньше {len(busy)} пересечены остальными деталями: «без адреса» не значит «пусто»')
    out[key] = dict(n=n,occupied=F.occ,ids=tri,cells=cells,common=[dict(id=f['id'],area=f['area'],f=f['f'],s=p[0],p=p[1].tolist(),free=float(c)) for f,p,c in zip(common,pc,cr)],way=W,near=[dict(id=i,shift=s,sep=sp[i][0]) for i,s in nb],busy=busy,all=[dict(v=c['V'].round(6).tolist(),f=[f['f'] for f in c['X']]) for c in F.C])
# --- 4. выходы: путь DS-C32 и прямой луч, как у Dot, до запаса 4R за проекциями всех деталей
print('4. Четыре выхода'); F = FO['with']; a, b, m = F.P; db = [float(x) for x in re.findall(r'min clearance ([\d.]+) ray',dot)]; exits = []
for z, start, nm, kind, d in zip(J['exits'],(a,a,m,b),('пора 1, окно +y','между порой 1 и аркой','между аркой и порой 2','пора 2, окно −x'),('end','side','side','end'),db):
    p = v(z['path']); u = p[-1]-p[-2]; u /= np.linalg.norm(u); need = max(0,float(((np.vstack([A,ge])-p[-1])@u).max())+4); q = np.vstack([p,p[-1]+need*u]); w = bound(free['with'],p); r = bound(free['with'],q[-2:]); P = walk(q); S = arc(P); tri = (a,m,b); ins = np.stack([F.off(i,P).max(1) for i in tri],1).min(1) <= 1e-9; k = int(np.argmin(ins)); src = min(tri,key=lambda i:F.off(i,P[k-1:k]).max()); f = F.C[src]['X'][int(F.off(src,P[k:k+1])[0].argmax())]; wi = [x for x,g in enumerate(out['with']['cells'][tri.index(src)]['windows']) if any(F.C[src]['X'][y] is f for y in g)]
    say(f'{"конец" if kind == "end" else "сбоку"}: {nm}', min(w['low'],r['low']) > 1 and abs(w['low']-d) < 2e-4, f'не меньше {w["low"]:.4f}R (Dot {d:.4f}), на луче {r["low"]:.2f}R; из канала выходит через грань {src}→{f["id"]}'); exits.append(dict(name=nm,kind=kind,start=start,path=q.tolist(),jsonEnd=w['length'],length=w['length']+need,low=min(w['low'],r['low']),s=w['s'],d=w['d'],who=w['who'],out=dict(s=float(S[k]),src=src,id=f['id'],face=F.C[src]['X'].index(f),window=wi[0] if wi else None)))
# --- 5. боковые грани для следующей задачи
print('5. Боковые грани'); side = []
for i, j in ((m,77),(a,166)):
    k = [x for x,f in enumerate(F.C[i]['X']) if f['id'] == j]; assert len(k) == 1; f = F.C[i]['X'][k[0]]; V = F.C[i]['V'][f['f']]; P = np.vstack([[V[0]*(1-s-t)+V[x]*s+V[x+1]*t for s in np.arange(41)/40 for t in np.arange(41)/40 if s+t <= 1+1e-9] for x in range(1,len(V)-1)]); d, w = free['with'](P); q = int(d.argmax()); back = [x for x in F.C[j]['X'] if x['id'] == i]; w_ = next(x for x,g in enumerate(out['with']['cells'][(a,m,b).index(i)]['windows']) if k[0] in g); ce = np.average([V[[0,x,x+1]].mean(0) for x in range(1,len(V)-1)],axis=0,weights=[np.linalg.norm(np.cross(V[x]-V[0],V[x+1]-V[0])) for x in range(1,len(V)-1)]); lk = bound(free['with'],[F.s[i],P[q],F.s[j]+F.sh[f['shift']]]); nbj = F.C[j]['X']
    ch = sorted((x['id'],round(x['area'],3)) for x in nbj if x['id'] in (a,b,m)); say(f'грань {i}→{j} существует и видна с обеих сторон', f['area'] > .01 and len(back) == 1 and abs(back[0]['area']-f['area']) < 1e-9 and d[q] > 1, f'{f["area"]:.4f}R², окно {w_+1} из {len(out["with"]["cells"][(a,m,b).index(i)]["windows"])}; в лучшей точке грани свободно {d[q]:.3f}R; через неё от центра {i} до центра {j} не меньше {lk["low"]:.3f}R ({lk["who"]}); ячейка {j} пуста с запасом {F.sep(j,f["shift"])[0]:.4f}R, с каналом граничит: {ch}; занятых соседей {len([1 for x in nbj if x["id"] < len(F.occ)])}')
    side.append(dict(src=i,id=j,shift=f['shift'],face=k[0],area=f['area'],best=P[q].tolist(),center=ce.tolist(),free=float(d[q]),link=lk['low'],channel=ch,occupied=[F.occ[x['id']] for x in nbj if x['id'] < len(F.occ)]))
json.dump(dict(sha=hashlib.sha256(raw).hexdigest(),source={k:J[k] for k in ('tori','rings','cusps','guests','parts','way','exits')},new=new,box=dict(side=F.L,center=J['foam']['box_center'],volume=J['foam']['cell_volume']),shifts=(F.sh/F.L).round().astype(int).tolist(),modes=out,exits=exits,side=side),open(OUT,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); print(f'ИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
