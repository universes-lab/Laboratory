# DS-B19: проверка страницы. python DS-B19_CLAUDE_B_TEST.py <страница.html> <DS-C31_CLAUDE_A_COORDS.json> [папка снимков]   (playwright с Chromium)
import sys, json, asyncio, os
from playwright.async_api import async_playwright
page, src = os.path.abspath(sys.argv[1]), json.load(open(sys.argv[2],encoding='utf-8')); shots = sys.argv[3] if len(sys.argv) > 3 else None; ok = []
def say(n, c, t=''): ok.append(bool(c)); print(('OK   ' if c else 'FAIL ')+n+(': '+str(t) if t != '' else ''))
GEO = '''()=>{const D=__t.D,T=D.source.tori,K=D.source.rings,N=3600;let len=0,bad=0;const cnt={};for(const n in T)cnt[n]=0;
for(const r in K){const p=[];let l=0;for(let i=0;i<N;i++)p.push(__t.at(K[r],i/N));for(let i=0;i<N;i++)l+=Math.hypot(...p[i].map((v,j)=>v-p[(i+1)%N][j]));len=Math.max(len,Math.abs(l-2*Math.PI));for(const n in T){const d=Math.min(...p.map(q=>Math.hypot(...q.map((v,j)=>v-T[n].A[j]))));if(d<1.3e-3){cnt[n]++;if(!K[r].threads.includes(n))bad++}else if(K[r].threads.includes(n))bad++}}
const paths=D.pores.flatMap(p=>p.ways).map(w=>{let m=9;for(let i=0;i<=800;i++)m=Math.min(m,__t.clear(__t.onPath(w.path,w.length*i/800))[0]);m=Math.min(m,__t.clear(__t.onPath(w.path,w.min.s))[0]);return[m,w.low,w.min.d]});
return{len,bad,h:[1,2,3,4].map(k=>Object.values(cnt).filter(x=>x==k).length),paths}}'''
INK = '''()=>{const c=document.querySelector('#v canvas'),o=document.createElement('canvas');o.width=200;o.height=120;const x=o.getContext('2d');return new Promise(r=>requestAnimationFrame(()=>{__t.set?0:0;requestAnimationFrame(()=>{x.drawImage(c,0,0,200,120);const d=x.getImageData(0,0,200,120).data,s=new Set();for(let i=0;i<d.length;i+=4)s.add(d[i]+'_'+d[i+1]+'_'+d[i+2]);r(s.size)})}))}'''
WANT = {'all':dict(tor=75,tube=75,ball=2,polys=30,labels=10),'both':dict(tor=21,tube=21,ball=0,polys=30),'p1':dict(tor=9,tube=9,ball=0,polys=15),'p2':dict(tor=9,tube=9,ball=0,polys=15),'pass':dict(tor=75,tube=76,ball=3,polys=16)}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']); nogl = await p.chromium.launch(args=['--disable-gpu','--disable-3d-apis']); err, net = [], []
        for nm, br, w, h, sch in (('широкое',b,1280,820,'light'),('узкое',b,390,844,'dark'),('без WebGL, широкое',nogl,1280,820,'light'),('без WebGL, узкое',nogl,390,844,'dark')):
            gl = br is b; c = await br.new_context(viewport=dict(width=w,height=h),color_scheme=sch); g = await c.new_page(); g.on('pageerror',lambda e: err.append(str(e))); g.on('console',lambda m: err.append(m.text) if m.type == 'error' else None); g.on('request',lambda r: net.append(r.url) if r.url.startswith('http') else None)
            await g.goto('file://'+page); await g.wait_for_timeout(1200); say(f'{nm}: способ рисования', await g.evaluate('__t.gl') == gl and await g.is_visible('#fb') == (not gl), 'WebGL' if gl else 'резервный чертёж с пояснением')
            if nm == 'широкое':
                d = await g.evaluate('__t.D.source'); say('координаты в странице = DS-C31 COORDS.json', all(d[k] == src[k] for k in ('tori','rings','cusps','guests','parts')), f"{len(d['tori'])} торов, {len(d['rings'])} колец, 2 гостя"); say('пути до конца DS-C31 = way_out из JSON', await g.evaluate('__t.D.pores.map(p=>p.ways.map(w=>w.path.slice(0,-1)))') == [z['ways_out'] for z in src['pores']])
                q = await g.evaluate(GEO); say('75 колец страницы: длина 2piR, только свои каспы', q['len'] < 1e-5 and q['bad'] == 0, f"{q['len']:.0e}"); say('каспы с 1/2/3/4 кольцами', q['h'] == [7,54,14,0], q['h']); say('зазоры, которые показывает ползунок, согласны с расчётом', all(abs(m-d_) < 2e-3 and m > l > 1 for m,l,d_ in q['paths']), [[round(x,4) for x in y] for y in q['paths']])
            for k, want in WANT.items():
                await g.click(f'#nav button[data-k={k}]'); await g.wait_for_timeout(350); n = await g.evaluate('__t.count()'); say(f'{nm} · {k}: состав', all(n[a] == x for a,x in want.items()), {a:n[a] for a in want})
                v = await g.evaluate("[...document.querySelectorAll('.t')].filter(e=>e.style.display!='none').map(e=>{const r=e.getBoundingClientRect(),v=document.querySelector('#v').getBoundingClientRect();return r.left>=v.left-1&&r.right<=v.right+1&&r.top>=v.top-1&&r.bottom<=v.bottom+1})"); say(f'{nm} · {k}: подписи в кадре', all(v) and len(v) > 0, len(v))
                if shots: await g.screenshot(path=f"{shots}/{'gl' if gl else '2d'}_{w}_{k}.png")
            for i in range(4):
                await g.click('#nav button[data-k=pass]'); await g.click(f'#wb button[data-w="{i}"]'); r = []
                for s in range(5): await g.click(f'#stops button[data-s="{s}"]'); r.append(await g.evaluate('(()=>{const b=__t.items().filter(i=>i.k=="ball"&&i.o<.7)[0],w=__t.cur();return[b.r,b.c,__t.clear(b.p)[0],Math.hypot(...b.p.map((v,j)=>v-w.path[w.path.length-1][j]))]})()'))
                await g.evaluate("(()=>{const s=document.querySelector('#sl');s.value=500;s.dispatchEvent(new Event('input'))})()"); mid = await g.evaluate('__t.s.pos/__t.cur().length'); say(f'{nm} · проход {i+1}: пять отметок, радиус калибра 1, свободно, конец за сборкой, ползунок', all(x[0] == 1 and x[1] == '--g' and x[2] > 1 for x in r) and r[4][3] < 1e-9 and abs(mid-.5) < 1e-9, [round(x[2],3) for x in r])
            z = []
            for k in ('C30','B1','C31'): await g.click('#nav button[data-k=cmp]'); await g.click(f'#cb button[data-c={k}]'); await g.wait_for_timeout(250); z.append(await g.evaluate('(()=>{const b=__t.items().filter(i=>i.k=="ball");return[b.length,b[0].r,b[0].c]})()')); shots and await g.screenshot(path=f"{shots}/{'gl' if gl else '2d'}_{w}_{k}.png")
            say(f'{nm} · сравнение: один калибр R, проходит только в DS-C31', z == [[1,1,'--bad'],[1,1,'--bad'],[1,1,'--g']])
            for mode, ks in (('both',('pore','nb','rest','box','arms','tor','ring','lab','solid')),('p1',('win','nb')),('all',('guest',))):
                await g.click(f'#nav button[data-k={mode}]'); bad = []
                for k in ks:
                    sig = 'JSON.stringify(__t.count())+__t.items().filter(i=>i.k=="tor").map(i=>i.o)+__t.items().filter(i=>i.k=="edge").map(i=>i.E.length)'; a = await g.evaluate(sig); await g.click(f'#c_{k}'); x = await g.evaluate(sig); await g.click(f'#c_{k}'); y = await g.evaluate(sig); bad += [k] if a == x or a != y else []
                say(f'{nm} · {mode}: каждый слой включается и выключается отдельно', not bad, bad or ', '.join(ks))
            for k in ('p1','p2'):
                await g.click(f'#nav button[data-k={k}]'); seen = []
                for n in (1,2): await g.click(f'#vb button[data-v="{n}"]'); await g.wait_for_timeout(300); seen.append(await g.evaluate("[...document.querySelectorAll('.t')].filter(e=>e.style.display!='none'&&e.textContent.startsWith('окно')).map(e=>e.textContent)")); shots and await g.screenshot(path=f"{shots}/{'gl' if gl else '2d'}_{w}_{k}_{n}.png")
                say(f'{nm} · {k}: видно то окно, в которое смотрим', seen == [['окно 1'],['окно 2']], seen)
            if not gl: say(f'{nm}: чертёж не пуст', await g.evaluate(INK) > 20)
            say(f'{nm}: горизонтальной прокрутки нет', await g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        say('ошибок страницы нет', not err, err[:3]); say('сетевых запросов нет', not net, net)
    print(f'ИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
asyncio.run(main())
