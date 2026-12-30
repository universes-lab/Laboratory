# DS-B18: данные для просмотра DS-C30. Координаты берутся из DS-C30 без изменений; здесь считаются только грани ячеек и контрольная отказная поза.
# Запуск: python DS-B18_CLAUDE_B_BUILD.py <Third_Floor_Stage> <Dynamics_Stage> <выход.json>
import sys, os, json, itertools, numpy as np
from scipy.spatial import HalfspaceIntersection, cKDTree
TF, DYN, OUT = sys.argv[1:4]; C = json.load(open(os.path.join(TF,'DS-C30_CLAUDE_A_COORDS.json'), encoding='utf-8'))
src = open(os.path.join(TF,'DS-C30_CLAUDE_A_CHECK.py'), encoding='utf-8').read().split("print('1. Детали")[0]      # только определения Claude_A: build, ring, dist
sys.argv = ['x', DYN, os.path.join(TF,'DS-C30_CLAUDE_A_COORDS.json')]; g = {'__file__': os.path.abspath(__file__), '__name__': 'defs'}; exec(src, g); ring, dist, core = g['ring'], g['dist'], g['core']
unit = lambda x: x/np.linalg.norm(x); ok = []
def say(n, c, t=''): ok.append(bool(c)); print(('OK   ' if c else 'FAIL ')+n+(': '+t if t else ''))
def cell(i, S, W, box=None):                      # выпуклая ячейка степенной разбивки: вершины, грани [номер соседа, [вершины]]; box - только для незамкнутой ячейки
    near = np.where((np.linalg.norm(S-S[i],axis=1) < 6.2) & (np.arange(len(S)) != i))[0]; E = S[near]-S[i]; l = np.linalg.norm(E,axis=1); h = (l*l+W[i]-W[near])/(2*l); U = E/l[:,None]; tag = list(near)
    if box: U = np.vstack([U, np.eye(3), -np.eye(3)]); h = np.r_[h, [box]*6]; tag += [-1]*6
    V = HalfspaceIntersection(np.c_[U,-h], np.zeros(3)).intersections; keep = []
    for p in V:
        if not any(np.linalg.norm(p-q) < 1e-7 for q in keep): keep.append(p)
    V = np.array(keep); F = []; vol = 0
    for k in range(len(h)):
        on = np.where(abs(V@U[k]-h[k]) < 1e-7)[0]
        if len(on) < 3: continue
        q = V[on]-V[on].mean(0); a = unit(np.cross(U[k],[.31,.52,.79])); b = np.cross(U[k],a); on = on[np.argsort(np.arctan2(q@b,q@a))]; p = V[on]; ar = np.cross(p,np.roll(p,-1,0)).sum(0)@U[k]/2
        if ar > 1e-9: F.append((int(tag[k]), on.tolist(), ar)); vol += ar*h[k]/3
    return V+S[i], F, vol
# 1. 128 ячеек DS-C30
Z = C['foam']; s = np.array(Z['sites']); w, s = s[:,3], s[:,:3]; L = Z['box_side']; occ = Z['occupied']; n = len(s)
sh = np.array(sorted(itertools.product((-1,0,1),repeat=3), key=lambda x:(x!=(0,0,0),x)))*L; im = (s[None]+sh[:,None]).reshape(-1,3); iw = np.tile(w,27)
cells = []; vol = []
for i in range(n):
    V, F, q = cell(i, im, iw); vol.append(q); cells.append(dict(v=V.round(7).tolist(), f=[[j % n, f, round(a,5)] for j, f, a in F]))
vol = np.array(vol); say('128 ячеек равного объёма', len(cells) == 128 and np.ptp(vol) < 1e-9 and abs(vol.mean()-Z['cell_volume']) < 1e-9, f'{vol.mean():.9f}R^3, разброс {np.ptp(vol):.0e}')
say('ячейки заполняют периодический куб', abs(vol.sum()-L**3) < 1e-6)
say('сайты восьми занятых ячеек - каспы сборки', max(np.linalg.norm(s[i]-C['tori'][x]['A']) for i,x in enumerate(occ)) < 1e-12)
area = lambda a,b: sum(f[2] for f in cells[occ.index(a)]['f'] if f[0] == occ.index(b)); pr = {'Qs|B1':4.38,'B1|N':3.21,"N|Qs'":3.34,"B1|Qs'":2.78,'Qs|A1':3.30}
say('общие грани совпали с DS-C30', all(abs(area(*k.split('|'))-x) < .006 for k,x in pr.items()), ', '.join(f"{k} {area(*k.split('|')):.2f}" for k in pr))
# 2. дуги колец по ячейкам, точки перехода через грани
cat = {}
for x in occ:
    p = ring(C['rings'][x], 5760); near = np.linalg.norm(im,axis=1) < 12; lab = np.where(near)[0][(((p[:,None]-im[near][None])**2).sum(2)-iw[near]).argmin(1)] % n
    ds = np.linalg.norm(np.roll(p,-1,0)-p,axis=1); arcs = []; st = np.where(lab != np.roll(lab,1))[0]
    for a, b in zip(st, np.r_[st[1:], st[0]+len(p)] if len(st) else []): arcs.append([int(lab[a]), a/len(p), b/len(p)])
    cat[x] = dict(share={(occ[j] if j < 8 else str(j)): round(float(ds[lab == j].sum()/ds.sum()),4) for j in np.unique(lab)}, arcs=arcs, cross=[((p[a]+p[a-1])/2).round(6).tolist() for a in st])
