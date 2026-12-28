"""DS-B11 · Claude_B · live-page test: WebGL / WebGL disabled / three.js missing. Writes the control exports from the WebGL page."""
import asyncio, json, re, base64, io, subprocess, hashlib, numpy as np
from playwright.async_api import async_playwright
from PIL import Image
PAGE = 'G8_Event_Frame_Study_v0_1.html'; H = open(PAGE).read(); app = H.split('<script>')[-1]; log = []; SRC = '/home/claude/ls/Lab/HONC_Theory/Dynamics_Stage/Qs_Loaded_Gluon_Study_v0_1.html'
def chk(c, m): log.append(('OK   ' if c else 'FAIL ') + m)
chk(not re.search(r'(src|href)\s*=\s*["\']https?:|@import|url\(http', H), '[файл] внешних ссылок на ресурсы нет; three.js r132 встроен')
seg = open('source_segment.js').read(); s0 = open(SRC).read(); chk(all(l in s0 for l in seg.split('\n') if l.strip() and 'rad = d' not in l and 'TWO_PI = 2' not in l), '[файл] функции геометрии взяты из исходного стенда дословно')
chk('requestAnimationFrame(() => { raf = 0; pics(); })' in app and app.count('requestAnimationFrame') == 1 and 'rotation' not in app and 'THREE.Points' not in app, '[файл] нет вращения деталей, точек и межкадровой анимации (requestAnimationFrame — только перерисовка при повороте камеры)')
img = lambda d: np.asarray(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB')).astype(int)
async def suite(name, page, off):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--disable-webgl', '--disable-webgl2', '--disable-3d-apis'] if off else ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); cx = await b.new_context(viewport={'width': 1500, 'height': 1000}, accept_downloads=True); net, errs = [], []
        async def rt(r):
            if r.request.url[:5] in ('file:', 'blob:', 'data:'): await r.continue_()
            else: net.append(r.request.url); await r.abort()
        await cx.route('**/*', rt); pg = await cx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto('file:///home/claude/ls/ds13/' + page); await pg.wait_for_function('window.__G8 && __G8.ready', timeout=120000); t = f'[{name}]'; ev = pg.evaluate; X = lambda q: pg.click(q); now = lambda: ev('__G8.T(__G8.st.t)')
        m3 = await ev('__G8.mode3'); chk(m3 == (name == 'WebGL'), f"{t} вид: {'WebGL' if m3 else 'программная проекция — ' + await ev('__G8.why2d')}")
        pr = await ev('__G8.PROTO.map(x=>x[1])'); chk(len(pr) == 21 and all(pr), f'{t} протокол на странице: {sum(pr)} из {len(pr)} PASS')
        geo = await ev('(()=>{const o={};for(const k of ["60","65"])o[k]={A:__G8.GEO[k].A,T:__G8.GEO[k].T,R:__G8.GEO[k].R};return JSON.stringify(o)})()'); r = json.loads(subprocess.run(['node', 'node_src.js'], input=geo, capture_output=True, text=True).stdout); chk(r['m'] < 1e-12, f"{t} координаты геометрии = исходный build() с настоящим three.js: {r['n']} чисел, макс. откл. {r['m']:.1e}")
        seq = []
        for _ in range(8): seq.append(await ev("__G8.SC[0].ev.find(e=>e.t===__G8.st.t).cusps.map(c=>c.c+1).join('+')")); await X('#en')
        chk(seq == list('14725836'), f"{t} опыт 1 кнопкой «событие»: {'–'.join(seq)}")
        await X('#fn'); a = await now(); k = await ev("document.getElementById('tkind').textContent"); await X('#fp'); await X('#ep'); chk(a == 408.5 and 'кадр наблюдателя' in k and await now() == 407, f'{t} кадр наблюдателя (+0,5) отличён от события; шаги назад работают')
        await X('[data-x="2"]'); A = []
        for _ in range(3): await X('#en'); A.append(await ev("[__G8.SC[0].ev.find(e=>e.t===__G8.st.t).cusps.map(c=>c.c+1).join(''), [...document.querySelectorAll('#links tr')].slice(1).map(r=>r.cells[3].textContent).join(''), [...document.querySelectorAll('#links tr')].slice(1).map(r=>r.cells[1].textContent).join('|')]"))
        chk([x[0] for x in A] == ['2468', '1357', '2468'] and A[0][1] == A[2][1] == 'СЧСЧСЧСЧ' and A[1][1] == 'ЧСЧСЧСЧС' and len({x[2] for x in A}) == 1, f'{t} опыт 2: четвёрки чередуются, роли {A[0][1]} → {A[1][1]} → {A[2][1]}, столбец собственных знаков неизменен')
        await X('[data-p2="69"]'); g = await ev("[document.querySelector('[data-view=\"3d\"]').disabled, document.querySelector('[data-view=graph]').classList.contains('on')]"); chk(all(g), f'{t} ≈69,08°: геометрия недоступна, только граф')
        await X('[data-x="3"]'); c = await ev("[__G8.CMP.IV.mean,__G8.CMP.IV.full,__G8.CMP.IV.B.orb.sizes.join(),__G8.CMP.IV.others,__G8.CMP.II.others,__G8.SC.length]"); chk(c == [True, False, '1,3', 7, 0, 2], f'{t} опыт 3 по умолчанию (65°, w = 4, K4, 400, 0,5): средний вернулся, полная запись нет, группы 1 и 3; откликнулись IV 7 / II 0; две сцены')
        bad = 0
        for kk in range(8):
            await X(f'[data-k="{kk}"]')
            for d in (1, 8, 15): await pg.locator('#delay').fill(str(d)); q = await ev("[__G8.st.K,__G8.st.d,__G8.T(__G8.SC[1].kick.d),__G8.CMP.IV.mean]"); bad += q != [kk, d, d / 2, True]
        ts = []
        for m in ('g1', 'g2', 'pre', 't400'): await pg.select_option('#mom', m); ts.append(round(await ev('__G8.T(__G8.st.tk)'), 8))
        chk(bad == 0 and ts == [403.35631642, 407.78880341, 407.56717906, 400], f'{t} выбор K1…K8, задержки 0,5…7,5 и четырёх моментов работает: {ts}')
        await pg.select_option('#mom', 'own'); await pg.fill('#own', '405,25'); await pg.press('#own', 'Enter'); own = await ev('__G8.T(__G8.st.tk)'); await pg.fill('#own', 'abc'); await pg.press('#own', 'Enter'); e2 = await ev("document.getElementById('own').classList.contains('err')"); chk(own == 405.25 and e2 and await ev('__G8.T(__G8.st.tk)') == 405.25, f'{t} свой момент 405,25 принят; неверный ввод отмечен и не применён')
        await X('[data-x="3"]'); await X('#en'); h = lambda: ev('__G8.shot(700,600)'); full = img(await h()); L, R = full[:, :700], full[:, 700:]
        dif = (abs(L - R).sum(2) > 30); chk(0 < dif[60:560].mean() < .03, f'{t} две сцены в одном ракурсе: вне подписей картинка одна и та же (отличаются {dif[60:560].mean() * 100:.2f} % пикселей)')
        ims = {}
        for s in ('L_geo', 'L_ev', 'L_role', 'L_names', 'L_resp', 'L_sign', 'L_ball'): await X('#' + s); ims[s] = (abs(img(await h()) - full).sum(2) > 30).mean(); await X('#' + s)
        back = (abs(img(await h()) - full).sum(2) > 30).mean(); chk(all(v > 0 for v in ims.values()) and ims['L_geo'] > .2 and back == 0, f'{t} слои включаются независимо; геометрия убирается, события остаются, геометрия возвращается без изменений ({ {k: round(float(v),4) for k,v in ims.items()} })')
        p0 = await ev('JSON.stringify(__G8.GEO["65"].A)+JSON.stringify(__G8.GEO["65"].T)'); bx = await pg.locator('#v0').bounding_box(); await pg.mouse.move(bx['x'] + 200, bx['y'] + 200); await pg.mouse.down(); await pg.mouse.move(bx['x'] + 330, bx['y'] + 240); await pg.mouse.up(); az = await ev('__G8.cam.az'); await X('#en'); keep = await ev('__G8.cam.az') == az; await X('#camReset'); chk(az != await ev('__G8.CAM0.az') and keep and p0 == await ev('JSON.stringify(__G8.GEO["65"].A)+JSON.stringify(__G8.GEO["65"].T)'), f'{t} камера свободная и общая, шаги её не сбивают; координаты латчеров неизменны')
        await X('#rs'); await X('#evp'); await pg.wait_for_timeout(2200); n1 = await now(); await X('#evp'); n2 = await now(); await pg.wait_for_timeout(1200); chk(n1 > 400 and n2 == await now() and not await ev('__G8.playing'), f'{t} показ событий идёт и останавливается'); await X('#rs'); chk(await now() == 400, f'{t} сброс возвращает к моменту задержки')
        ex = {}
        for i in ('xj', 'xc', 'aj', 'ac', 'xr'):
            async with pg.expect_download() as d: await X('#' + i)
            ex[i] = open(await (await d.value).path()).read()
        j = json.loads(ex['xj']); a = json.loads(ex['aj']); chk(len(j['scenes']) == 2 and len(j['own_signs']) == 8 and 'roles_after' in j['scenes'][1]['events'][0] and len(a['experiments']) == 11 and ex['ac'].count('\n') > 500, f"{t} выгрузки JSON, CSV и MD работают ({len(a['experiments'])} контрольных опытов)")
        if name == 'WebGL':
            open('DS-B11_control_experiments.json', 'w').write(ex['aj']); open('DS-B11_control_events.csv', 'w').write(ex['ac']); open('page_report.md', 'w').write(ex['xr'])
        else: chk(ex['aj'] == open('DS-B11_control_experiments.json').read() and ex['ac'] == open('DS-B11_control_events.csv').read(), f'{t} контрольные выгрузки побайтно те же, что в режиме WebGL')
        await pg.set_viewport_size({'width': 390, 'height': 844}); await pg.wait_for_timeout(300); chk(await ev('document.documentElement.scrollWidth') <= 391 and await ev("document.querySelector('main').clientWidth") > 370, f'{t} на ширине 390 страница не выходит за экран')
        chk(not net and not errs, f'{t} сетевых запросов {len(net)}, ошибок {len(errs)} {errs[:2]}'); await b.close()
async def main():
    await suite('WebGL', PAGE, False); await suite('без WebGL', PAGE, True); await suite('без three.js', 'nothree.html', False)
asyncio.run(main()); log.append(f"ИТОГО: {sum(l[0] == 'O' for l in log)} OK, {sum(l[0] == 'F' for l in log)} FAIL"); open('browser_log.txt', 'w').write('\n'.join(log) + '\n'); print('\n'.join(log))
