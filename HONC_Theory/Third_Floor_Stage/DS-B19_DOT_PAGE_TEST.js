const fs=require('fs'),assert=require('assert');
const h=fs.readFileSync('DS-B19_Two_Pores_v0_1.html','utf8'),D=JSON.parse(fs.readFileSync('DS-B19_CLAUDE_B_DATA.json','utf8'));
const script=h.slice(h.lastIndexOf('<script>')+8,h.lastIndexOf('</script>'));
const code=script.slice(script.indexOf('const add='),script.indexOf('// --- два способа рисования'));
const nice=s=>s.replace(/'/g,'′');
eval(code+String.raw`
const N=3600,counts=Object.fromEntries(MAIN.map(k=>[k,0]));let maxErr=0,maxReach=0;
for(const k of MAIN){const p=Array.from({length:N},(_,i)=>at(K[k],i/N));let L=0;for(let i=0;i<N;i++)L+=len(sub(p[i],p[(i+1)%N]));maxErr=Math.max(maxErr,Math.abs(L-2*Math.PI));maxReach=Math.max(maxReach,...p.map(x=>len(sub(x,T[k].A))));for(const n of MAIN){let mind=Infinity;for(const x of p)mind=Math.min(mind,len(sub(x,T[n].A)));if(mind<.0013){counts[n]++;assert(K[k].threads.includes(n))}else assert(!K[k].threads.includes(n))}}
assert(maxErr<1e-5);assert(maxReach+.003<2.4);let h=[1,2,3,4].map(i=>Object.values(counts).filter(k=>k===i).length);assert.deepStrictEqual(h,[7,54,14,0]);
console.log('75 rings:',maxErr,'reach from own cusp <2.4R:',maxReach,'cusp occupancy',h);
for(let i=0;i<2;i++)for(let j=0;j<2;j++){let w=D.pores[i].ways[j],m=Infinity;for(let t=0;t<=100;t++)m=Math.min(m,clear(onPath(w.path,w.length*t/100))[0]);m=Math.min(m,clear(onPath(w.path,w.min.s))[0]);assert(m>w.low&&m>1);assert(Math.abs(m-w.min.d)<.002);assert(len(sub(onPath(w.path,w.length),w.path.at(-1)))<1e-8);console.log('path',i+1,j+1,'HTML minimum approx',m,'certified',w.low)}
`);