say('K_B1 в двух ячейках, K_N и K_N\' в трёх', set(cat['B1']['share']) == {'Qs','B1'} and set(cat['N']['share']) == {'N','B1',"Qs'"} and set(cat["N'"]['share']) == {"N'","B1'",'Qs'}, str({k:cat[k]['share'] for k in ('B1','N',"N'")}))
say('кольца восьми узлов только в ячейках своих каспов', all(set(cat[x]['share']) <= set(C['rings'][x]['threads'] or [x]) for x in occ))
# 3. четверное ребро: общая грань четырёх ячеек Qs, B1, Qs', B1'
q4 = [occ.index(x) for x in ('Qs','B1',"Qs'","B1'")]; V4 = np.array(cells[0]['v']); E4 = [p for p in V4 if all(min(np.linalg.norm(np.array(cells[k]['v'])-p,axis=1)) < 1e-5 for k in q4)]; E4 = np.array(sorted(E4,key=lambda p:p[2]))
say('четыре ячейки сходятся на одном ребре', len(E4) == 2 and abs(E4[:,:2]).max() < 1e-5, f'z от {E4[0,2]:.3f} до {E4[1,2]:.3f}R')
# 4. отказная поза: build(1,-1) из скрипта Claude_A, деление по ближайшему каспу между 62 адресами
X = g['build'](1,-1)[0]; good = g['build'](1,1)[0]; say('принятая поза build(1,+1) = файл DS-C30', max(np.linalg.norm(good.A[k]-np.array(C['tori'][k]['A'])) for k in good.n) < 1e-12)
N = X.n; A = np.array([X.A[k] for k in N]); r, t = 'U1a', "B1'"; p = ring(X.R[r], 28800); q = ((p[:,None]-A[None])**2).sum(2); al = [N.index(k) for k in X.th[r]]; j = N.index(t); m = q[:,j]-q[:,al].min(1); inn = q.argmin(1) == j
ds = np.linalg.norm(np.roll(p,-1,0)-p,axis=1); st = np.where(inn & ~np.roll(inn,1))[0]; en = np.where(~inn & np.roll(inn,1))[0]; k = int(m.argmin())
gT = dist(p, X.A[t], X.T[t]).min()-.5; gAll = min((dist(p,X.A[k_],X.T[k_]).min()-.5,k_) for k_ in N if k_ not in X.th[r]); gR = min((cKDTree(ring(X.R[k_],2880)).query(p[::5])[0].min(),k_) for k_ in N if not set(X.th[k_]) & set(X.th[r]))
gg = g['gaps'](X,[k_ for k_ in N if not k_.endswith("'")],[k_ for k_ in N if k_.endswith("'")])
say('отказ: K_U1a заходит в ячейку B1\'', len(st) == 1 and abs(m.min()+.65) < .006, f'{m.min():.3f}R^2; в чужой ячейке {100*ds[inn].sum()/ds.sum():.1f}% длины, {ds[inn].sum():.3f}R')
say('при этом проникновения в тор B1\' нет', gT > 0 and gAll[0] > 0 and gR[0] > 0 and min(x[0] for x in gg) > 0, f'K_U1a - T_B1\' {gT:.3f}R; ближайший чужой тор {gAll[1]} {gAll[0]:.3f}R; ближайшее кольцо K_{gR[1]} {gR[0]:.3f}R')
Ag = np.array([C['tori'][k_]['A'] for k_ in N]); pg = ring(C['rings'][r],28800); qg = ((pg[:,None]-Ag[None])**2).sum(2); say('в принятой позе то же кольцо в чужую ячейку не заходит', (np.delete(qg,al,1).min(1)-qg[:,al].min(1)).min() > 0)
V, F, _ = cell(j, A, np.zeros(len(A)), box=2.6); a0, b0 = st[0], en[0]+(len(p) if en[0] < st[0] else 0)
rej = dict(tori={k_:dict(A=X.A[k_].tolist(),T=X.T[k_].tolist()) for k_ in N}, rings={k_:{a:(np.array(b).tolist() if isinstance(b,(list,np.ndarray)) and a not in('threads',) else b) for a,b in X.R[k_].items()} for k_ in N},
    ring=r, cell=t, faces=dict(v=V.round(7).tolist(), f=[[N[i_], f_] for i_, f_, _ in F if i_ >= 0]), arc=[a0/len(p), b0/len(p)], cross=[p[a0].round(6).tolist(), p[en[0]].round(6).tolist()], deep=p[k].round(6).tolist(), depth=float(m.min()), share=float(ds[inn].sum()/ds.sum()), gapTorus=float(gT))
json.dump(dict(source=dict(tori=C['tori'],rings=C['rings'],cusps=C['cusps'],guests=C['guests'],contour=C['contour']), foam=dict(names=occ,cells=cells,volume=Z['cell_volume'],box=L), arcs=cat, edge4=E4.round(7).tolist(), reject=rej), open(OUT,'w'), ensure_ascii=False, separators=(',',':'))
print(f'ИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
