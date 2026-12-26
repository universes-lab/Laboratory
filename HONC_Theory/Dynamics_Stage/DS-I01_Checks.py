#!/usr/bin/env python3
"""DS-I01 · Воспроизводимые условные проверки Интегратора, 26.12.2026.
Запускать Python 3 без -O, внешние пакеты не нужны.
Цифры относятся к конечным моделям. Здесь нет оператора физики HONC.
"""
if not __debug__:
    raise RuntimeError("Нужны включённые assert, уберите -O")
# 1. Дословный блок §6 HONC_Parton_Qs_Frame_Control_2026-12-26.md
from itertools import product
from collections import Counter

def trace(f, k, s):
    m = len(f)
    return tuple(f[(n-s*k) % m] for n in range(m))

distinct = 0
for f in product((0, 1), repeat=8):
    assert all(trace(f,k,1) == trace(f,k,-1) for k in (0,4))
    differs = trace(f,2,1) != trace(f,2,-1)
    assert differs == (f[:4] != f[4:])
    distinct += differs
assert distinct == 240

def runs(g, keep):
    return [(g[k], g[(k+s)%4], g[(k+2*s)%4] if keep else g[k])
            for k,s in product(range(4), (-1,1))]

def pairs(rows, i, j):
    return Counter((r[i], r[j]) for r in rows)

for g in product(range(4), repeat=4):
    a,b = runs(g, True), runs(g, False)
    for i,j in [(0,1),(1,2)]:
        assert pairs(a,i,j) == pairs(b,i,j)
    assert (pairs(a,0,2) != pairs(b,0,2)) == (g[:2] != g[2:])
for g in ("0123", "abcb", "abab"):
    print(g, [sum(r[0] != r[2] for r in runs(g,k)) for k in (True,False)])
print("8 positions:", distinct, "of 256. All checks passed.")
# Конец дословного блока

from itertools import combinations
from math import cos, sin, pi, dist

# 2. Два разных опыта. Первый фиксирует запись на 0, второй весь старт.
def fixed(f, k, s):
    m = len(f)
    return tuple(f[(k-s*n) % m] for n in range(m))

def record(fun, f, contacts, s):
    return tuple(fun(f,k,s) for k in contacts)

def ring_test():
    for fun in (trace, fixed):
        totals = []
        for contacts in [(0,), (0,4), (0,4,2)]:
            count = 0
            for f in product((0,1), repeat=8):
                direct = record(fun,f,contacts,1)
                reverse = record(fun,f,contacts,-1)
                count += (direct != reverse)
                if fun == fixed:
                    g = tuple(f[(-j)%8] for j in range(8))
                    assert all(fun(f,k,1)[0] == fun(f,k,-1)[0] == f[k]
                               for k in range(8))
                    if contacts in ((0,), (0,4)):
                        assert (direct == reverse) == (g == f)
                        assert direct == record(fixed,g,contacts,-1)
                    if contacts == (0,4,2):
                        assert (direct == reverse) == (g == f and f[:4] == f[4:])
                else:
                    assert all(fun(f,k,1)[0] == f[-k%8] and fun(f,k,-1)[0] == f[k]
                               for k in range(8))
            totals.append(count)
        assert totals == ([0,0,240] if fun == trace else [224,224,248])
        print(fun.__name__, "distinguished / 256, (0), (0,4), (0,4,2)", totals)
    pulse = (0,1,0,0,0,0,0,0)
    print("pulse at 1, same start, times at 0 (+,-)",
          [fixed(pulse,0,s).index(1) for s in (1,-1)])

# 3. Сравнение наблюдений. Метки частей в этой модели условно читаемы.
line = 'KLABCD'
histories = dict(P='AB BC CD', I='AB AB* AB*', M='AB LA KL', R='AB BC AB',
                 H='AB BC BC', S='AB AB AB', X='AB BA BA', W='BA AL LK')
def role(q,b):
    return "T" if q[0]==b else "O" if q[1]==b else "p"
def view(q):
    a,b=q[:2]
    assert abs(line.index(a)-line.index(b)) == 1
    return (role(q,'A'), role(q,'B'), 'B' in q, a,b, frozenset((a,b)),
            line.index(b)-line.index(a), 'C' not in q, '*' in q)
def rows():
    for i,j in combinations(histories,2):
        vi,vj = [list(map(view,histories[h].split())) for h in (i,j)]
        first = [next((str(t) for t in range(3) if vi[t][c]!=vj[t][c]),'–')
                 for c in range(len(vi[0]))]
        assert any(v!='–' for v in first)
        yield '| '+i+' / '+j+' | '+' | '.join(first)+' |'
