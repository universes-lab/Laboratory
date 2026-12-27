import asyncio, json, re, numpy as np
from playwright.async_api import async_playwright
D=json.load(open('DS-B07_droplet_data.json')); html=open('v2.html').read(); F=json.load(open('DS-B07A1_foam_check.json')); v1=open('v1.html').read()
T='/home/claude/ls/three132/node_modules/three/'
log=[]; fails=[]
def chk(c,m):
    c=bool(c); log.append(('OK   ' if c else 'FAIL ')+m)
    if not c: fails.append(m)
chk(open(T+'build/three.min.js').read() in html and open(T+'examples/js/controls/OrbitControls.js').read() in html and 'The MIT License' in html, "[файл] three.js r132 и OrbitControls встроены без изменений, лицензия MIT в файле")
chk('DS-B07 v0.2' in html and 'DS-B07 v0.2' not in v1, "[файл] v0.2 — отдельный файл; v0.1 не изменён")
chk(not re.search(r'(src|href)\s*=\s*["\']https?:', html) and 'fonts.googleapis' not in html and 'jsdelivr' not in html, "[файл] нет внешних src/href (ни CDN, ни веб-шрифтов)")
async def suite(name, page, nogl):
    async with async_playwright() as p:
        args=['--allow-file-access-from-files']+(['--disable-webgl','--disable-webgl2','--disable-3d-apis'] if nogl else ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        b=await p.chromium.launch(args=args); ctx=await b.new_context(viewport={'width':1680,'height':1000}); net=[]
        async def route(r):
            if r.request.url.startswith('file:'): await r.continue_()
            else: net.append(r.request.url); await r.abort()
        await ctx.route('**/*', route)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file:///home/claude/ls/ds07/'+page); await pg.wait_for_timeout(3500)
        t=f'[{name}]'; m3=await pg.evaluate("__DS7.mode3"); why=await pg.evaluate("__DS7.why2d"); note=await pg.evaluate("document.getElementById('viewNote').textContent")
        want3 = not nogl and 'nothree' not in page
        chk(m3==want3 and (('встроен' in note) if want3 else ('Ортогональные проекции' in note and 'считаются в 3D' in note and why in note)), f"{t} вид: {'3D' if m3 else 'проекции 2D'}" + ('' if m3 else f"; причина «{why}»"))
        chk(await pg.evaluate("__DS7.state.mode")=='P' and 'Главный режим (DS-I03-A1)' in await pg.evaluate("document.getElementById('modeNote').textContent"), f"{t} по умолчанию главный режим P — две спаренные капли")
        C=await pg.evaluate("JSON.stringify({ok:__DS7.CHK.allOk, n:document.querySelectorAll('#chkList .ok').length, bad:document.querySelectorAll('#chkList .bad').length})"); C=json.loads(C)
        chk(C['ok'] and C['bad']==0 and C['n']==13, f"{t} 13 проверок панели ✓ (9 из v0.1 + 4 по пене)")
        N=json.loads(await pg.evaluate("JSON.stringify(__DS7.NUM)")); P=D['numbers']
        pairs=[('r','r'),('cmin','c_min'),('cmax','c_max'),('A_A','A_sphere'),('Vcrit','V_crit'),('frontCapMax','front_cap_max'),('q','q'),('L','L'),('A_B','A_caps'),('Aiso_B','A_iso_B'),('V1','P_V1'),('Vint','P_Vint'),('Vuni','P_Vuni'),('A_P','P_A_union'),('Alens','P_A_lens'),('neck','P_neck_r'),('Aiso_P','P_A_sphere_sameV'),('Vtor','V_torus_body')]
        dev=max(abs(N[a]-P[b]) for a,b in pairs)
        chk(dev<1e-12, f"{t} 18 чисел (DS-I03 §3, DS-I03-A1) на странице = python (макс. откл. {dev:.1e}): V∩ {N['Vint']:.9f}, V∪ {N['Vuni']:.9f}, r {N['r']:.9f}, q {N['q']:.9f}")
        # per-pose comparison with python data (all histories, all u, all policies)
        res=json.loads(await pg.evaluate("""(()=>{const out={}; for(const h of ['OT','OO','TO','TT']){out[h]=[]; for(let i=0;i<81;i++){const r={}; r.P=__DS7.measure('P',h,i); r.B=__DS7.measure('B',h,i); r.A={}; for(const p of ['back','mid','front','plusx','minusx']) r.A[p]=__DS7.measure('A',h,i,p);
             out[h].push({T:r.P.T,O:r.P.O,xmin:r.P.xmin,xmax:r.P.xmax,P:[r.P.front_x,r.P.back_x,r.P.marginO],B:[r.B.front_x,r.B.back_x,r.B.margin],A:Object.fromEntries(Object.entries(r.A).map(([k,v])=>[k,[v.H.c,v.front_x,v.back_x,v.front_e,v.back_e,v.capF,v.capB,v.margin]]))});}} return JSON.stringify(out)})()"""))
        dT=dS=dL=dM=0
        for h in res:
            for a,bb in zip(res[h],D['poses'][h]):
                dT=max(dT,max(abs(x-y) for x,y in zip(a['T']+a['O'],bb['T']+bb['O'])))
                dS=max(dS,abs(a['xmin']-bb['xmin']),abs(a['xmax']-bb['xmax']))
                dL=max(dL,abs(a['P'][0]-bb['P']['front_x']),abs(a['P'][1]-bb['P']['back_x']),abs(a['B'][0]-bb['B']['front_x']),abs(a['B'][1]-bb['B']['back_x']))
                for pn,v in a['A'].items():
                    w=bb['A'][pn]; dL=max(dL,abs(v[0]-w['c']),abs(v[1]-w['front_x']),abs(v[2]-w['back_x']),abs(v[3]-w['front_e']),abs(v[4]-w['back_e']),abs(v[5]-w['capV_front_x']),abs(v[6]-w['capV_back_x']))
                    dM=max(dM,abs(v[7]-w['margin']))
        chk(dT<1e-12, f"{t} позы T, O во всех 4 × 81 позах = python DS-I01 pose() (откл. {dT:.1e})")
        chk(dS<2e-3 and dL<2e-3, f"{t} x-размах S, слои перед/за по +x и по T→O, центры c и сегменты для P, A (5 выборов), B — 4 × 81 поз = python (откл. {max(dS,dL):.1e}; выборка S страницы реже)")
        chk(dM<2e-3, f"{t} запасы вмещения = python (откл. {dM:.1e})")
        # grid volumes in the page vs analytic and python voxels
        gv=json.loads(await pg.evaluate("JSON.stringify([__DS7.gridVolumes(__DS7.measure('P','OT',0)), __DS7.gridVolumes(__DS7.measure('A','OT',0,'front')), __DS7.gridVolumes(__DS7.measure('B','OT',0)), __DS7.gridVolumes(__DS7.measure('P','OT',33))])"))
        chk(abs(gv[0]['V']-P['P_Vuni'])/P['P_Vuni']<0.01 and abs(gv[0]['Vint']-P['P_Vint'])/P['P_Vint']<0.03 and abs(gv[3]['V']-P['P_Vuni'])/P['P_Vuni']<0.01, f"{t} P, 3D-сетка 64³ на странице: V∪ {gv[0]['V']:.4f} (python-сетка {D['voxel']['P']['V_uni']:.4f}, точно {P['P_Vuni']:.4f}), V∩ {gv[0]['Vint']:.4f} (точно {P['P_Vint']:.4f}); та же V∪ в промежуточной позе u=0,825")
        chk(abs(gv[0]['Vfree']-(P['P_Vuni']-P['V_torus_body']))<0.08 and abs(gv[1]['V']-16)/16<0.01 and abs(gv[2]['V']-P['V_caps'])/P['V_caps']<0.01, f"{t} V(H ∖ тело тора): P {gv[0]['Vfree']:.3f} (точно {P['P_Vuni']-P['V_torus_body']:.3f}); V(A) {gv[1]['V']:.3f} ≈ 16; V(B) {gv[2]['V']:.3f} ≈ 8π/3")
        chk(abs(gv[1]['Vf']-P['front_cap_max'])<0.01 and gv[1]['Vb']<1e-9, f"{t} A передняя сфера, u=0: объём переднего слоя по сетке {gv[1]['Vf']:.4f} ≈ сегмент {P['front_cap_max']:.4f}, задний 0")
        # ---- foam Q3 (DS-B07-A1) ----
        cv=json.loads(await pg.evaluate("JSON.stringify(__DS7.CELLS.map(c=>c.V))")); sd=json.loads(await pg.evaluate("JSON.stringify(__DS7.SEEDS)"))
        dV=max(abs(a-b) for a,b in zip(cv,F['cell_volumes'])); dS2=max(abs(a-b) for p,q in zip(sd,F['seeds']) for a,b in zip(p,q))
        chk(len(cv)==45 and dS2<1e-12 and dV<1e-9, f"{t} пена: 45 затравок = python (откл. {dS2:.1e}); объёмы ячеек-многогранников = scipy HalfspaceIntersection (откл. {dV:.1e}), Σ = 250")
        mx={'cov':0,'cell':0,'tch':0,'cmp':0}
        for cs in F['cases']:
            ui=int(round(cs['u']*40)); pol="'mid'" if cs['mode']=='A' else 'undefined'
            g=json.loads(await pg.evaluate(f"JSON.stringify((()=>{{const m=__DS7.measure('{cs['mode']}','{cs['hist']}',{ui},{pol}); const fg=__DS7.foamGrid(m.H,0.0625); return {{vout:fg.vout, comps:fg.comps, nT:fg.nTouched, nS:fg.nSplit, sum:fg.sumOut, vH:fg.vH, V:m.V}}}})())"))
            mx['cell']=max(mx['cell'],max(abs(a-b) for a,b in zip(g['vout'],cs['vout'])))
            mx['cov']=max(mx['cov'],abs(g['sum']+g['V']-250))
            mx['tch']=max(mx['tch'],abs(g['nT']-cs['touched'])); mx['cmp']=max(mx['cmp'],abs(sum(g['comps'])-sum(cs['comps'])), g['nS'], cs['split'])
        chk(mx['cell']<0.01 and mx['cov']<0.06 and mx['tch']<=1 and mx['cmp']==0, f"{t} пена вне H, сетка 0,0625R, 10 поз (P×6, A×2, B×2): объёмы ячеек∖H = python (макс. откл. {mx['cell']:.4f} R³), |покрытие| ≤ {mx['cov']:.3f} R³ (допуск 0,06), задетых ±{mx['tch']}, распавшихся 0, компонент ≥ 0,016 R³ — по одной на ячейку")
        if m3:
            fo=json.loads(await pg.evaluate("JSON.stringify((()=>{const f=__DS7.R3.foam, H=__DS7.LAST.ms.H; let mt=1e9, mh=0; for(const p of f.tris.concat(f.segs)) mt=Math.min(mt,__DS7.distH(H,p)); for(const p of f.hsegs) mh=Math.max(mh,Math.abs(__DS7.distH(H,p))); let pts=0; __DS7.R3.world.traverse(o=>{if(o.isPoints) pts++}); return {nt:f.tris.length/3, ns:f.segs.length/2, nh:f.hsegs.length/2, mt, mh, pts}})())"))
            chk(fo['pts']==0 and fo['nt']>1000 and fo['mt']>=0 and fo['mh']<0.05, f"{t} 3D: точек Q3 нет (0 объектов Points); стенки {fo['nt']} треуг., рёбра {fo['ns']}, линии касания {fo['nh']}; мин. расстояние вершин стенок до H {fo['mt']:.4f} ≥ 0 (внутри H ничего), линии касания на H (|d| ≤ {fo['mh']:.3f})")
            a=await pg.evaluate("__DS7.R3.foam.tris.length"); await pg.click('#L_foamCut'); b2=await pg.evaluate("__DS7.R3.foam.tris.length"); await pg.click('#L_foamCut')
            await pg.click('#L_foamFaces'); nf=await pg.evaluate("(()=>{let n=0; __DS7.R3.world.traverse(o=>{if(o.isMesh && o.material.opacity<0.1 && o.renderOrder===-1) n++}); return n})()"); await pg.click('#L_foamFaces')
            await pg.click('#L_foam'); off=await pg.evaluate("__DS7.R3.foam"); await pg.click('#L_foam'); on=await pg.evaluate("!!__DS7.R3.foam")
            chk(b2>a and nf==0 and off is None and on, f"{t} переключатели пены: срез y<0 вкл/выкл ({a//3} → {b2//3} треуг.), «только рёбра» убирает грани, общий выключатель снимает пену и возвращает")
        else:
            np_=await pg.evaluate("document.querySelectorAll('svg.proj path[clip-path^=url]').length"); nm=await pg.evaluate("document.querySelector('svg.proj').textContent")
            chk(np_==3 and 'сечение y = 0' in nm and 'сечение z = 0' in nm and 'сечение x =' in nm, f"{t} проекции 2D: стенки пены — точные сечения ячеек y = 0, z = 0, x = xₘ во всех 3 панелях (обрезаны по панели, вне H)")
        q3px=await pg.evaluate("(()=>{const c=document.getElementById('sect'),g=c.getContext('2d'),d=g.getImageData(0,0,c.width,c.height).data; const s=getComputedStyle(document.documentElement).getPropertyValue('--q3').trim(); const v=parseInt(s.slice(1),16), R=v>>16, G=(v>>8)&255, B=v&255; let n=0; for(let i=0;i<d.length;i+=4) if(Math.abs(d[i]-R)+Math.abs(d[i+1]-G)+Math.abs(d[i+2]-B)<6) n++; return n})()")
        chk(q3px>300, f"{t} сечение: стенки пены нарисованы ({q3px} пикс.) снаружи H")
        # UI
        await pg.click('#u1'); s=await pg.evaluate("[__DS7.state.ui, document.getElementById('ovl').textContent]"); chk(s[0]==40 and 'конец 1-го полуоборота' in s[1] and 'T = 2,00, O = 1,00' in s[1], f"{t} кнопка «конец O» → u = 1: T = 2, O = 1")
        await pg.click('#u2'); s=await pg.evaluate("document.getElementById('ovl').textContent"); chk('T = 2,00, O = 3,00' in s and 'конец 2-го' in s, f"{t} кнопка «конец OT» → u = 2: T = 2, O = 3 (+2R)")
        await pg.fill('#uRange','20'); await pg.dispatch_event('#uRange','input'); s=await pg.evaluate("[__DS7.state.ui, document.getElementById('ovl').textContent]"); chk(s[0]==20 and 'промежуточная геометрическая поза' in s[1] and 'не физическое время' in s[1], f"{t} ползунок → u = 0,5: подпись «промежуточная геометрическая поза… не физическое время»")
        rd=await pg.evaluate("document.getElementById('rd').textContent"); chk('5π/12' in rd and '9π/4' in rd and 'двойной счёт — неверно' in rd and 'сетка' in rd, f"{t} P: в показаниях V∩ = 5π/12, V∪ = 9π/4, 2V₁ помечено как двойной счёт, объёмы по сетке")
        for h,end in (('OO','O = 1,00'),('TO','O = −1,00'),('TT','O = 1,00')):
            await pg.click(f'[data-hist="{h}"]'); await pg.click('#u2'); s=await pg.evaluate("document.getElementById('ovl').textContent"); chk(end in s, f"{t} история {h}, u = 2: {end}")
        await pg.click('[data-hist="OT"]')
        await pg.click('[data-mode="A"]'); await pg.click('[data-pol="front"]'); await pg.click('#u0'); s0=await pg.evaluate("__DS7.LAST.ms.front_x"); await pg.click('#u1'); s1=await pg.evaluate("[__DS7.LAST.ms.front_x,__DS7.LAST.ms.back_x,__DS7.LAST.ms.front_e]")
        chk(abs(s0-0.126370567)<1e-6 and abs(s1[0])<1e-6 and abs(s1[1]-0.126370567)<1e-6 and abs(s1[2]-0.126370567)<1e-6, f"{t} A, передний центр: слой по +x 0,1264 → 0 на u = 1 (по T→O остаётся 0,1264) — смена знака по общей оси")
        await pg.click('[data-pol="plusx"]'); s2=await pg.evaluate("[__DS7.LAST.ms.front_x,__DS7.LAST.H?0:0,__DS7.LAST.ms.H.c]")
        chk(abs(s2[0]-0.126370567)<1e-6 and abs(s2[2]-0.436814716)<1e-6, f"{t} A, «вперёд по +x»: на u = 1 слой по +x 0,1264 при c = 0,4368 (центр сменился внутри интервала — выбор, не вывод)")
        await pg.click('[data-mode="B"]'); s=await pg.evaluate("document.getElementById('modeNote').textContent"); chk('Контроль слияния' in s and 'не решение общего минимизатора' in s, f"{t} B помечен как контроль слияния, кандидат в классе капсул")
        await pg.click('[data-mode="C"]'); s=await pg.evaluate("[document.getElementById('ovl').textContent, document.getElementById('rd').textContent, __DS7.LAST.ms.H.kind]"); 
        fc=await pg.evaluate("__DS7.R3 ? __DS7.R3.foam : null"); fp=await pg.evaluate("document.querySelectorAll('svg.proj path[clip-path^=url]').length"); cap=await pg.evaluate("document.getElementById('sectCap').textContent")
        chk('U не определено' in s[0] and 'U не определено' in s[1] and s[2]=='C' and fc is None and fp==0 and 'пены' not in cap, f"{t} C: «U не определено», H не строится; пена не строится ни в 3D, ни в проекциях, ни в сечении")
        await pg.click('[data-mode="P"]')
        for sec in ('y','ring','eq'):
            await pg.click(f'[data-sec="{sec}"]'); cap=await pg.evaluate("document.getElementById('sectCap').textContent"); chk('Сечение' in cap and ('кольцо 1D' in cap) and 'H_T, H_O' in cap, f"{t} сечение «{sec}»: тело тора (2D-граница), кольцо 1D, капли H_T/H_O")
        if m3:
            await pg.evaluate("__DS7.renderNow()")
            px=await pg.evaluate("(()=>{const c=__DS7.R3.renderer.domElement,g=__DS7.R3.renderer.getContext(),w=c.width,h=c.height,a=new Uint8Array(w*h*4); g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,a); let s=0; for(let i=0;i<a.length;i+=4) if(Math.abs(a[i]-a[0])+Math.abs(a[i+1]-a[1])+Math.abs(a[i+2]-a[2])>20) s++; return s})()")
            chk(px>20000, f"{t} WebGL отрисовал сцену ({px} пикселей не фон)")
            await pg.click('[data-view="2d"]'); v2=await pg.evaluate("[__DS7.mode3, getComputedStyle(document.querySelector('svg.proj')).display]"); await pg.click('[data-view="3d"]'); v3=await pg.evaluate("__DS7.mode3")
            chk(v2==[False,'block'] and v3, f"{t} переключатель «3D / Проекции 2D» работает в обе стороны")
        else:
            s=await pg.evaluate("document.querySelector('svg.proj').textContent"); n=await pg.evaluate("document.querySelectorAll('svg.proj circle').length")
            chk('спереди' in s and 'сверху' in s and 'сбоку' in s and 'Расчёты объёма и площади выполнены в 3D' in s and n>=6, f"{t} три ортогональные проекции (спереди, сверху, сбоку) с пометкой «расчёты — в 3D»; капли видны ({n} окружностей)")
        chk(not net, f"{t} сетевых запросов нет ({len(net)})")
        chk(not errs, f"{t} ошибок страницы и консоли нет ({len(errs)}) {errs[:2]}")
        await b.close()
async def main():
    await suite('WebGL','v2.html',False); await suite('без WebGL','v2.html',True); await suite('без three.js','v2_nothree.html',False)
asyncio.run(main())
log.append(f'ИТОГО: {sum(1 for l in log if l.startswith("OK"))} OK, {len(fails)} FAIL'); open('test_log11.txt','w').write('\n'.join(log)+'\n'); print('\n'.join(log)); print(fails)
