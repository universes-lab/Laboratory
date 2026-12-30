# DS-B18: проверка страницы в браузере. python DS-B18_CLAUDE_B_TEST.py <страница.html> <DS-C30_CLAUDE_A_COORDS.json> [папка для снимков]   (нужен playwright с Chromium)
import sys, json, asyncio, os
from playwright.async_api import async_playwright
page, src = os.path.abspath(sys.argv[1]), json.load(open(sys.argv[2], encoding='utf-8')); shots = sys.argv[3] if len(sys.argv) > 3 else None; ok = []
def say(n, c, t=''): ok.append(bool(c)); print(('OK   ' if c else 'FAIL ')+n+(': '+str(t) if t != '' else ''))
GEO = '''()=>{const D=__t.D,K=D.source.rings,T=D.source.tori,N=7200;let len=0,cusp=0,cnt={};for(const n in T)cnt[n]=0;
for(const r in K){let p=[],l=0;for(let i=0;i<N;i++)p.push(__t.at(K[r],i/N));for(let i=0;i<N;i++)l+=Math.hypot(...p[i].map((v,j)=>v-p[(i+1)%N][j]));len=Math.max(len,Math.abs(l-2*Math.PI));
for(const n in T){const d=Math.min(...p.map(q=>Math.hypot(...q.map((v,j)=>v-T[n].A[j]))));if(d<6e-4){cnt[n]++;if(!K[r].threads.includes(n))cusp=9}else if(K[r].threads.includes(n))cusp=9}}
const j=D.reject,t=j.tori["B1'"],m=(j.arc[0]+j.arc[1])/2,q=__t.at(j.rings.U1a,m),d=n=>Math.hypot(...q.map((v,i)=>v-j.tori[n].A[i]));let near=1;for(const n in j.tori)if(n!="B1'"&&d(n)<d("B1'"))near=0;return{len,cusp,cnt,near}}'''
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']); err = []; net = []
        for nm, w, h, sch in (('wide',1280,820,'light'),('narrow',390,844,'dark')):
            c = await b.new_context(viewport=dict(width=w,height=h), color_scheme=sch); g = await c.new_page(); g.on('pageerror', lambda e: err.append(str(e))); g.on('console', lambda m: err.append(m.text) if m.type == 'error' else None); g.on('request', lambda r: net.append(r.url) if r.url.startswith('http') else None)
            await g.goto('file://'+page); await g.wait_for_timeout(1000)
            if nm == 'wide':
                d = await g.evaluate('__t.D.source'); say('координаты в странице = DS-C30 COORDS.json', all(d[k] == src[k] for k in ('tori','rings','cusps','guests','contour')), f"{len(d['tori'])} торов, {len(d['rings'])} колец")
                q = await g.evaluate(GEO); say('62 кольца, построенные страницей: длина 2piR', q['len'] < 1e-5, f"{q['len']:.0e}"); say('кольца проходят только свои заявленные каспы', q['cusp'] == 0)
                h_ = [list(q['cnt'].values()).count(i) for i in (1,2,3,4)]; say('каспы с 1/2/3/4 кольцами', h_ == [8,42,12,0], h_); say('Qs 3, B1 2, N 1', [q['cnt'][k] for k in ('Qs',"Qs'",'B1',"B1'",'N',"N'")] == [3,3,2,2,1,1]); say('середина отказной дуги ближе всего к каспу B1\'', q['near'] == 1)
            want = dict(full=(62,0),loop=(8,8),qs=(4,4),b1=(3,3),nb=(3,3),rej=(6,1))
            for k, (t, ce) in want.items():
                await g.click(f'#nav button[data-k={k}]'); await g.wait_for_timeout(500); n = await g.evaluate('__t.count()'); say(f'{nm} · {k}: торов {t}, цветных ячеек {ce}', n['tori'] == t and n['cells'] == ce, n)
                vis = await g.evaluate("[...document.querySelectorAll('.t')].filter(e=>e.style.display!='none').map(e=>{const r=e.getBoundingClientRect(),v=document.querySelector('#v').getBoundingClientRect();return r.left>=v.left-1&&r.right<=v.right+1&&r.top>=v.top-1&&r.bottom<=v.bottom+1})"); say(f'{nm} · {k}: подписи внутри кадра', len(vis) == n['labels'] and all(vis), f"{len(vis)} из {n['labels']}")
                if shots: await g.screenshot(path=f'{shots}/{nm}_{k}.png')
                if k in ('qs','b1','nb'):
                    await g.click('#side button >> nth=1'); say(f'{nm} · {k}: второй модуль', '′' in await g.inner_text('#h') and await g.evaluate('__t.side') == "'"); await g.wait_for_timeout(250)
                    if shots: await g.screenshot(path=f'{shots}/{nm}_{k}2.png')
                    await g.click('#side button >> nth=0')
            await g.click('#nav button[data-k=loop]'); await g.click('#c_foam'); n = await g.evaluate('__t.count()'); say(f'{nm} · границы отключаются', n['cells'] == 0); await g.click('#c_rest'); n = await g.evaluate('__t.count()'); say(f'{nm} · рёбра 120 ячеек включаются отдельно', n['cells'] == 120); await g.click('#c_foam'); await g.wait_for_timeout(400)
            if shots: await g.screenshot(path=f'{shots}/{nm}_rest.png')
            await g.click('#c_rest')
            for k in ('tor','ring','lab','solid','edge'):
                a = await g.evaluate('JSON.stringify(__t.count())+__t.st.solid'); await g.click(f'#c_{k}'); z = await g.evaluate('JSON.stringify(__t.count())+__t.st.solid'); say(f'{nm} · слой {k} переключается', a != z); await g.click(f'#c_{k}')
            say(f'{nm} · на виде всей сборки ячейки недоступны', await g.evaluate("(__t.go('full'),document.querySelector('#c_foam').disabled&&document.querySelector('#c_rest').disabled)"))
            say(f'{nm} · горизонтальной прокрутки нет', await g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
        say('ошибок страницы нет', not err, err); say('сетевых запросов нет', not net, net)
    print(f'ИТОГО: {sum(ok)} OK / {len(ok)-sum(ok)} FAIL')
asyncio.run(main())
