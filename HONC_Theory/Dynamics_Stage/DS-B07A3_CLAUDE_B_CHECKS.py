import asyncio, json, re, base64, io, numpy as np
from playwright.async_api import async_playwright
from PIL import Image
from scipy.integrate import quad
PAGE='Qf_Disjoint_Cells_v0_1.html'; html=open(PAGE).read(); T3='/home/claude/ls/three132/node_modules/three/'
log=[]; fails=[]
def chk(c,m):
    c=bool(c); log.append(('OK   ' if c else 'FAIL ')+m)
    if not c: fails.append(m)
# independent python profile (DS-I04 §2)
s=1.1; A=6/np.pi-s; b,c,d=np.linalg.solve(np.array([[4,8,16],[1/3,1/4,1/5],[7/3,15/4,31/5]]),np.array([-s,4/np.pi-s,4/np.pi-s]))
qL=lambda t: s*(t-t*t/4)+A*t*(2-t)**2; qR=lambda t: s+b*t*t+c*t**3+d*t**4
def qx(xx): xx=np.asarray(xx,float); return np.where((xx<-1)|(xx>3),-1,np.where(xx<=1,qL(np.clip(xx+1,0,2)),qR(np.clip(xx-1,0,2))))
appjs=html.split('<script>')[-1]
chk(open(T3+'build/three.min.js').read() in html and 'The MIT License' in html, "[файл] three.js r132 встроен без изменений, лицензия MIT в файле")
chk(not re.search(r'(src|href)\s*=\s*["\']https?:', html) and 'fonts.googleapis' not in html, "[файл] нет внешних src/href; сеть не нужна")
ui=html.split('<main>')[1].split('</aside>')[0]
chk('SphereGeometry' not in appjs and 'requestAnimationFrame' not in appjs and 'type="range"' not in ui and 'data-h=' not in ui and 'id="sect"' not in ui, "[файл] нет сфер-капель, контроля OO, ползунка/анимации промежуточных поз, окна сечения")
chk(abs(A-0.809859317102744)<1e-14 and abs(b-0.474296585513720)<1e-12 and abs(c-0.350703414486280)<1e-12 and abs(d+0.362675853621570)<1e-12, f"[python] коэффициенты DS-I04 §2 воспроизведены: A {A:.15f}, b {b:.15f}, c {c:.15f}, d {d:.15f}")
VL=np.pi*quad(qL,0,2)[0]; VRU=np.pi*quad(qR,0,1)[0]; VRF=np.pi*quad(qR,1,2)[0]
chk(abs(VL-8)<1e-12 and abs(VRU-4)<1e-12 and abs(VRF-4)<1e-12, f"[python] объёмы (scipy quad): V(L) = {VL:.12f}, U в R = {VRU:.12f}, F = {VRF:.12f}; U = 12, H = 16")
t=np.linspace(0,2,200001); dL=lambda t: s*(1-t/2)+A*((2-t)**2-2*t*(2-t)); dR=lambda t: 2*b*t+3*c*t*t+4*d*t**3
chk(qL(t).min()>=-1e-15 and qR(t).min()>=-1e-14 and abs(qL(2)-s)<1e-15 and abs(qR(0)-s)<1e-15 and abs(dL(2))<1e-15 and abs(dR(0))<1e-15 and abs(qR(2))<1e-14, f"[python] q ≥ 0 на обеих лопастях, q_L(0) = q_R(2) = 0, шейка C¹: q = s = 1,1, q' = 0 (радиус шейки {np.sqrt(s):.4f}R)")
w=np.linspace(0,2,200001); br=(s/2+(s/4-1)*w+A*w*w).min(); cr=min(b, b+c+d)
chk(br>0.38 and cr>0 and (A*1-s/4)>0, f"[python] неравенства вмещения DS-I04: min скобки {br:.4f} > 0,38; b + ct + dt² ≥ {cr:.4f} > 0; A·t − s/4 > 0 при t ≥ 1")
def torus_res(q): return (np.hypot(q[:,0],q[:,1])-0.5)**2+q[:,2]**2-0.25
def ring_res(q): return np.maximum(np.abs(q[:,1]), np.abs((q[:,0]-1)**2+q[:,2]**2-1))
async def suite(name, page, nogl):
    async with async_playwright() as p:
        args=['--allow-file-access-from-files']+(['--disable-webgl','--disable-webgl2','--disable-3d-apis'] if nogl else ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        bro=await p.chromium.launch(args=args); ctx=await bro.new_context(viewport={'width':1680,'height':1000}); net=[]
        async def route(r):
            if r.request.url.startswith('file:'): await r.continue_()
            else: net.append(r.request.url); await r.abort()
        await ctx.route('**/*', route)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('file:///home/claude/ls/ds09/'+page); await pg.wait_for_timeout(2500); t_=f'[{name}]'
        m3=await pg.evaluate("__DS9.mode3"); why=await pg.evaluate("__DS9.why2d"); md=await pg.evaluate("document.getElementById('mode').textContent")
        want=(not nogl) and page==PAGE
        chk(m3==want and (('WebGL' in md) if want else ('программная объёмная проекция' in md and 'без срезов' in md and why in md)), f"{t_} вид: {'3D WebGL' if m3 else 'программная объёмная проекция, причина «'+why+'»'}")
        st=json.loads(await pg.evaluate("JSON.stringify(__DS9.state)")); chk(st=={'shell':True,'axis':True,'legend':True}, f"{t_} по умолчанию: оболочка с ячейками, ось акта, легенда")
        heads=await pg.evaluate("[...document.querySelectorAll('.fhead b')].map(e=>e.textContent)")
        chk(heads==['Кадр 0 · исходный','Кадр 1 · шаг тора (опора — кольцо)','Кадр 2 · шаг кольца (опора — тор)'], f"{t_} три кадра: «{heads[1]}», «{heads[2]}»")
        co=json.loads(await pg.evaluate("JSON.stringify(__DS9.coef)")); V=json.loads(await pg.evaluate("JSON.stringify(__DS9.VOL)"))
        chk(max(abs(co['A']-A),abs(co['b']-b),abs(co['c']-c),abs(co['d']-d))<1e-13 and abs(V['L']-8)<1e-9 and abs(V['RU']-4)<1e-9 and abs(V['RF']-4)<1e-9 and abs(V['U']-12)<1e-9 and abs(V['H']-16)<1e-9 and V['LR']==0,
            f"{t_} страница: коэффициенты = python (откл. < 1e−13); V(L) {V['L']:.9f}, V(R) {V['R']:.9f} = U {V['RU']:.6f} + F {V['RF']:.6f}; U {V['U']:.6f}, H {V['H']:.6f}, V(L∩R) = 0")
        xs=np.linspace(-1,3,4001); qp=np.array(await pg.evaluate(f"{json.dumps(xs.tolist())}.map(x=>__DS9.qx(x))"))
        chk(np.max(np.abs(qp-np.maximum(qx(xs),0)))<1e-12, f"{t_} профиль q(x) на странице = python на 4001 точке (откл. {np.max(np.abs(qp-np.maximum(qx(xs),0))):.1e})")
        F=json.loads(await pg.evaluate("JSON.stringify(__DS9.VIEWS.map(v=>{const F=__DS9.frame(v); return {T:F.T,O:F.O,R:F.X.R,t:F.X.t,k:F.k,xmin:F.xmin,xmax:F.xmax,joint:F.joint,uf:F.uf,act:F.act}}))"))
        cen=[(round(f['T'][0],12)+0.0,round(f['O'][0],12)+0.0) for f in F]
        chk(cen==[(0,1),(2,1),(2,3)] and [f['k'] for f in F]==[0,1,2], f"{t_} центры (T,O) = (0,R) → (2R,R) → (2R,3R); k = 0, 1, 2")
        chk([(f['xmin'],f['joint'],f['uf'],f['xmax']) for f in F]==[(-1,1,2,3),(0,2,3,4),(1,3,4,5)], f"{t_} ячейки: L [k−1; k+1], R [k+1; k+3], стык x = 1+k, F (2+k; 3+k] — H сдвигается на R за акт, ячейки не пересекаются")
        bt=np.array(await pg.evaluate("__DS9.torusBody()")); brg=np.array(await pg.evaluate("__DS9.ringBody()"))
        W=lambda f,B: B@np.array(f['R']).T+np.array(f['t']); Inv=lambda f,P: (P-np.array(f['t']))@np.array(f['R'])
        mg=[]; fx=[]
        for f in F:
            P=np.vstack([W(f,bt),W(f,brg)]); mg.append(np.min(qx(P[:,0]-f['k'])-(P[:,1]**2+P[:,2]**2))); fx.append(P[:,0].max()-f['uf'])
        cm=json.loads(await pg.evaluate("JSON.stringify(__DS9.VIEWS.map(v=>__DS9.containment(v)))"))
        chk(min(mg)>-1e-12 and max(fx)<1e-12 and min(c_['margin'] for c_ in cm)>-1e-12 and max(c_['xmax']-c_['uf'] for c_ in cm)<1e-12,
            f"{t_} вмещение S ⊂ U во всех 3 кадрах: min(q − y² − z²) = {min(mg):.1e} (python), {min(c_['margin'] for c_ in cm):.1e} (страница) — касание; max x(S) − (2+k) = {max(fx):.1e}: F ∩ S = ∅")
        r1=np.max(ring_res(Inv(F[0],W(F[1],brg)))); t1=np.max(np.abs(torus_res(Inv(F[0],W(F[1],bt)))))
        r2=np.max(np.abs(torus_res(Inv(F[1],W(F[2],bt))))); t2=np.max(ring_res(Inv(F[1],W(F[2],brg))))
        chk(r1<1e-12 and t1>0.5 and r2<1e-12 and t2>0.5 and [f['act'] for f in F]==[None,'O','T'], f"{t_} шаг тора: кольцо как множество на месте ({r1:.1e}); шаг кольца: тор как множество на месте ({r2:.1e}); перенесённый носитель — вне прежнего места")
        ext=[np.ptp(W(f,bt),0) for f in F]; dext=max(np.max(np.abs(np.sort(e)-[1,2,2])) for e in ext); det=[round(np.linalg.det(np.array(f['R'])),9) for f in F]
        chk(dext<2e-3 and all(x==1 for x in det), f"{t_} тор целый и жёсткий во всех кадрах: габариты (2R, 2R, R), det = +1")
        sz=await pg.evaluate("['v0','v1','v2'].map(i=>{const c=document.getElementById(i); return [c.width,c.height]})")
        chk(sz[0]==sz[1]==sz[2], f"{t_} три кадра одного размера {sz[0][0]}×{sz[0][1]}, одна общая камера")
        lay=json.loads(await pg.evaluate("JSON.stringify([0,1,2].map(k=>__DS9.layout(__DS9.VIEWS[k],1800,947)))"))
        def inter(a,b_): return not (a[2]<b_[0] or b_[2]<a[0] or a[3]<b_[1] or b_[3]<a[1])
        ok=all(L['hits'][o]==0 and 0<=L[k_][0] and L[k_][2]<=1800 and 0<=L[k_][1] and L[k_][3]<=947 for L in lay for k_ in ('tor','ring','shell') for o in ('head','legend','foot'))
        chk(ok and all(L['rulerY']>L['shell'][3] for L in lay), f"{t_} кадры 1800×947: тор, кольцо и оболочка целиком в кадре; заголовок, легенда и подпись их не перекрывают; линейка ниже оболочки")
        idc=json.loads(await pg.evaluate("JSON.stringify([0,1,2].map(k=>__DS9.idCount(k)))")); tp=[x['torus'] for x in idc]; rp=[x['ring'] for x in idc]
        chk(min(tp)>30000 and max(tp)/min(tp)<1.15 and min(rp)>2000, f"{t_} видимость (1300×684): тор {tp} пикс., кольцо {rp} пикс.")
        if m3:
            g=json.loads(await pg.evaluate("JSON.stringify({tr:__DS9.gl.tor.material.transparent, op:__DS9.gl.tor.material.opacity, cl:(__DS9.gl.tor.material.clippingPlanes||[]).length})"))
            chk(not g['tr'] and g['op']==1 and g['cl']==0, f"{t_} тор непрозрачен, без отсечения")
        # F is a visible translucent amber territory; U-part and L-part keep their tints
        cols=[]
        for k_ in range(3):
            dat=await pg.evaluate(f"__DS9.exportFrame({k_})"); im=np.asarray(Image.open(io.BytesIO(base64.b64decode(dat.split(',')[1]))).convert('RGB')).astype(int)
            pf=json.loads(await pg.evaluate(f"JSON.stringify(__DS9.layout(__DS9.VIEWS[{k_}],1800,947).Fc)"))
            x0,y0=int(pf[0]),int(pf[1])
            patch=im[y0-130:y0-60, x0-20:x0+20].reshape(-1,3).mean(0); cols.append(patch.round().tolist())
        chk(all(p_[0]-p_[2]>25 and p_[0]>200 and p_[2]<235 for p_ in cols) and im.shape[:2]==(947,1800), f"{t_} F видна как полупрозрачная янтарная пустая территория во всех кадрах (средний цвет участка F {cols[0]}, {cols[1]}, {cols[2]})")
        for cb in ('L_shell','L_axis','L_legend'): await pg.click('#'+cb)
        for cb in ('L_shell','L_axis','L_legend'): await pg.click('#'+cb)
        chk(json.loads(await pg.evaluate("JSON.stringify(__DS9.state)"))==st, f"{t_} переключатели работают и возвращаются")
        await pg.evaluate("__DS9.cam.az += 0.3; __DS9.renderAll()"); await pg.click('#camReset'); az=await pg.evaluate("__DS9.cam.az")
        chk(abs(az+np.pi/2)<1e-12, f"{t_} «Исходная камера» восстанавливает общую камеру")
        chk(not net, f"{t_} сетевых запросов нет ({len(net)})"); chk(not errs, f"{t_} ошибок страницы и консоли нет ({len(errs)}) {errs[:2]}")
        await bro.close()
async def main():
    await suite('WebGL',PAGE,False); await suite('без WebGL',PAGE,True); await suite('без three.js','nothree.html',False)
asyncio.run(main())
log.append(f'ИТОГО: {sum(1 for l in log if l.startswith("OK"))} OK, {len(fails)} FAIL'); open('test_log.txt','w').write('\n'.join(log)+'\n'); print('\n'.join(log)); print(fails)
