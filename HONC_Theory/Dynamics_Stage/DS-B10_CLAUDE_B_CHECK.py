# DS-B10 · Claude_B · test suite: Python reference + live page in three browser modes (WebGL, no WebGL, no three.js)
import asyncio, json, re, base64, io, math, numpy as np
from playwright.async_api import async_playwright
from PIL import Image
PAGE = 'Photon_Bundle_Vibrohod_Study_v0_1.html'; html = open(PAGE).read(); T3 = '/home/claude/ls/three132/node_modules/three/'
PY = json.load(open('py/DS-B10_CLAUDE_B_GEOMETRY.json')); log = []; fails = []
def chk(c, m):
    c = bool(c); log.append(('OK   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
appjs = html.split('<script>')[-1]
chk(open(T3 + 'build/three.min.js').read() in html and 'The MIT License' in html, "[файл] three.js r132 встроен без изменений, лицензия MIT; внешнего CDN нет")
chk(not re.search(r'(src|href)\s*=\s*["\']https?:', html), "[файл] нет внешних src/href")
chk('THREE.Points' not in appjs and 'BoxGeometry' not in appjs and 'requestAnimationFrame' not in appjs and 'lerp' not in appjs, "[файл] нет точечных облаков, кубов, requestAnimationFrame/интерполяции между кадрами")
chk(open('/home/claude/ls/Lab/HONC_Theory/Dynamics_Stage/Latcher_Vibrohod_Frame_Study_v0_2.html', 'rb').read() == open('/home/claude/ls/ds11/Latcher_Vibrohod_Frame_Study_v0_2.html', 'rb').read(), "[файл] v0.2 не изменён (побайтно совпадает с копией в репо)")
S = PY['summary']
chk(S['max_len_dev'] < 1e-6 and abs(PY['witness_length_quad'] - 2 * math.pi) < 1e-12, f"[Python] длины всех колец 2πR (20 001 точка): макс. |L − 2πR| = {S['max_len_dev']:.2e}; квадратура свидетеля − 2π = {PY['witness_length_quad'] - 2 * math.pi:.1e}")
chk(S['max_cusp'] < 1e-3 and S['max_step'] < 1e-3, f"[Python] именованные каспы пройдены (выборка ≤ {S['max_cusp']:.1e}R); разрывов нет (макс. шаг {S['max_step']:.1e}R)")
chk(S['min_F_canon_outside_cusp'] > 0 and S['min_F_canon_all'] > -1e-12 and S['min_ballgap_unnamed'] > 0.26 and S['min_ringring_shared'] > 0 and S['min_ringring_unshared'] > 1.2,
    f"[Python] внутри нитей: канонические кольца вне открытых тел (min F вне каспа {S['min_F_canon_outside_cusp']:.5f}), без общего каспа зазор ≥ {S['min_ballgap_unnamed']:.5f}R, кольца только в именованных каспах (≥ {S['min_ringring_shared']:.5f}R), прочие пары ≥ {S['min_ringring_unshared']:.4f}R")
chk(S['witness_count'] == 19 and S['witness_max_R'] <= 1 + 1e-12 and S['witness_max_abs_F'] < 1e-14, f"[Python] смятое K_H, все 19 предъявлений: выборочный max|X−O|/R = {S['witness_max_R']:.12f} ≤ 1 (аналитически 1 при θ = 0), |F| ≤ {S['witness_max_abs_F']:.1e}")
chk(S['max_transverse'] <= 1 + 1e-12 and abs(S['analytic_bound'] - 0.5) < 1e-12, f"[Python] поперечное удаление носителей от своей оси ≤ {S['max_transverse']:.12f}R; оси на 2,5R ⇒ аналитическая граница 0,5R")
mi = S['inter_min']; chk(all(mi[k] >= 0.5 - 1e-9 for k in ('ring_ring', 'ring_torus', 'torus_torus', 'ball_ball')) and mi['ring_to_foreign_cusp'] > 1.4,
    f"[Python] межнитевые пары во всех кадрах: кольцо–кольцо ≥ {mi['ring_ring']:.4f}R (cKDTree), кольцо–тор ≥ {mi['ring_torus']:.7f}R, тор–тор ≥ {mi['torus_torus']:.7f}R (сетка 361×181), шары ≥ {mi['ball_ball']:.4f}R; до чужих каспов ≥ {mi['ring_to_foreign_cusp']:.4f}R")
M = PY['modes']; chk(M['common']['totals'] == [12, 9, 12, 9, 12, 9, 12] and M['shift']['totals'] == [11, 10, 11, 10, 11, 10, 11] and all(v == 6 for m in M for v in M[m]['shift_x_first_to_last'].values()),
    f"[Python] адресные счета: совпавшая фаза {M['common']['totals']}, сдвиг {M['shift']['totals']}; итоговый сдвиг каждой нити +6R в обоих режимах")
async def suite(name, page, nogl):
    async with async_playwright() as p:
        args = ['--allow-file-access-from-files'] + (['--disable-webgl', '--disable-webgl2', '--disable-3d-apis'] if nogl else ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        b = await p.chromium.launch(args=args); ctx = await b.new_context(viewport={'width': 1680, 'height': 1050}, accept_downloads=True); net = []
        async def route(r):
            if r.request.url.startswith('file:') or r.request.url.startswith('blob:'): await r.continue_()
            else: net.append(r.request.url); await r.abort()
        await ctx.route('**/*', route)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto('file:///home/claude/ls/ds12/' + page); await pg.wait_for_function("window.__DS12 && document.getElementById('chk').textContent.length>10", timeout=180000); t = f'[{name}]'
        ev = pg.evaluate; J = lambda s: pg.evaluate(f"JSON.stringify({s})")
        m3 = await ev("__DS12.mode3"); why = await ev("__DS12.why2d"); want = (not nogl) and page == PAGE
        chk(m3 == want, f"{t} вид: {'3D WebGL' if m3 else 'программная объёмная проекция, причина «' + why + '»'}")
        st = json.loads(await J("__DS12.st")); chk(st == {'mode': 'common', 'n': 0, 'view': 'obl', 'spheres': True, 'labels': True}, f"{t} по умолчанию: совпавшая фаза, n = 0, 3D, сферы и метки")
        dev = 0
        for mode in ('common', 'shift'):
            fr = json.loads(await J(f"__DS12.BUNDLE.{mode}"))
            for a, r in zip(fr, PY['modes'][mode]['frames']):
                for j in 'ABC':
                    A, Rj = a['threads'][j], r['threads'][j]
                    dev = max(dev, 0 if (A['t'], A['s'], A['tori']) == (Rj['t'], Rj['s'], Rj['tori']) else 1)
                    dev = max(dev, max(abs(x - y) for n in A['pos'] for x, y in zip(A['pos'][n], Rj['tori_coords'][n])))
                    for n, rg in A['rings'].items():
                        rr = Rj['rings'][n]; dev = max(dev, 0 if rg['kind'] == rr['kind'] else 1)
                        dev = max(dev, max(abs(x - y) for x, y in zip(rg['centre'], rr['centre'])) if rg['kind'] == 'circle' else max(abs(x - y) for x, y in zip(rg['O'], rr['O'])))
        chk(dev < 1e-12, f"{t} кадры страницы (2 режима × 7 кадров × 3 нити: такты, адреса, координаты торов, центры колец, каспы свидетеля) = независимый Python, откл. {dev:.1e}")
        C = json.loads(await J("__DS12.CHK"))
        cc = {m: [[C[m][k]['threads'][j]['unique'] for j in 'ABC'] for k in range(7)] for m in C}; pc = {m: [[PY['modes'][m]['frames'][k]['threads'][j]['checks']['unique'] for j in 'ABC'] for k in range(7)] for m in C}
        chk(cc == pc, f"{t} продольные адреса каждой нити в каждом кадре = Python (геометрическое чтение открытых шаров своей оси)")
        ib = [b_ for m in C for c in C[m] for b_ in c['bundle']]; mn = {k: min(x[k] for x in ib) for k in ('ringRing', 'ringTorus', 'torusTorus', 'ballBall', 'ringForeignCusp')}
        chk(all(mn[k] >= 0.5 - 1e-9 for k in ('ringRing', 'ringTorus', 'torusTorus', 'ballBall')) and mn['ringForeignCusp'] > 1.4, f"{t} страница, межнитевые пары: " + ', '.join(f"{k} ≥ {v:.4f}R" for k, v in mn.items()))
        chkhtml = await ev("document.getElementById('chk').textContent"); chk(chkhtml.count('PASS') == 15 and 'FAIL' not in chkhtml, f"{t} протокол на странице: 8 + 3 + 4 = 15 пунктов PASS (геометрия нитей / межнитевой зазор / адресные таблицы), FAIL нет")
        # UI: steps, banners, modes, views
        await pg.click('#next'); n1 = await ev("__DS12.st.n"); sub = await ev("document.getElementById('fsub').textContent")
        img = await ev("__DS12.exportView()"); a = np.asarray(Image.open(io.BytesIO(base64.b64decode(img.split(',')[1]))).convert('RGB')).astype(int); blue = ((a[66:104, 30:1770, 2] - a[66:104, 30:1770, 0]) > 8).mean()
        chk(n1 == 1 and 'A 3, B 3, C 3' in sub and 'всего 9' in sub and blue > 0.5, f"{t} шаг вперёд → n = 1: счёт 3, 3, 3 = 9; плашка «геометрический свидетель» видна ({blue * 100:.0f} % полосы)")
        await pg.click('#prev'); await pg.click('[data-n="6"]'); n6 = await ev("__DS12.st.n"); await pg.click('#next'); n6b = await ev("__DS12.st.n")
        img = await ev("__DS12.exportView()"); a = np.asarray(Image.open(io.BytesIO(base64.b64decode(img.split(',')[1]))).convert('RGB')).astype(int); amb = ((a[66:104, 30:1770, 0] - a[66:104, 30:1770, 2]) > 20).mean()
        chk(n6 == 6 and n6b == 6 and amb > 0.5, f"{t} n = 6 — последний кадр, шаг вперёд не идёт дальше; плашка «конец демонстрации, циклического возврата нет» ({amb * 100:.0f} % полосы)")
        await pg.click('#reset'); n0 = await ev("__DS12.st.n"); await pg.click('#play'); pl = await ev("__DS12.playing"); await pg.wait_for_timeout(8500); n_end = await ev("__DS12.st.n"); pl2 = await ev("__DS12.playing")
        chk(n0 == 0 and pl and n_end == 6 and not pl2, f"{t} сброс → n = 0; показ по кадрам идёт без интерполяции и останавливается на n = 6 (не возвращается к началу)")
        await pg.click('[data-mode="shift"]'); s0 = await ev("[__DS12.st.mode, __DS12.st.n, document.getElementById('fsub').textContent]")
        await ev("__DS12.st.n=6; __DS12.renderAll()"); c6 = json.loads(await J("[__DS12.BUNDLE.shift[6].threads.C.t, __DS12.BUNDLE.shift[6].threads.C.tori.T_H]"))
        chk(s0[0] == 'shift' and s0[1] == 0 and 'A 4, B 4, C 3' in s0[2] and 'всего 11' in s0[2] and c6 == [7, 6], f"{t} режим «сдвиг на один такт»: n = 0 → (4, 4, 3) = 11; на n = 6 нить C в локальном такте 7, голова на адресе 6")
        vis = []
        for mode in ('common', 'shift'):
            for k in range(7):
                await ev(f"__DS12.st.mode='{mode}'; __DS12.st.n={k}; __DS12.renderAll()"); vis.append(json.loads(await J("__DS12.idCount()")))
        tp = [v['torus'] for v in vis]; rp = [v['ring'] for v in vis]
        chk(min(tp) > 30000 and min(rp) > 2500, f"{t} все 14 кадров: торы видимы ({min(tp)}…{max(tp)} пикс.), кольца ({min(rp)}…{max(rp)} пикс.)")
        await ev("__DS12.st.mode='shift'; __DS12.st.n=1; __DS12.renderAll()"); on = json.loads(await J("__DS12.idCount()")); im1 = await ev("__DS12.exportView()")
        await pg.click('#L_sph'); sp = await ev("__DS12.st.spheres"); off = json.loads(await J("__DS12.idCount()")); im2 = await ev("__DS12.exportView()"); await pg.click('#L_sph')
        chk(sp is False and abs(on['ring'] - off['ring']) <= 0.02 * on['ring'] and im1 != im2, f"{t} переключатель оболочек: сферы снимаются (кадр меняется), торы и кольца остаются ({off['torus']} / {off['ring']} пикс.)")
        vv = {}
        for v in ('endx', 'top', 'side', 'obl'):
            await pg.click(f'[data-view="{v}"]'); vv[v] = json.loads(await J("__DS12.idCount()"))
        chk(all(vv[v]['torus'] > 15000 and vv[v]['ring'] > 300 for v in vv), f"{t} камеры: вдоль x / сверху / сбоку / 3D — торы {vv['endx']['torus']}/{vv['top']['torus']}/{vv['side']['torus']}/{vv['obl']['torus']} пикс.")
        c0 = json.loads(await J("[__DS12.cam.az, __DS12.cam.el, __DS12.cam.dist]")); box = await pg.locator('#view').bounding_box()
        await pg.mouse.move(box['x'] + 400, box['y'] + 300); await pg.mouse.down(); await pg.mouse.move(box['x'] + 520, box['y'] + 340); await pg.mouse.up(); await pg.mouse.wheel(0, 300); await pg.wait_for_timeout(200)
        c1 = json.loads(await J("[__DS12.cam.az, __DS12.cam.el, __DS12.cam.dist]")); await pg.click('#camReset'); c2 = json.loads(await J("[__DS12.cam.az, __DS12.cam.el, __DS12.cam.dist]"))
        chk(c1[0] != c0[0] and c1[2] != c0[2] and c2 == c0, f"{t} камера вращается и масштабируется мышью, сбрасывается кнопкой; между кадрами не меняется")
        async with pg.expect_download() as d1: await pg.click('#expJ')
        E = json.load(open(await (await d1.value).path()))
        ok = all(len(E['modes'][m]['frames']) == 7 for m in ('common', 'shift')) and E['modes']['shift']['frames'][6]['threads']['C']['t'] == 7 and E['modes']['shift']['frames'][6]['threads']['C']['tori']['C:T_H']['address'] == 6 \
            and E['inter_thread_links'].startswith('none') and E['modes']['common']['frames'][1]['threads']['A']['named_cusps']['A:T_H'] == ['A:K_S', 'A:K_H'] and all(v == 6 for m in E['modes'] for v in E['modes'][m]['shift_x_first_to_last'].values())
        chk(ok, f"{t} JSON кадров выгружается: 2 режима × 7 кадров, полные имена с префиксом нити, адреса, координаты, фазы, именованные каспы; межнитевых связей нет; C на n = 6: t = 7, голова на адресе 6")
        if name == 'WebGL': open('DS-B10_frames_v0_1.json', 'w').write(open(await (await d1.value).path()).read())
        async with pg.expect_download() as d2: await pg.click('#expR')
        rep = open(await (await d2.value).path()).read(); chk(rep.count('PASS') == 15 and 'Граница' in rep, f"{t} отчёт проверки выгружается (15 пунктов PASS, граница вывода)")
        if name == 'WebGL': open('DS-B10_check_report_page.md', 'w').write(rep)
        chk(not net, f"{t} сетевых запросов нет ({len(net)})"); chk(not errs, f"{t} ошибок страницы и консоли нет ({len(errs)}) {errs[:2]}")
        await b.close()
async def main():
    await suite('WebGL', PAGE, False); await suite('без WebGL', PAGE, True); await suite('без three.js', 'nothree.html', False)
asyncio.run(main())
log.append(f'ИТОГО: {sum(1 for l in log if l.startswith("OK"))} OK, {len(fails)} FAIL'); open('test_log.txt', 'w').write('\n'.join(log) + '\n'); print('\n'.join(log)); print(fails)
