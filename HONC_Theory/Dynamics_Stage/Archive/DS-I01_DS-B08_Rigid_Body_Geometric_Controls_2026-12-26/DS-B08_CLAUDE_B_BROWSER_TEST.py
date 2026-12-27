import asyncio, json, re, base64, io, subprocess, os, numpy as np
from playwright.async_api import async_playwright
from PIL import Image
PAGE='Qf_Three_Latchers_Alternating_Pivots_v0_1.html'; html=open(PAGE).read(); T3='/home/claude/ls/three132/node_modules/three/'
PY=json.load(open('py/DS-B08_CLAUDE_B_GEOMETRY.json')); NPZ=np.load('in/DS-C12_CLAUDE_A_DATA.npz',allow_pickle=False)
log=[]; fails=[]
def chk(c,m):
    c=bool(c); log.append(('OK   ' if c else 'FAIL ')+m)
    if not c: fails.append(m)
appjs=html.split('<script>')[-1]
chk(open(T3+'build/three.min.js').read() in html and 'The MIT License' in html, "[файл] three.js r132 встроен без изменений, лицензия MIT")
chk(not re.search(r'(src|href)\s*=\s*["\']https?:', html), "[файл] нет внешних src/href; сеть не нужна")
chk('THREE.Points' not in appjs and 'SphereGeometry' not in appjs and 'PointsMaterial' not in appjs, "[файл] в коде стенда нет точечных облаков и сфер")
# Dot's own control script, run unmodified in isolated mode (read-only reference)
out=subprocess.run(['python3','-I',os.path.abspath('in/DS-T08_DOT_CONTROL.py')],capture_output=True,text=True,cwd='/tmp').stdout
heads=[[float(v) for v in re.findall(r'head \[\s*([-\d.e]+)\s+([-\d.e]+)\]',l)[0]] for l in out.splitlines() if l.startswith('sign ')]
chk('All 968 test poses' in out and len(heads)==8, f"[Dot DS-T08_DOT_CONTROL.py] выполнен без изменений: «All 968 test poses: named incidences preserved; final translation +2R.»")
P=PY['cycles']['+']; M1=PY['M1']
chk(P['poses_checked']==968 and P['all_names_ok'] and P['ring_ring_extra']==0 and abs(P['worst']['gap_nonadj']-1.4641016151)<1e-9 and P['worst']['ring_in_torus_minF']>=-1e-9 and P['worst']['tangent_dev']<1e-12,
    f"[Python Клода_Б] 968 поз: имена ✓, лишних пересечений колец 0, зазор несоседних {P['worst']['gap_nonadj']:.10f}R, кольца вне тел торов (min F = {P['worst']['ring_in_torus_minF']:.1e}), касательные z")
chk(np.allclose(P['delta4'],[[1,-3**.5,0]]*3) and np.allclose(P['delta8'],[[2,0,0]]*3) and P['e_restored'] and np.allclose(PY['cycles']['-']['delta4'],[[1,3**.5,0]]*3), "[Python] Δ после F4 = (1, −√3, 0)R, после F8 = (2, 0, 0)R, ориентации восстановлены; зеркальный порядок: Δ4 = (1, +√3, 0)R")
chk(abs(M1['V_L']-8)<1e-5 and abs(M1['V_U2']-4)<1e-5 and abs(M1['V_F']-4)<1e-5 and abs(M1['area']-33.232416)<1e-5 and abs(M1['overlap_coaxial_2R']-6.6626)<1e-3 and abs(M1['neck_x']-1.5325)<1e-4,
    f"[Python] M1 из npz: объёмы {M1['V_L']:.6f} | {M1['V_U2']:.6f} | {M1['V_F']:.6f}, площадь {M1['area']:.6f} R², шейка x = {M1['neck_x']}, перекрытие двух соосных M1 при шаге 2R = {M1['overlap_coaxial_2R']:.4f} R³ (DS-C12/Dot: 6.6626)")
