import asyncio, json, re, base64, io, subprocess, os, math, numpy as np
from playwright.async_api import async_playwright
from PIL import Image
PAGE='Latcher_Vibrohod_Frame_Study_v0_2.html'; html=open(PAGE).read(); T3='/home/claude/ls/three132/node_modules/three/'
PY=json.load(open('py/DS-B09_CLAUDE_B_GEOMETRY.json')); log=[]; fails=[]
def chk(c,m):
    c=bool(c); log.append(('OK   ' if c else 'FAIL ')+m)
    if not c: fails.append(m)
appjs=html.split('<script>')[-1]
chk(open(T3+'build/three.min.js').read() in html and 'The MIT License' in html, "[файл] three.js r132 встроен без изменений, лицензия MIT; внешнего CDN нет")
chk(not re.search(r'(src|href)\s*=\s*["\']https?:', html), "[файл] нет внешних src/href")
chk('THREE.Points' not in appjs and 'BoxGeometry' not in appjs and 'requestAnimationFrame' not in appjs and 'lerp' not in appjs, "[файл] нет точечных облаков, кубов, анимации/интерполяции между кадрами")
out=subprocess.run(['python3','-I',os.path.abspath('in/DS-C13_CLAUDE_A_CHECK.py')],capture_output=True,text=True,cwd='/tmp')
chk(out.returncode==0 and 'пройдено 28 из 28' in out.stdout, "[Claude_A DS-C13_CLAUDE_A_CHECK.py] запущен без изменений: код 0, «пройдено 28 из 28»")
# Python reference sanity
th=PY['thread']; sg=PY['single']
L=max(abs(v-2*math.pi) for F in th+sg for v in F['checks']['lengths'].values())
chk(L<1e-6, f"[Python] длины всех колец 2πR (400 000 точек): макс. |L − 2πR| = {L:.2e}")
SURF=lambda F,x: F['rings'][x['ring']]['kind']!='circle'
nm=min(x['min_implicit_outside_cusp_ball'] for F in th+sg for x in F['checks']['ring_torus'] if x['named_cusp'] and not SURF(F,x)); al=min(x['min_implicit_all'] for F in th+sg for x in F['checks']['ring_torus'] if not SURF(F,x))
og=min(x['ball_gap'] for F in th+sg for x in F['checks']['ring_torus'] if not x['named_cusp']); ogs=min(x['ball_gap'] for F in th for x in F['checks']['ring_torus'] if not x['named_cusp'] and SURF(F,x)); ogc=min(x['ball_gap'] for F in th+sg for x in F['checks']['ring_torus'] if not x['named_cusp'] and not SURF(F,x))
chk(nm>0 and al>-1e-12 and ogc>0.99 and ogs>0.26, f"[Python] канонические кольца вне открытых тел торов: вне шара 0,05R у именованного каспа min(ρ²+z²−Rρ) = {nm:.5f}; всюду ≥ {al:.1e}; кольца и чужие торы без общего каспа: зазор до описанного шара {ogc:.4f}R (свидетель K_H — {ogs:.4f}R)")
rr=[x for F in th for x in F['checks']['ring_ring']]
chk(min(x['min_dist_outside'] for x in rr if x['shared_cusps'])>0 and min(x['min_dist_outside'] for x in rr if not x['shared_cusps'])>1.2, f"[Python] кольца: общие точки только в именованных каспах (вне шара 0,05R ≥ {min(x['min_dist_outside'] for x in rr if x['shared_cusps']):.5f}R), пары без общего каспа ≥ {min(x['min_dist_outside'] for x in rr if not x['shared_cusps']):.4f}R")
fa=[F['checks']['front_absence'] for F in th if F['checks']['front_absence']]
chk(len(fa)==2 and all(f['kind']=='surface witness' and f['max_R']<=1+1e-12 and abs(f['argmax_theta'])<1e-9 and f['max_abs_surface_implicit']<1e-14 for f in fa), f"[Python] F1/F3 свидетель Dot: max|X−O|/R = {max(f['max_R'] for f in fa):.15f} ≤ 1 (достигается при θ = {fa[0]['argmax_theta']:.1e}, точка O + R·ŷ), |ρ²+z²−Rρ| ≤ {max(f['max_abs_surface_implicit'] for f in fa):.1e} — на поверхности тора, не внутри")
chk(all(f['self_pairs_within_0p02_far_in_theta']==0 and f['meridian_injective'] and f['tangent_closure']<1e-9 and f['tangent_z']<1e-9 for f in fa), f"[Python] F1/F3: самосближений < 0,02R при далёких θ нет, меридиональный угол монотонен (инъективность), касательные в каспе совпадают и идут вдоль z (откл. {fa[0]['tangent_closure']:.1e}, {fa[0]['tangent_z']:.1e})")
chk(all(f['gap_to_front_ball']>0.26 and f['gap_to_back_ball']>0.26 and f['length_outside_standard_balls']==0 and f['K_S_min_dist_outside_cusp_ball']>0 for f in fa), f"[Python] F1/F3: до соседних шаров {fa[0]['gap_to_front_ball']:.5f}R (вперёд и назад), длина вне стандартных шаров 0; K_S и K_H вне шара 0,05R у каспа ≥ {fa[0]['K_S_min_dist_outside_cusp_ball']:.6f}R")
RJ=PY.get('rejected_v01_locus'); chk(RJ and RJ['max_R']>1.6 and RJ['length_outside_own_ball']>4.2, f"[Python] отвергнутый контроль v0.1 (косой локус): max|X−O|/R = {RJ['max_R']:.4f} > 1, вне собственного шара {RJ['length_outside_own_ball']:.4f}R — в рабочем режиме не используется")
chk([len(F['checks']['unique_longitudinal']) for F in th]==[4,3,4,3,4] and [F['checks']['unique_longitudinal'] for F in sg]==[['C','D']]*5, "[Python] геометрическое чтение открытых шаров A…F: нить 4→3→4→3→4, одиночный Qf всегда {C, D}")
am=PY['address_model']; chk(all(r['D1'] and r['D2'] and r['D3'] for r in am) and all(r['P_nepr'] for r in am[1:]) and [r['torus_event'] for r in am[1:]]==[True,False,True,False] and [ (r['released'],r['attached']) for r in am[1:]]==[(['A'],[]),([],['E']),(['B'],[]),([],['F'])], "[Python, адресная модель] Д1–Д3, П-непр, чередование тор/кольцо, освобождение A/B и присоединение E/F")
async def suite(name, page, nogl):
    async with async_playwright() as p:
        args=['--allow-file-access-from-files']+(['--disable-webgl','--disable-webgl2','--disable-3d-apis'] if nogl else ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        b=await p.chromium.launch(args=args); ctx=await b.new_context(viewport={'width':1680,'height':1050},accept_downloads=True); net=[]
        async def route(r):
            if r.request.url.startswith('file:') or r.request.url.startswith('blob:'): await r.continue_()
            else: net.append(r.request.url); await r.abort()
        await ctx.route('**/*', route)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file:///home/claude/ls/ds11/'+page); await pg.wait_for_timeout(3000); t=f'[{name}]'
        ev=pg.evaluate; J=lambda s: pg.evaluate(f"JSON.stringify({s})")
        m3=await ev("__DS11.mode3"); why=await ev("__DS11.why2d"); want=(not nogl) and page==PAGE
        chk(m3==want, f"{t} вид: {'3D WebGL' if m3 else 'программная объёмная проекция, причина «'+why+'»'}")
        st=json.loads(await J("__DS11.st")); chk(st=={'mode':'thread','frame':0,'view':'obl','spheres':True,'labels':True}, f"{t} по умолчанию: нить, F0, 3D, сферы и метки; переключателей локуса/поперечного T нет")
        chk(await ev("!document.getElementById('L_locus') && !document.getElementById('L_trans')"), f"{t} старый косой локус и боковое T удалены из рабочего режима")
        # frames vs Python
        dev=0
        for mode,ref in (('THREAD',th),('SINGLE',sg)):
            fr=json.loads(await J(f"__DS11.{mode}"))
            for a,r in zip(fr,ref):
                dev=max(dev, 0 if a['tori']==r['tori'] else 1)
                for n,rg in a['rings'].items():
                    rr_=r['rings'][n]
                    if rg['kind']=='circle': dev=max(dev, max(abs(x-y) for x,y in zip(rg['centre'],rr_['centre'])), 0 if rg['span']==rr_['span'] else 1)
                    else: dev=max(dev, max(abs(x-y) for x,y in zip(rg['O'],rr_['O'])))
        chk(dev<1e-12, f"{t} кадры страницы (торы, центры колец, каспы свидетеля) = независимый Python, откл. {dev:.1e}")
        tab=json.loads(await J("__DS11.TABLE")); chk([r[0] for r in tab]==['C/B/A','D/C/B','D/C/B','E/D/C','E/D/C'] and [r[4] for r in tab]==['A B C D (4)','B C D (3)','B C D E (4)','C D E (3)','C D E F (4)'], f"{t} таблица адресов DS-B09 §2 воспроизведена дословно (торы, счёт 4/3/4/3/4)")
        C=json.loads(await J("__DS11.CHK"))
        jl=max(abs(v-2*math.pi) for F in C['thread']+C['single'] for v in F['lengths'].values()); jn=min(x['min'] for F in C['thread']+C['single'] for x in F['ringTorus'] if x['named']); jr=min(x['min'] for F in C['thread'] for x in F['ringRing'] if x['shared'])
        jn=min(x['min'] for F in C['thread']+C['single'] for x in F['ringTorus'] if x['named'] and x['kind']=='circle'); chk(jl<1e-5 and jn>0 and jr>0 and [len(F['unique']) for F in C['thread']]==[4,3,4,3,4], f"{t} проверки страницы: |L−2πR| ≤ {jl:.1e}, кольцо–тор вне каспа ≥ {jn:.5f}, кольца вне общего каспа ≥ {jr:.5f}R, чтение адресов 4/3/4/3/4")
        fr_=[F['front'] for F in C['thread'] if F['front']]; chk(len(fr_)==2 and all(f['maxR']<=1+1e-12 and f['maxAbsF']<1e-12 and f['gapE']>0.26 and f['gapBehind']>0.26 and f['selfMin']>1e-3 and f['tangentClose']<1e-6 and f['tangentZ']<1e-6 and f['argDir'][1]>0.999999 for f in fr_), f"{t} страница, F1/F3: max|X−O|/R = {max(f['maxR'] for f in fr_):.15f}, |F| ≤ {max(f['maxAbsF'] for f in fr_):.1e}, max в направлении +y, до соседних шаров {fr_[0]['gapE']:.5f}R, мин. расстояние ветвей {fr_[0]['selfMin']:.4f}R, касательные в каспе совпадают")
        chkhtml=await ev("document.getElementById('chk').textContent"); chk(chkhtml.count('PASS')==12 and 'FAIL' not in chkhtml and 'Адресная модель' in chkhtml, f"{t} протокол на странице: 8 геометрических + 4 адресных пункта PASS, раздельно")
        # UI
        await pg.click('#next'); f1=await ev("__DS11.st.frame"); ban=await ev("document.getElementById('fsub').textContent")
        chk(f1==1 and 'событие тора' in ban and 'освобождён A' in ban and '3' in ban, f"{t} шаг вперёд → F1: «событие тора… освобождён A», счёт 3")
        img=await ev("__DS11.exportView()"); a=np.asarray(Image.open(io.BytesIO(base64.b64decode(img.split(',')[1]))).convert('RGB')).astype(int); band=a[70:112, 30:1770]; amber=((band[:,:,2]-band[:,:,0])>8).mean()
        chk(amber>0.5, f"{t} F1: синяя плашка «геометрический свидетель… касание, не проникновение; толщина — средство изображения» видна в кадре ({amber*100:.0f} % полосы)")
        on=json.loads(await J("__DS11.idCount()")); await ev("window.__kh=__DS11.THREAD[1].rings.K_H; __DS11.THREAD[1].rings.K_H=Object.assign({},window.__kh,{O:[0,500,0]}); __DS11.renderAll()"); off=json.loads(await J("__DS11.idCount()")); await ev("__DS11.THREAD[1].rings.K_H=window.__kh; __DS11.renderAll()")
        chk(on['ring']>off['ring']+300 and abs(on['torus']-off['torus'])/on['torus']<0.15, f"{t} F1: K_H — различимый контур на непрозрачном торе T_H (кольцевых пикселей {on['ring']} против {off["ring"]} при K_H, вынесенной за кадр), тор не скрыт")
        await pg.click('#L_sph'); sp=await ev("__DS11.st.spheres"); on2=json.loads(await J("__DS11.idCount()")); await pg.click('#L_sph')
        chk(sp is False and abs(on2['ring']-on['ring'])<=on['ring']*0.05, f"{t} сферический контур отключается, K_H остаётся ({on2['ring']} пикс.)")
        await pg.click('#next'); await pg.click('#next'); await pg.click('#next'); f4=await ev("__DS11.st.frame"); await pg.click('#next'); f4b=await ev("__DS11.st.frame"); await pg.click('#prev'); f3=await ev("__DS11.st.frame"); await pg.click('#reset'); f0=await ev("__DS11.st.frame")
        chk(f4==4 and f4b==4 and f3==3 and f0==0, f"{t} селектор: вперёд до F4 (граница), назад, сброс")
        vis=[]
        for k in range(5):
            await ev(f"__DS11.st.frame={k}; __DS11.renderAll()"); vis.append(json.loads(await J("__DS11.idCount()")))
        tp=[v['torus'] for v in vis]; rp=[v['ring'] for v in vis]
        chk(min(tp)>30000 and max(tp)/min(tp)<1.3 and min(rp)>1500, f"{t} торы целиком видимы в F0…F4: {tp} пикс.; кольца {rp} пикс.")
        await pg.click('[data-mode="single"]'); sm=json.loads(await J("[0,1,2,3,4].map(k=>__DS11.SINGLE[k].tori.T_Q)")); cn=await ev("document.getElementById('cmpNote').style.display")
        chk(sm==list('CDDCC') and cn=='block', f"{t} режим «один Qf»: торы C, D, D, C, C; окружность C–D та же; пояснение о связи в каспе")
        await pg.click('[data-view="top"]'); vt=json.loads(await J("__DS11.idCount()")); await pg.click('[data-view="side"]'); vs=json.loads(await J("__DS11.idCount()")); await pg.click('[data-view="obl"]'); await pg.click('[data-mode="thread"]')
        chk(vt['torus']>20000 and vs['torus']>8000 and vs['ring']>500, f"{t} виды сверху и сбоку (орто): торы {vt['torus']}/{vs['torus']} пикс.")
        async with pg.expect_download() as d1: await pg.click('#expJ')
        E=json.load(open(await (await d1.value).path()))
        chk(len(E['thread'])==5 and len(E['single'])==5 and E['thread'][1]['named_cusps']['T_H']==['K_H','K_S'] and E['thread'][1]['rings']['K_H']['kind'].startswith('surface witness') and E['thread'][3]['rings']['K_H']['k']==1.578247006584918, f"{t} JSON кадров: 5+5 кадров, координаты, адреса, имена каспов (F1: T_H — K_H, K_S), K_H в F1/F3 — свидетель на торе, k")
        async with pg.expect_download() as d2: await pg.click('#expR')
        rep=open(await (await d2.value).path()).read(); chk(rep.count('PASS')==12 and 'Граница' in rep, f"{t} отчёт проверки выгружается (12 пунктов PASS, граница вывода)")
        chk(not net, f"{t} сетевых запросов нет ({len(net)})"); chk(not errs, f"{t} ошибок страницы и консоли нет ({len(errs)}) {errs[:2]}")
        await b.close()
async def main():
    await suite('WebGL',PAGE,False); await suite('без WebGL',PAGE,True); await suite('без three.js','nothree.html',False)
asyncio.run(main())
log.append(f'ИТОГО: {sum(1 for l in log if l.startswith("OK"))} OK, {len(fails)} FAIL'); open('test_log.txt','w').write('\n'.join(log)+'\n'); print('\n'.join(log)); print(fails)
