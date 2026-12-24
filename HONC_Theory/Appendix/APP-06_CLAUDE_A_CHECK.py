# APP-06 / Claude_A — проверка узнавания по собственным сменам (E ∩ S2 ∩ S1)
# Модель мест и образования пар (Ф) — та же, что в APP-05_DOT_CONTROL_CHECK.py.
# Добавлено только: момент рождения пары t_b (микрокадр её образования в контакте, Ф)
# и собственные смены половинок: S2(s) = {t : t ≡ t_b + d2 (mod n2)},
# S1(r) = {t : t ≡ t_b + d1 (mod n1)}. Фаза задаётся правилом рождения ДО расчёта, не подбирается.
import math, random

def run(L, K, a, b, ds=0, dr=0, F=None, n2=None, n1=None, d2=0, d1=0, mode='phi', seed=0):
    N = L*K; n2 = n2 or N; n1 = n1 or N
    contacts = [(i*K+j, c) for i in range(L) for j, c in [(0, (2*i+1)*K//4), (K//2, (-(2*i+1)*K//4) % N)]]
    def advance(S, R, t):
        S = [S[i*K+(j-a) % K] for i in range(L) for j in range(K)]
        R = [R[(j-b) % N] for j in range(N)]
        if F and (t+1) % F == 0: R = [R[(N//2-j) % N] for j in range(N)]
        return S, R
    # образование (Ф) — дословно как у Dot, плюс запись момента рождения
    S = list(range(N)); R = list(range(N)); pairs = {}; tb = {}; seen = set(); t = 0
    while (tuple(S), tuple(R), t % F if F else 0) not in seen:
        seen.add((tuple(S), tuple(R), t % F if F else 0))
        used = set(pairs.values())
        for i, j in contacts:
            if S[i] not in pairs and R[j] not in used:
                pairs[S[i]] = R[j]; used.add(R[j]); tb[S[i]] = t
        S, R = advance(S, R, t); t += 1
    T = t; Tf = max(tb.values())+1
    if mode == 'apriori0':          # контроль: априорная биекция, одновременное расщепление (общая фаза 0)
        rng = random.Random(seed); rr = list(range(N)); rng.shuffle(rr)
        pairs = {s: rr[s] for s in range(N)}; tb = {s: 0 for s in range(N)}
    tbr = {r: tb[s] for s, r in pairs.items()}
    if mode == 'global0':           # контроль: пары по Ф, но смены по общему часу для всех (фаза 0), не от рождения
        tb = {s: 0 for s in tb}; tbr = {r: 0 for r in tbr}
    Tm = math.lcm(T, n2, n1, F or 1)
    S = [i*K+(j-ds) % K for i in range(L) for j in range(K)]; R = [(j-dr) % N for j in range(N)]
    met = set(); allco = trueco = tr = fa = fa_coh = 0; first = {}; per_t = {}
    for t in range(Tm):
        for i, j in contacts:
            s, r = S[i], R[j]
            if s not in pairs or r not in tbr: continue
            allco += 1; true = (pairs[s] == r)
            if true: trueco += 1; met.add(s)
            if (t-tb[s]-d2) % n2 == 0 and (t-tbr[r]-d1) % n1 == 0:
                if true:
                    tr += 1; d = (t-tb[s]) % Tm or Tm; first[s] = min(first.get(s, Tm), d)
                    per_t[t] = per_t.get(t, 0)+1
                else:
                    fa += 1; fa_coh += (tb[s] == tbr[r])
        S, R = advance(S, R, t)
    coh = {}
    for s in tb: coh[tb[s]] = coh.get(tb[s], 0)+1
    P = len(pairs)
    return dict(P=P, T=T, Tf=Tf, TdivN=(N % T == 0),
                E_cov=round(len(met)/P, 3), E_prec=round(trueco/allco, 3) if allco else None,
                true=tr, false=fa, false_same_cohort=fa_coh, cov=round(len(first)/P, 3),
                first=sorted(set(first.values())), max_cohort=max(coh.values()),
                max_rec_per_mf=max(per_t.values()) if per_t else 0)

if __name__ == '__main__':
    base = [(4,8,1,1), (6,12,1,3), (6,12,3,1), (3,4,1,3), (5,20,1,3), (2,12,3,8), (6,12,5,7)]
    print('К15. Правило N (n2=n1=N, фаза рождения), без сдвигов')
    for c in base: print('  ', c, run(*c))
    print('К16. Нарушение (i): n2=n1=4 при T∤4')
    print('   (4,8,1,1):', run(4,8,1,1, n2=4, n1=4))
    print('К17. Нарушение (ii): n2=4, n1=3 (НОД 1 < Tf=2)')
    print('   (2,12,3,8):', run(2,12,3,8, n2=4, n1=3))
    print('К17-перебор. Правило «смена = завершение собственного обхода» (n2=K/НОД(a,K), n1=N/НОД(b,N))')
    nfp = 0; nviol = 0
    for L, K in [(2,4),(2,8),(3,4),(3,8),(4,8),(2,12),(3,12)]:
        N = L*K
        for a in range(1, K):
            for b in range(1, N):
                n2 = K//math.gcd(a, K); n1 = N//math.gcd(b, N)
                r = run(L, K, a, b, n2=n2, n1=n1)
                if r['false'] > 0:
                    nfp += 1; nviol += (r['Tf'] <= math.gcd(n2, n1))
    print('   случаев с ложными:', nfp, ' из них при выполненном (ii):', nviol)
    print('К18. Сдвиг собственных смен без сдвига мест')
    for c in [(4,8,1,1), (6,12,1,3)]:
        print('  ', c, '1D на 1:', run(*c, d1=1)); print('  ', c, 'обе на 1:', run(*c, d1=1, d2=1))
    print('К19. Сдвиг мест без сдвига собственных смен')
    for c, kw in [((3,4,1,3), dict(dr=4)), ((2,4,0,1), dict(ds=2)), ((4,8,1,1), dict(ds=4)),
                  ((6,12,1,3), dict(dr=6)), ((5,20,1,3), dict(ds=10)), ((4,8,1,1), dict(ds=1, dr=1)),
                  ((4,8,1,1), dict(ds=4, dr=28))]:
        print('  ', c, kw, run(*c, **kw))
    print('К20. Разные собственные ритмы при выполненных (i),(ii)')
    for c in [(4,8,1,1), (6,12,1,3)]:
        N = c[0]*c[1]
        print('  ', c, 'n1=2N:', run(*c, n1=2*N)); print('  ', c, 'n1=N/2:', run(*c, n1=N//2))
    print('К14. Опоры: только встреча (n=1) и общий час для всех (пары по Ф, фаза смен 0, n=N)')
    for c in [(4,8,1,1), (6,12,1,3), (5,20,1,3)]:
        r1 = run(*c, n2=1, n1=1); rg = run(*c, mode='global0')
        print('  ', c, 'n=1:', (r1['true'], r1['false'], r1['cov']), ' общий час:', (rg['true'], rg['false'], rg['cov']))
    print('К21. Одна когорта: априорная биекция, общая фаза 0')
    for c in [(4,8,1,1), (6,12,1,3), (5,20,1,3)]:
        print('  ', c, [(r['true'], r['false'], r['cov']) for r in (run(*c, mode='apriori0', seed=s) for s in range(3))])
    print('К22. Полный перебор правила N без переворотов')
    tot = 0; viol = []
    for L, K in [(2,4),(3,4),(2,8),(3,8),(4,8),(2,12),(3,12),(5,4),(4,12)]:
        N = L*K
        for a in range(K):
            for b in range(N):
                r = run(L, K, a, b); tot += 1
                if r['false'] > 0 or r['cov'] < 1 or r['first'] != [N]: viol.append((L, K, a, b))
    print('   случаев', tot, 'нарушений', len(viol))
    print('К23. Переворот E0 каждые F = 2,4,8,16')
    ok = nT = bad = nN = 0
    for L, K in [(2,4),(3,4),(2,8),(4,8),(3,12),(4,12)]:
        N = L*K
        for a in range(K):
            for b in range(N):
                for F in (2,4,8,16):
                    r = run(L, K, a, b, F=F)
                    if r['TdivN']:
                        nT += 1; ok += (r['false'] == 0 and r['cov'] == 1)
                    else:
                        nN += 1; bad += (r['false'] > 0 or r['cov'] < 1)
    print('   T|N:', nT, 'из них без ложных и с полным охватом:', ok)
    print('   T∤N:', nN, 'из них с ложными или неполным охватом:', bad)
    print('   пример (6,12,1,3) F=8:', run(6,12,1,3, F=8))
