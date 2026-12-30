const fs=require('fs'),assert=require('assert');
const s=fs.readFileSync('DS-B20_Channel_v0_1.html','utf8');
const d=s.indexOf('const D=')>=0?s.lastIndexOf('const D='):s.lastIndexOf('const D =');
const match=/\bconst\s+D\s*=\s*(\{)/g; let m,ix;while((m=match.exec(s)))ix=m.index+m[0].length-1;
if(ix==null)throw Error('D not found');
const D=JSON.parse(s.slice(ix,s.indexOf(';</script>',ix)));
const T=D.source.tori,K=D.source.rings,ALL=Object.keys(T);let arch='with';
const MAIN=()=>ALL.slice(0,D.modes[arch].n),nice=s=>s;
const add=(a,b,k=1)=>a.map((x,i)=>x+k*b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),len=a=>Math.hypot(...a);
const S0=.55,G0=2*Math.PI*(1-S0)/(3*Math.sqrt(3));
const funcs=s.slice(s.indexOf('function at(r,t)'),s.indexOf('// --- два способа рисования одних и тех же элементов:'));
eval(funcs+String.raw`
let maxerr=0,maxReach=0,counts={};
for(const n of ALL)counts[n]=0;
for(const n of ALL){
  const p=Array.from({length:3600},(_,i)=>at(K[n],i/3600));let l=0;
  for(let i=0;i<p.length;i++){l+=len(sub(p[i],p[(i+1)%p.length]));maxReach=Math.max(maxReach,len(sub(p[i],T[n].A)))}
  maxerr=Math.max(maxerr,Math.abs(l-2*Math.PI));
  for(const z of ALL){const v=Math.min(...p.map(a=>len(sub(a,T[z].A))));if(v<.0013){assert(K[n].threads.includes(z));counts[z]++}else assert(!K[n].threads.includes(z))}
}
assert(maxerr<1e-5&&maxReach<2.39);
assert.deepEqual([1,2,3,4].map(q=>Object.values(counts).filter(v=>v==q).length),[8,56,16,0]);
console.log('80 page rings',maxerr,'max reach',maxReach,'cusp occupancy verified');
function run(p,l,ss){let m=9;for(let i=0;i<=800;i++)m=Math.min(m,clear(onPath(p,l*i/800))[0]);return Math.min(m,clear(onPath(p,ss))[0])}
for(arch of ['without','with']){let z=D.modes[arch].way;let c=run(D.source.way,z.length,z.s);assert(c>z.low&&c<z.low+.004);console.log('mode',arch,'page display min',c)}
for(let z of D.exits){let c=run(z.path,z.length,z.s);assert(c>z.low&&c<z.low+.004);console.log(z.name,'display minimum',c)}
`);
