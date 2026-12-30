# DS-B20: проверка страницы. python DS-B20_CLAUDE_B_TEST.py <страница.html> <DS-C32_CLAUDE_A_COORDS.json> [папка снимков]   (playwright с Chromium, сеть отключена)
import sys, json, asyncio, os
from playwright.async_api import async_playwright
page, src = os.path.abspath(sys.argv[1]), json.load(open(sys.argv[2],encoding='utf-8')); shots = sys.argv[3] if len(sys.argv) > 3 else None; ok = []
def say(n, c, t=''): ok.append(bool(c)); print(('OK   ' if c else 'FAIL ')+n+(': '+str(t) if t != '' else ''))
GEO = '''()=>{const D=__t.D,T=D.source.tori,K=D.source.rings,N=3600;let len=0,bad=0;const cnt={};for(const n in T)cnt[n]=0;
for(const r in K){const p=[];let l=0;for(let i=0;i<N;i++)p.push(__t.at(K[r],i/N));for(let i=0;i<N;i++)l+=Math.hypot(...p[i].map((v,j)=>v-p[(i+1)%N][j]));len=Math.max(len,Math.abs(l-2*Math.PI));for(const n in T){const d=Math.min(...p.map(q=>Math.hypot(...q.map((v,j)=>v-T[n].A[j]))));if(d<1.3e-3){cnt[n]++;if(!K[r].threads.includes(n))bad++}else if(K[r].threads.includes(n))bad++}}
const run=(p,l,s)=>{let m=9;for(let i=0;i<=800;i++)m=Math.min(m,__t.clear(__t.onPath(p,l*i/800))[0]);return Math.min(m,__t.clear(__t.onPath(p,s))[0])};
__t.setArch('without');const w0=run(D.source.way,D.modes.without.way.length,D.modes.without.way.s);__t.setArch('with');
return{len,bad,h:[1,2,3,4].map(k=>Object.values(cnt).filter(x=>x==k).length),way:[w0,run(D.source.way,D.modes.with.way.length,D.modes.with.way.s)],ex:D.exits.map(e=>[run(e.path,e.length,e.s),e.low])}}'''
# объём, площади и выпуклость ячеек считаются здесь заново по вершинам, которые рисует страница
CELL = '''()=>{const D=__t.D,X=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],S=(a,b)=>a.map((v,i)=>v-b[i]),d=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],R=[];for(const k of['without','with'])for(const c of D.modes[k].cells){const v=D.modes[k].all[c.id].v,o=c.site;let vol=0,da=0,out=0;for(const f of c.faces){let s=[0,0,0];const p=f.f.map(i=>v[i]);for(let i=1;i<p.length-1;i++)s=X(S(p[i],p[0]),S(p[i+1],p[0])).map((q,j)=>q+s[j]);const A=Math.hypot(...s)/2,n=s.map(q=>q/2/A),h=d(n,S(p[0],o)),g=Math.sign(h);vol+=A*Math.abs(h)/3;da=Math.max(da,Math.abs(A-f.area));for(const q of v)out=Math.max(out,g*(d(n,S(q,o))-h))}R.push([k,c.id,c.faces.length,c.windows.length,vol,da,out])}return R}'''
WANT = {('cmp','without'):dict(tor=4,fresh=0,ball=0,polys=19),('cmp','with'):dict(tor=9,fresh=5,ball=0,polys=20),('chan','without'):dict(fresh=0,ball=1,polys=49),('chan','with'):dict(fresh=5,ball=1,polys=52),('all','without'):dict(tor=75,ring=75,fresh=0,ball=2,polys=49),('all','with'):dict(tor=80,fresh=5,ball=2,polys=52),('exit','with'):dict(tor=80,fresh=5,ball=3)}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']); nogl = await p.chromium.launch(args=['--disable-gpu','--disable-3d-apis']); err, net = [], []
        for nm, br, w, h, sch in (('широкое',b,1280,820,'light'),('узкое',b,390,844,'dark'),('без WebGL, широкое',nogl,1280,820,'light'),('без WebGL, узкое',nogl,390,844,'dark')):
            gl = br is b; c = await br.new_context(viewport=dict(width=w,height=h),color_scheme=sch,offline=True); g = await c.new_page(); g.on('pageerror',lambda e: err.append(str(e))); g.on('console',lambda m: err.append(m.text) if m.type == 'error' else None); g.on('request',lambda r: net.append(r.url) if not r.url.startswith(('file:','data:','blob:')) else None)
            async def snap(n):
                if shots: await g.evaluate('scrollTo(0,0)'); await g.wait_for_timeout(300); await g.screenshot(path=f"{shots}/{'gl' if gl else '2d'}_{w}_{n}.png")
            await g.goto('file://'+page); await g.wait_for_timeout(1200); say(f'{nm}: способ рисования', await g.evaluate('__t.gl') == gl and await g.is_visible('#fb') == (not gl), 'WebGL' if gl else 'резервный чертёж с пояснением')
            if nm == 'широкое':
                d = await g.evaluate('__t.D.source'); say('торы, кольца, каспы, гости, части, путь и выходы страницы = DS-C32 COORDS.json', all(d[k] == src[k] for k in d), f"{len(d['tori'])} торов, {len(d['rings'])} колец"); e = await g.evaluate('__t.D.exits.map(e=>e.path.slice(0,-1))'); say('четыре выхода до добавленного луча = JSON', e == [z['path'] for z in src['exits']])
                q = await g.evaluate(GEO); say('80 колец страницы: длина 2piR, только свои каспы', q['len'] < 1e-5 and q['bad'] == 0, f"{q['len']:.0e}"); say('каспы с 1/2/3/4 кольцами', q['h'] == [8,56,16,0], q['h']); say('ползунок канала показывает проверенный зазор', all(1.0928 < x < 1.097 for x in q['way']), [round(x,4) for x in q['way']]); say('ползунок выходов показывает проверенные зазоры', all(1 < l < m < l+.004 for m,l in q['ex']), [[round(x,4) for x in y] for y in q['ex']])
                q = await g.evaluate(CELL); say('шесть рисуемых ячеек: выпуклы, объём и площади граней сходятся', all(abs(x[4]-9.16254877) < 1e-4 and x[5] < 1e-4 and x[6] < 1e-4 for x in q), [[x[1],x[2],x[3],round(x[4],5)] for x in q]); say('грани и окна ячеек', [x[1:4] for x in q] == [[21,14,2],[23,17,1],[22,16,2],[26,14,2],[28,18,2],[27,16,2]])
            for (k,a), want in WANT.items():
                await g.click(f'#nav button[data-k={k}]')
                if k != 'exit': await g.click(f'#ab button[data-a={a}]')
                await g.wait_for_timeout(300); n = await g.evaluate('__t.count()'); n['ring'] = n['tube']; bad = {x:(n[x],y) for x,y in want.items() if (n[x] < y if x == 'ring' else n[x] != y)}; say(f'{nm} · {k}, {a}: состав', not bad, bad or want)
                z = await g.evaluate("[...document.querySelectorAll('.t')].filter(e=>e.style.display!='none').map(e=>{const r=e.getBoundingClientRect(),v=document.querySelector('#v').getBoundingClientRect();return[r.left>=v.left-1&&r.right<=v.right+1&&r.top>=v.top-1&&r.bottom<=v.bottom+1,r.x,r.y,r.width]})"); say(f'{nm} · {k}, {a}: подписи в кадре и не накрывают друг друга', len(z) and all(x[0] for x in z) and not any(abs(x[2]-y[2]) < 14 and x[1] < y[1]+y[3] and y[1] < x[1]+x[3] for i,x in enumerate(z) for y in z[:i]), len(z)); await snap(f'{k}_{a}')
            await g.click('#nav button[data-k=cmp]'); await g.click('#cams button[data-c="2"]'); p0 = await g.evaluate('__t.pose()'); await g.click('#ab button[data-a=without]'); p1 = await g.evaluate('__t.pose()'); say(f'{nm}: сравнение переключается без сдвига камеры', max(abs(x-y) for x,y in zip(p0,p1)) < 1e-9); await g.click('#ab button[data-a=with]')
            await g.click('#nav button[data-k=chan]'); r = []
            for i in range(6): await g.click(f'#stops button[data-s="{i}"]'); r.append(await g.evaluate('(()=>{const b=__t.items().filter(i=>i.k=="ball")[0];return[b.r,__t.clear(b.p)[0]]})()'))
            say(f'{nm}: шесть отметок канала, радиус шара 1, свободно', all(x[0] == 1 and x[1] > 1.09 for x in r), [round(x[1],3) for x in r])
            for i in range(4):
                await g.click('#nav button[data-k=exit]'); await g.click(f'#eb button[data-e="{i}"]'); r = []
                for s in range(5): await g.click(f'#stops button[data-s="{s}"]'); r.append(await g.evaluate('(()=>{const b=__t.items().filter(i=>i.k=="ball").pop(),w=__t.D.exits[__t.s.ex].path;return[b.r,__t.clear(b.p)[0],Math.hypot(...b.p.map((v,j)=>v-w[w.length-1][j]))]})()'))
                kind = await g.evaluate(f"document.querySelector('#eb button[data-e=\"{i}\"]').closest('.grp').querySelector('span').textContent"); await g.evaluate("(()=>{const s=document.querySelector('#sl');s.value=500;s.dispatchEvent(new Event('input'))})()"); half = await g.evaluate('__t.s.pos/__t.D.exits[__t.s.ex].length'); say(f'{nm} · выход {i+1}: группа, отметки, свободно, конец за сборкой, ползунок', all(x[0] == 1 and x[1] > 1.1 for x in r) and r[4][2] < 1e-9 and abs(half-.5) < 1e-9 and ('боков' in kind) == (i in (1,2)), f'{kind}; {[round(x[1],3) for x in r]}'); await g.click('#stops button[data-s="1"]'); await snap(f'exit{i}')
            SIG = 'JSON.stringify([__t.count(),__t.items().map(i=>[i.k,i.o,i.E&&i.E.length])])'
            for mode, ks in (('chan',('cell','common','side','occ','near','rest','tor','ring','lab')),('all',('guest',))):
                await g.click(f'#nav button[data-k={mode}]'); bad = []
                for k in ks: x = await g.evaluate(SIG); await g.click(f'#c_{k}'); y = await g.evaluate(SIG); await g.click(f'#c_{k}'); z = await g.evaluate(SIG); bad += [k] if x == y or x != z else []
                say(f'{nm} · {mode}: каждый слой включается и выключается отдельно', not bad, bad or ', '.join(ks))
            await g.click('#nav button[data-k=chan]'); P0 = await g.evaluate('__t.pose()'); S0 = await g.evaluate(SIG); await g.locator('#v').scroll_into_view_if_needed(); bx = await g.locator('#v canvas').bounding_box(); X, Y = bx['x']+bx['width']/2, max(bx['y'],0)+120; await g.mouse.move(X,Y); await g.mouse.down(); await g.mouse.move(X+90,Y+30,steps=5); await g.mouse.up(); P1 = await g.evaluate('__t.pose()')
            await g.click('#c_tor'); await g.click('#ab button[data-a=without]'); await g.evaluate("(()=>{for(const k of['oT','oC']){const s=document.querySelector('#'+k);s.value=90;s.dispatchEvent(new Event('input'))}})()"); S1 = await g.evaluate(SIG); await g.click('#reset'); P2 = await g.evaluate('__t.pose()'); say(f'{nm}: вращение мышью работает, сброс возвращает вид, слои, плотность и состав', max(abs(x-y) for x,y in zip(P0,P1)) > .3 and S1 != S0 and await g.evaluate(SIG) == S0 and max(abs(x-y) for x,y in zip(P0,P2)) < 1e-9)
            say(f'{nm}: горизонтальной прокрутки нет', await g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            await g.wait_for_timeout(300); png = await g.locator('#v canvas').screenshot(); say(f'{nm}: рисунок не пуст', len(png) > 15000, f'{len(png)//1000} КБ')
        say('ошибок страницы нет', not err, err[:3]); say('сетевых запросов нет, сеть была отключена', not net, net)
    print(f'ИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
asyncio.run(main())