def cameras():
    print('| Пара | A | B | B занят | T | O | Места | Знак | C пасс. | Вид |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    print(*rows(),sep='\n')
    assert len(list(rows()))==28

# 4. Обход всех простых одноадресных путей до цели, без повторов вершин.
def neighbors(vertices, edges, start, max_changes):
    def adj(a,b):
        return frozenset((a,b)) in edges
    return {v for v in product(vertices,repeat=2) if adj(*v)
            and 1 <= sum(x!=y for x,y in zip(start,v)) <= max_changes
            and all(x==y or adj(x,y) for x,y in zip(start,v))}

def paths(vertices,edges,path,goal):
    if path[-1]==goal:
        yield path
        return
    for v in sorted(neighbors(vertices,edges,path[-1],1)-set(path)):
        yield from paths(vertices,edges,path+[v],goal)

def graph():
    vertices = 'LABC'
    s,goal = tuple('AB'),tuple('BC')
    edges = set(map(frozenset,['LA','AB','BC']))
    possible = neighbors(vertices,edges,s,2) | {s}
    assert sorted(''.join(v) for v in possible)==['AB','BA','BC','LA']
    print("line, including stay",sorted(''.join(v) for v in possible))
    for triangle in [False,True]:
        e = set(map(frozenset,['AB','BC']+['AC']*triangle))
        ans = [' '.join(''.join(v) for v in path)
               for path in paths('ABC',e,[s],goal)]
        assert ans==(['AB AC BC','AB CB CA BA BC'] if triangle else [])
        print('triangle' if triangle else 'line',ans)
    # Каждый одноадресный ход равносилен треугольнику на этих трёх вершинах.
    vs = 'ABCDE'
    all_edges = list(map(frozenset,combinations(vs,2)))
    for mask in product([0,1],repeat=len(all_edges)):
        e = {edge for edge,b in zip(all_edges,mask) if b}
        for a,b in product(vs,repeat=2):
            if frozenset((a,b)) not in e:
                continue
            common = [c for c in vs if frozenset((a,c)) in e and frozenset((b,c)) in e]
            assert neighbors(vs,e,(a,b),1)=={p for c in common for p in [(a,c),(c,b)]}
    print('All 1024 labelled graphs on 5 vertices checked.')

# 5. R=1. Вся фигура движется одним и тем же жёстким преобразованием.
# Начало T=(0,0,0), O=(1,0,0), кольцо в xz, ось тора z.
T,O = (0,0,0),(1,0,0)
def rotate(p,center,axis,a):
    x,y,z = [i-j for i,j in zip(p,center)]
    c,s = cos(a),sin(a)
    if axis=='y':
        v=(x*c-z*s,y,x*s+z*c)  # положительный угол от x к z
    else:
        assert axis=='z'
        v=(x*c-y*s,x*s+y*c,z)
    return tuple(i+j for i,j in zip(center,v))

def pose(p,u,mode):
    if mode=='direct':
        return (p[0]+u,p[1],p[2])
    if mode=='reverse':
        q=rotate(p,T,'z',min(u,1)*pi)
        return rotate(q,(-1,0,0),'y',max(u-1,0)*pi)
    q=rotate(p,O,'y',min(u,1)*pi)
    w=max(u-1,0)*pi
    if mode=='undo':
        return rotate(q,O,'y',-w)
    return rotate(q,(2,0,0),'z' if mode=='loci' else 'y',w)

def geometry():
    eps=1e-10
    # Проверка всей матрицы по четырём аффинно независимым точкам.
    for mode,dx,twist in [('loci',2,-1),('centers',2,1),('direct',2,1),
                          ('undo',0,1),('reverse',-2,-1)]:
        for x,y,z in (T,O,(0,1,0),(0,0,1)):
            assert dist(pose((x,y,z),2,mode),(x+dx,twist*y,twist*z))<eps
        for i in range(201):
            u=i/100
            t,o = pose(T,u,mode),pose(O,u,mode)
            assert abs(dist(t,o)-1)<eps
            if mode=='loci':
                for j in range(32):
                    a=j*pi/16
                    if u<=1:
                        p=pose((1+cos(a),0,sin(a)),u,mode)
                        assert abs(p[1])<eps and abs(dist(p,O)-1)<eps
                    else:
                        # Сохранение локуса рогатого тора с внешним радиусом 1.
                        for b in (0,0.9,1.8,pi,4.7):
                            r=(1+cos(b))/2
                            x,y,z=pose((r*cos(a),r*sin(a),sin(b)/2),u,mode)
                            assert abs((((x-2)**2+y*y)**0.5-0.5)**2+z*z-0.25)<eps
        print(mode,'T_x, O_x at u=0,1,2',
              [(round(pose(T,u,mode)[0]),round(pose(O,u,mode)[0])) for u in (0,1,2)])

# 6. Два полуоборота с восстановлением продольной стороны.
def turn(pair,anchor):
    t,o=pair
    return (2*o-t,o) if anchor=='O' else (t,2*t-o)
def orders():
    root=(0,1)
    for seq,dx in [('OT',2),('OO',0),('TO',-2),('TT',0)]:
        mid=turn(root,seq[0])
        end=turn(mid,seq[1])
        assert (end[0],end[1]-1)==(dx,dx)
        assert [o-t for t,o in (root,mid,end)]==[1,-1,1]
        print(seq,root,mid,end)
    left,right=(0,-1),(2,1)
    assert turn(left,'T')==turn(right,'O')==root
    assert turn(root,'O')==right and turn(root,'T')==left
    # Для произвольного угла первой фазы проекция касательной на x = sin(a).
    # Перпендикулярность оси тора к продольной оси нужна в конечной позе.
    assert [i for i in range(360) if abs(sin(i*pi/180))<1e-10]==[0,180]
    print('All DS-I01 checks passed.')

if __name__=='__main__':
    ring_test()
    graph()
    geometry()
    orders()
    cameras()

