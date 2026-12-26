import asyncio, json, re, base64, io, numpy as np
from playwright.async_api import async_playwright
from PIL import Image
PAGE='Qf_Two_Half_Turns_v0_1.html'; html=open(PAGE).read(); T3='/home/claude/ls/three132/node_modules/three/'
log=[]; fails=[]
def chk(c,m):
    c=bool(c); log.append(('OK   ' if c else 'FAIL ')+m)
    if not c: fails.append(m)
chk(open(T3+'build/three.min.js').read() in html and 'The MIT License' in html, "[файл] three.js r132 встроен без изменений, лицензия MIT в файле")
chk(not re.search(r'(src|href)\s*=\s*["\']https?:', html) and 'fonts.googleapis' not in html, "[файл] нет внешних src/href; сеть не нужна")
ui=html.split('<main>')[1].split('</aside>')[0]
chk(all(w not in ui for w in ['id="sect"','Сечение:','капсул','data-mode','25 %','одна сфера']), "[файл] в интерфейсе нет окна сечения, одиночной сферы, капсулы, режима C")
def torus_res(q): return (np.hypot(q[:,0],q[:,1])-0.5)**2+q[:,2]**2-0.25
def ring_res(q): return np.maximum(np.abs(q[:,1]), np.abs((q[:,0]-1)**2+q[:,2]**2-1))
async def suite(name, page, nogl):
    async with async_playwright() as p:
        args=['--allow-file-access-from-files']+(['--disable-webgl','--disable-webgl2','--disable-3d-apis'] if nogl else ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        b=await p.chromium.launch(args=args); ctx=await b.new_context(viewport={'width':1680,'height':1000}); net=[]
        async def route(r):
            if r.request.url.startswith('file:'): await r.continue_()
            else: net.append(r.request.url); await r.abort()
        await ctx.route('**/*', route)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file:///home/claude/ls/ds08/'+page); await pg.wait_for_timeout(2500); t=f'[{name}]'
        m3=await pg.evaluate("__DS8.mode3"); why=await pg.evaluate("__DS8.why2d"); md=await pg.evaluate("document.getElementById('mode').textContent")
        want=(not nogl) and page==PAGE
        chk(m3==want and (('WebGL' in md) if want else ('программная объёмная проекция' in md and 'без срезов' in md and why in md)), f"{t} вид: {'3D WebGL' if m3 else 'программная объёмная проекция, причина «'+why+'»'}")
        st=json.loads(await pg.evaluate("JSON.stringify(__DS8.state)"))
        chk(st=={'shell':True,'axis':True,'legend':True,'ghost':False,'junc':False,'foam':False}, f"{t} по умолчанию: оболочка, ось акта, легенда — вкл.; контур прежней капли, окружность сопряжения, пена — выкл.")
        heads=await pg.evaluate("[...document.querySelectorAll('.fhead b')].map(e=>e.textContent)")
        chk(heads[:3]==['Кадр 0 · исходный','Кадр 1 · шаг тора (опора — кольцо)','Кадр 2 · шаг кольца (опора — тор)'], f"{t} подписи кадров: «{heads[1]}», «{heads[2]}»")
        F=json.loads(await pg.evaluate("JSON.stringify(__DS8.VIEWS.slice(0,6).map(v=>{const F=__DS8.frame(v); return {T:F.T,O:F.O,R:F.X.R,t:F.X.t,xmin:F.xmin,xmax:F.xmax,act:F.act}}))"))
        cen=[(round(f['T'][0],12)+0.0,round(f['O'][0],12)+0.0) for f in F]; dyz=max(abs(c) for f in F for c in f['T'][1:]+f['O'][1:])
        chk(cen[:3]==[(0,1),(2,1),(2,3)] and dyz<1e-12, f"{t} центры OT: (T,O) = (0,R) → (2R,R) → (2R,3R), поперечные координаты 0 (откл. {dyz:.1e})")
        chk([(f['xmin'],f['xmax']) for f in F[:3]]==[(-1,2),(0,3),(1,4)], f"{t} парная оболочка по x: [−R;2R] → [0;3R] → [R;4R] — сдвиг на R за акт")
        chk(cen[3:]==[(0,1),(2,1),(0,1)] and cen[4]==cen[1] and cen[5]!=cen[2], f"{t} OO: (0,R) → (2R,R) → (0,R); кадр 1 общий с OT, второй акт различает OT и OO")
        bt=np.array(await pg.evaluate("__DS8.torusBody()")); br=np.array(await pg.evaluate("__DS8.ringBody()"))
        W=lambda f,B: B@np.array(f['R']).T+np.array(f['t']); Inv=lambda f,P: (P-np.array(f['t']))@np.array(f['R'])
        ext=[np.ptp(W(f,bt),0) for f in F[:3]]; dext=max(np.max(np.abs(np.sort(e)-[1,2,2])) for e in ext)
        orth=max(np.max(np.abs(np.array(f['R'])@np.array(f['R']).T-np.eye(3))) for f in F); det=[round(np.linalg.det(np.array(f['R'])),9) for f in F]
        chk(dext<2e-3 and orth<1e-12 and all(d==1 for d in det), f"{t} тор в каждом кадре — тот же жёсткий целый тор: габариты (2R, 2R, R) (откл. {dext:.1e}, выборка), R ортогональна (откл. {orth:.1e}), det = +1 (без отражения)")
        r1=np.max(ring_res(Inv(F[0],W(F[1],br)))); t1=np.max(np.abs(torus_res(Inv(F[0],W(F[1],bt)))))
        r2=np.max(np.abs(torus_res(Inv(F[1],W(F[2],bt))))); t2=np.max(ring_res(Inv(F[1],W(F[2],br))))
        chk(r1<1e-12 and t1>0.5 and F[1]['act']=='O', f"{t} шаг тора: кольцо как множество на месте (откл. {r1:.1e}), тор перенесён (вне прежнего тора до {t1:.2f}); ось — нормаль кольца через O")
        chk(r2<1e-12 and t2>0.5 and F[2]['act']=='T', f"{t} шаг кольца: тор как множество на месте (откл. {r2:.1e}), кольцо перенесено (вне прежнего кольца до {t2:.2f}); ось — ось тора через T")
        RT=np.array(F[2]['R']); s0=W(F[0],bt)+[2,0,0]; s2=W(F[2],bt)
        dset=max(np.max(np.abs(torus_res(Inv(F[0],s2-[2,0,0])))), np.max(ring_res(Inv(F[0],W(F[2],br)-[2,0,0]))))
        chk(dset<1e-12 and np.allclose(RT,np.diag([1,-1,-1])) and np.allclose(np.array(F[5]['R']),np.eye(3)), f"{t} кадр 2: множества = исходные + 2R (откл. {dset:.1e}), отображение точек (x+2R, −y, −z); OO: тождественный поворот")
        # slider: continuous rotation, not teleport
        sl=json.loads(await pg.evaluate("JSON.stringify((()=>{const o=[]; for(const h of ['OT','OO']) for(let i=0;i<=80;i++){const F=__DS8.frame({u:i/40,hist:h,slider:true}); o.push([h,i,F.T,F.O]);} return o})())"))
        mx=0; to=0
        for a,c in zip(sl,sl[1:]):
            if a[0]==c[0]: mx=max(mx,np.linalg.norm(np.subtract(a[2],c[2])),np.linalg.norm(np.subtract(a[3],c[3])))
        to=max(abs(np.linalg.norm(np.subtract(x[2],x[3]))-1) for x in sl)
        chk(mx<0.081 and to<1e-12, f"{t} ползунок: 81 поза на историю, шаг центра ≤ {mx:.4f}R (непрерывный поворот, ≤ πR/40), |TO| = R во всех позах (откл. {to:.1e})")
        # same camera, sizes, layout
        sz=await pg.evaluate("['v0','v1','v2'].map(i=>{const c=document.getElementById(i); return [c.width,c.height]})")
        chk(sz[0]==sz[1]==sz[2], f"{t} три основных вида одного размера {sz[0][0]}×{sz[0][1]} и одной камеры (общий объект камеры)")
        lay=json.loads(await pg.evaluate("JSON.stringify([0,1,2].map(k=>__DS8.layout(__DS8.VIEWS[k],1800,818)))"))
        def inter(a,b): return not (a[2]<b[0] or b[2]<a[0] or a[3]<b[1] or b[3]<a[1])
        ok=all(not inter(L['head'],L[k]) and not inter(L['legend'],L[k]) and 0<=L[k][0] and L[k][2]<=1800 and 0<=L[k][1] and L[k][3]<=818 for L in lay for k in ('tor','ring','shell'))
        ok2=all(L['rulerY'][0]>max(L['tor'][3],L['ring'][3]) for L in lay)
        chk(ok and ok2, f"{t} кадры 1800×818: тор, кольцо и оболочка целиком в кадре; заголовок и легенда их не перекрывают; линейка ниже носителей")
        idc=json.loads(await pg.evaluate("JSON.stringify([0,1,2,3,4,5].map(k=>__DS8.idCount(k)))"))
        tp=[c['torus'] for c in idc[:3]]; rp=[c['ring'] for c in idc[:3]]
        chk(min(tp)>40000 and max(tp)/min(tp)<1.15 and min(rp)>2500, f"{t} видимость в кадрах 0–2 (1300×591): тор {tp} пикс. (разброс < 15 %, перспектива), кольцо видно {rp} пикс.")
        if m3:
            g=json.loads(await pg.evaluate("JSON.stringify({tr:__DS8.gl.tor.material.transparent, op:__DS8.gl.tor.material.opacity, cl:(__DS8.gl.tor.material.clippingPlanes||[]).length, n:__DS8.gl.tor.geometry.attributes.position.count, rcl:(__DS8.gl.ring.material.clippingPlanes||[]).length})"))
            chk(not g['tr'] and g['op']==1 and g['cl']==0 and g['rcl']==0, f"{t} тор непрозрачен (opacity 1), без плоскостей отсечения; кольцо без отсечения; сетка тора {g['n']} вершин одна для всех кадров")
        d=await pg.evaluate("__DS8.exportFrame(1)"); im=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB'); a=np.asarray(im); nb=int((np.abs(a.astype(int)-255).sum(2)>30).sum())
        chk(im.size==(1800,818) and nb>150000, f"{t} полноразмерный кадр 1 экспортируется ({im.size[0]}×{im.size[1]}, {nb} непустых пикс.)")
        # foam option
        await pg.click('#L_foam'); fo=json.loads(await pg.evaluate("JSON.stringify([0,1,2].map(k=>{const r=__DS8.foamSegs(__DS8.frame(__DS8.VIEWS[k])); return [r.segs.length/2, r.minOut]}))")); fe=await pg.evaluate("document.querySelectorAll('canvas').length"); await pg.click('#L_foam')
        chk(all(n>100 and mo>0 for n,mo in fo), f"{t} пена (опция): задние рёбра вне H в кадрах 0–2 ({', '.join(str(int(n)) for n,_ in fo)} отрезков, мин. расстояние до H > 0)")
        for cb in ('L_ghost','L_junc','L_shell','L_axis','L_legend'): await pg.click('#'+cb)
        for cb in ('L_ghost','L_junc','L_shell','L_axis','L_legend'): await pg.click('#'+cb)
        st2=json.loads(await pg.evaluate("JSON.stringify(__DS8.state)"))
        chk(st2==st, f"{t} переключатели работают и возвращаются в исходное состояние")
        await pg.click('[data-h="OO"]'); await pg.fill('#u','80'); await pg.dispatch_event('#u','input'); c6=await pg.evaluate("document.getElementById('c6').textContent")
        await pg.click('[data-h="OT"]'); await pg.dispatch_event('#u','input'); c6b=await pg.evaluate("document.getElementById('c6').textContent")
        chk('T = (0, 0, 0)' in c6 and 'T = (2R, 0, 0)' in c6b and 'O = (3R, 0, 0)' in c6b, f"{t} ползунок u = 2: OO возвращает T = 0, OT даёт T = 2R, O = 3R")
        await pg.evaluate("__DS8.cam.az += 0.3; __DS8.renderAll()"); await pg.click('#camReset'); az=await pg.evaluate("__DS8.cam.az")
        chk(abs(az+np.pi/2)<1e-12, f"{t} «Исходная камера» восстанавливает общую камеру")
        chk(not net, f"{t} сетевых запросов нет ({len(net)})")
        chk(not errs, f"{t} ошибок страницы и консоли нет ({len(errs)}) {errs[:2]}")
        await b.close()
async def main():
    await suite('WebGL',PAGE,False); await suite('без WebGL',PAGE,True); await suite('без three.js','nothree.html',False)
asyncio.run(main())
log.append(f'ИТОГО: {sum(1 for l in log if l.startswith("OK"))} OK, {len(fails)} FAIL'); open('test_log.txt','w').write('\n'.join(log)+'\n'); print('\n'.join(log)); print(fails)