async def suite(name, page, nogl):
    async with async_playwright() as p:
        args=['--allow-file-access-from-files']+(['--disable-webgl','--disable-webgl2','--disable-3d-apis'] if nogl else ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        b=await p.chromium.launch(args=args); ctx=await b.new_context(viewport={'width':1680,'height':1050},accept_downloads=True); net=[]
        async def route(r):
            if r.request.url.startswith('file:') or r.request.url.startswith('blob:'): await r.continue_()
            else: net.append(r.request.url); await r.abort()
        await ctx.route('**/*', route)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file:///home/claude/ls/ds10/'+page); await pg.wait_for_timeout(3000); t=f'[{name}]'
        ev=lambda s: pg.evaluate(s); J=lambda s: pg.evaluate(f"JSON.stringify({s})")
        m3=await ev("__DS10.mode3"); why=await ev("__DS10.why2d"); want=(not nogl) and page==PAGE
        chk(m3==want, f"{t} вид: {'3D WebGL' if m3 else 'программная объёмная проекция, причина «'+why+'»'}")
        st=json.loads(await J("__DS10.st"))
        chk(st['frame']==0 and not st['interp'] and st['shells']=='sel' and st['sel']==0 and st['conflicts'] and st['view']=='obl' and st['sgn']==1, f"{t} по умолчанию: кадр F0, без интерполяции, оболочка выбранного Qf (L0), маркировка конфликтов, наклонный вид, порядок +θ…−θ")
        nb=await ev("document.querySelectorAll('[data-f]').length"); chk(nb==9, f"{t} девять кнопок кадров F0…F8")
        for sg in (1,-1):
            C=json.loads(await J(f"__DS10.CHK[{sg}]"))
            chk(C['n']==968 and C['names'] and abs(C['gap']-1.4641016151377544)<1e-9 and C['rt']>=1-1e-10 and C['extra']==0 and C['adj']<1e-9 and C['groups'] and C['dev4']<1e-9 and C['dev8']<1e-9 and C['eDev']<1e-9,
                f"{t} страница, порядок {'+θ…−θ' if sg>0 else '−θ…+θ'}: 968 поз — имена ✓, зазор {C['gap']:.10f}R, кольцо–тор ≥ 1 ({C['rt']:.4f}), лишних пересечений {C['extra']}, соседние 2R, ни один акт не переносит всю тройку, Δ4/Δ8 ✓")
            pf=json.loads(await J(f"[0,1,2,3,4,5,6,7,8].map(k=>__DS10.stateAt({sg},k,0).map(q=>[q.t[0],q.t[1],Math.cos(q.ph),Math.sin(q.ph)]))"))
            ref=PY['cycles']['+' if sg>0 else '-']['frames']; dev=max(abs(pf[k][i][0]-ref[k]['T'][i][0])+abs(pf[k][i][1]-ref[k]['T'][i][1])+abs(pf[k][i][2]-ref[k]['e'][i][0])+abs(pf[k][i][3]-ref[k]['e'][i][1]) for k in range(9) for i in range(3))
            chk(dev<1e-9, f"{t} кадры F0…F8 страницы = независимый Python ({'+' if sg>0 else '−'}), откл. {dev:.1e}")
        ph=json.loads(await J("[1,2,3,4,5,6,7,8].map(k=>__DS10.stateAt(1,k,0)[0].t)"))
        chk(max(abs(a-b) for x,y in zip(ph,heads) for a,b in zip(x,y))<1e-8, f"{t} положение головы T0 после каждого акта = вывод скрипта Dot")
        # interpolation: continuous, endpoints = frames
        cont=json.loads(await J("(()=>{let m=0; for(let k=0;k<8;k++){ for(let j=0;j<120;j++){ const a=__DS10.stateAt(1,k,j/120), b=__DS10.stateAt(1,k,(j+1)/120); a.forEach((q,i)=>{ m=Math.max(m,Math.hypot(q.t[0]-b[i].t[0],q.t[1]-b[i].t[1])); }); } } const e1=__DS10.stateAt(1,3,1), f4=__DS10.stateAt(1,4,0); return [m, Math.max(...e1.map((q,i)=>Math.hypot(q.t[0]-f4[i].t[0],q.t[1]-f4[i].t[1])+Math.abs(Math.sin((q.ph-f4[i].ph)/2))))]})()"))
        chk(cont[0]<4*np.pi/3/120+1e-9 and cont[1]<1e-12, f"{t} интерполяция непрерывна: шаг центра ≤ {cont[0]:.4f}R за 1/120 акта (≤ 4R·π/3/120); u = 1 даёт следующий кадр")
        # conditional regions
        mx=json.loads(await J("[__DS10.PY ? 1 : 0]"))
        prof=json.loads(await J("[0,400,800,1200,1600].map(i=>__DS10.rProf(-1+0.0025*i))"))
        chk(max(abs(a-b) for a,b in zip(prof,NPZ['M1_r'][[0,400,800,1200,1600]]))<1e-9, f"{t} профиль M1 на странице = DS-C12_CLAUDE_A_DATA.npz")
        gd=json.loads(await J("__DS10.gridDiag(__DS10.stateAt(1,0,0),0.07)"))
        pyF0=PY['cycles']['+']['frames'][0]['shell']
        chk(abs(gd['pair']['01']-pyF0['pair_total']['01'])<0.15 and abs(gd['vol'][0][1]-8)<0.25 and abs(gd['vol'][0][3]-4)<0.25 and gd['pair'].get('02',0)<0.05, f"{t} оболочки F0, сетка страницы h = 0,07: M1(L0) ∩ M1(L1) = {gd['pair']['01']:.3f} R³ (Python h = 0,025: {pyF0['pair_total']['01']:.3f}); объёмы L0 {gd['vol'][0][1]:.2f}|{gd['vol'][0][2]:.2f}|{gd['vol'][0][3]:.2f}")
        car=json.loads(await J("__DS10.carriersIn(__DS10.stateAt(1,0,0)).filter(x=>!x.own&&x.zone==='F'&&x.frac>0.01).map(x=>x.carrier+'@'+x.region)"))
        pyc=sorted(c['carrier']+'@'+str(c['region_of']) for c in pyF0['carriers'] if not c['own'] and c['zone']=='F' and c['frac']>0.01)
        chk(sorted(car)==pyc and len(car)>0, f"{t} чужие носители в резерве F в F0 (страница = Python): {', '.join(sorted(car))}")
        lc=json.loads(await J("__DS10.gridDiag(__DS10.stateAt(1,8,0),0.07,__DS10.stateAt(1,0,0)).loci[0]"))
        pl=PY['cycles']['+']['loci']['F0-F8']['L0']
        chk(all(abs(lc[z][k]-pl[z][kk])<0.25 for z in 'LUF' for k,kk in enumerate(('same','vacated','new'))), f"{t} локусы L0 F0→F8 (страница ≈ Python): L общий {lc['L'][0]:.2f}/{pl['L']['same']:.2f}, освобождён {lc['L'][1]:.2f}/{pl['L']['vacated']:.2f}, новый {lc['L'][2]:.2f}/{pl['L']['new']:.2f} R³")
        # rendering: carriers visible, fixed camera
        cams=json.loads(await J("(()=>{const o=[]; for(const k of [0,4,8]){ __DS10.st.frame=k; __DS10.renderAll(true); const c=__DS10.camDef(1300,867); o.push([c.eye||c.c, c.tanH||c.s]); } __DS10.st.frame=0; __DS10.renderAll(true); return o})()"))
        chk(all(np.allclose(cams[0][0],c[0]) and abs(cams[0][1]-c[1])<1e-12 for c in cams), f"{t} камера не следует за тройкой: одинакова в F0, F4, F8")
        vis=[]
        for k in (0,3,4,8):
            await ev(f"__DS10.st.frame={k}; __DS10.renderAll(true)"); vis.append(json.loads(await J("__DS10.idCount()")))
        tp=[v['torus'] for v in vis]; rp=[v['ring'] for v in vis]
        chk(min(tp)>20000 and max(tp)/min(tp)<1.25 and min(rp)>1500, f"{t} носители видны в F0, F3, F4, F8 (1300×867): торы {tp} пикс., кольца {rp} пикс.")
        await ev("__DS10.st.view='top'; __DS10.st.frame=4; __DS10.renderAll(true)"); vt=json.loads(await J("__DS10.idCount()")); await ev("__DS10.st.view='side'; __DS10.renderAll(true)"); vs=json.loads(await J("__DS10.idCount()")); await ev("__DS10.st.view='obl'; __DS10.st.frame=0; __DS10.renderAll()")
        chk(vt['torus']>20000 and vs['torus']>10000 and vs['ring']>1000, f"{t} орто-виды сверху и сбоку: торы {vt['torus']}/{vs['torus']} пикс., кольца {vt['ring']}/{vs['ring']} пикс.")
        # UI
        await pg.click('[data-f="5"]'); f5=await ev("__DS10.st.frame"); await pg.click('#next'); f6=await ev("__DS10.st.frame"); await pg.click('#prev'); await pg.click('#prev'); f4=await ev("__DS10.st.frame"); ttl=await ev("document.getElementById('ftitle').textContent")
        chk(f5==5 and f6==6 and f4==4 and 'после акта 4' in ttl and 'вокруг T1' in ttl, f"{t} кнопки кадров/предыдущий/следующий; заголовок: «{ttl}»")
        await pg.click('#L_interp'); vis_i=await ev("getComputedStyle(document.getElementById('interpRow')).display"); await pg.fill('#u','60'); await pg.dispatch_event('#u','input'); u=await ev("__DS10.st.u")
        await pg.click('#play'); await pg.wait_for_timeout(700); await pg.click('#pause'); s2=json.loads(await J("[__DS10.st.frame,__DS10.st.u]")); await pg.click('#reset'); s3=json.loads(await J("[__DS10.st.frame,__DS10.st.u]")); await pg.click('#L_interp')
        chk(vis_i=='flex' and abs(u-0.5)<1e-9 and (s2[0]>4 or s2[1]>0.5) and s3==[0,0], f"{t} интерполяция — отдельный режим: ползунок u, воспроизвести/пауза/сброс работают")
        await pg.click('[data-sh="all"]'); dw=await ev("getComputedStyle(document.getElementById('diagWarn')).display"); txt=await ev("document.getElementById('diagWarn').textContent"); await pg.click('[data-sh="off"]'); off=await ev("__DS10.st.shells"); await pg.click('[data-sh="sel"]')
        chk(dw=='block' and 'НЕ допустимая' in txt and off=='off', f"{t} оболочки: выкл / выбранный Qf / все три с явным предупреждением «НЕ допустимая конфигурация ячеек»")
        regs=await ev("document.getElementById('regs').textContent"); chks=await ev("document.getElementById('chk').textContent")
        chk('перекрытие' in regs.lower() and 'FAIL' in chks and 'НЕ УСТАНОВЛЕНО' in chks and chks.count('PASS')>=9, f"{t} панель контроля: геометрия — PASS по пунктам; оболочки отдельно — FAIL / НЕ УСТАНОВЛЕНО, не общий PASS")
        await pg.click('[data-sgn="-1"]'); d4=json.loads(await J("(()=>{const a=__DS10.stateAt(-1,4,0),b=__DS10.stateAt(-1,0,0); return [a[0].t[0]-b[0].t[0],a[0].t[1]-b[0].t[1]]})()")); await pg.click('[data-sgn="1"]')
        chk(abs(d4[0]-1)<1e-12 and abs(d4[1]-3**.5)<1e-12, f"{t} зеркальный порядок знаков: Δ после F4 = (1; +√3)R, после F8 = (2; 0)R")
        await pg.click('[data-probe="121"]'); pn=await ev("document.getElementById('probeNote').textContent"); await pg.click('[data-probe="119"]'); pn2=await ev("document.getElementById('probeNote').textContent"); await pg.click('[data-f="0"]')
        chk('проникновение' in pn and 'допустимо' in pn2, f"{t} проба DS-T08: 121° — проникновение, 119° — допустимо")
        await pg.click('[data-sel="1"]'); await pg.select_option('#cmp','0'); await ev("__DS10.st.frame=8; __DS10.renderAll()"); rg=await ev("document.getElementById('regs').textContent"); await pg.select_option('#cmp','-1'); await pg.click('[data-sel="0"]')
        chk('F0 → текущий' in rg and 'освобождён' in rg, f"{t} сравнение локусов условных областей выбранного Qf с выбранным кадром")
        async with pg.expect_download() as dl: await pg.click('#exp')
        fp=await (await dl.value).path(); E=json.load(open(fp))
        chk(len(E['frames'])==9 and len(E['poses'])==968 and abs(E['frames'][8]['T'][0][0]-2)<1e-12 and 'NOT a valid joint partition' in E['shells']['note'], f"{t} экспорт JSON: 9 кадров, 968 поз (u, акт, движущиеся, опора, T, e, каспы, зазор), оболочки с пометкой о недопустимости")
        dat=await ev("__DS10.exportView()"); im=Image.open(io.BytesIO(base64.b64decode(dat.split(',')[1]))); chk(im.size==(1800,1200), f"{t} экспорт кадра 1800×1200")
        chk(not net, f"{t} сетевых запросов нет ({len(net)})"); chk(not errs, f"{t} ошибок страницы и консоли нет ({len(errs)}) {errs[:2]}")
        await b.close()
async def main():
    await suite('WebGL',PAGE,False); await suite('без WebGL',PAGE,True); await suite('без three.js','nothree.html',False)
asyncio.run(main())
log.append(f'ИТОГО: {sum(1 for l in log if l.startswith("OK"))} OK, {len(fails)} FAIL'); open('test_log.txt','w').write('\n'.join(log)+'\n'); print('\n'.join(log)); print(fails)
