const fs=require('fs'),assert=require('assert'),path=require('path'),vm=require('vm');
const html=fs.readFileSync(path.join(__dirname,'DS-B18_Intermodule_Contour_v0_1.html'),'utf8'),data=JSON.parse(fs.readFileSync(path.join(__dirname,'DS-B18_CLAUDE_B_DATA.json'),'utf8'));
const scripts=[...html.matchAll(/<script(?:[^>]*)>([\s\S]*?)<\/script>/g)].map(m=>m[1]);for(const s of scripts)new vm.Script(s);
const ds=scripts.find(s=>s.trim().startsWith('const D='));
const embedded=JSON.parse(ds.trim().slice('const D='.length).replace(/;\s*$/,''));
assert.deepStrictEqual(embedded,data);
console.log('PASS: HTML scripts parse, embedded data identical to DATA.json');
const s=scripts.find(s=>s.includes('function at(r,t)'));
const code=s.slice(s.indexOf('const S0='),s.indexOf('const mats=[]'));
const at=Function(code+';return at;')();
const T=data.source.tori,R=data.source.rings,N=14400;let maxError=0,counts=Object.fromEntries(Object.keys(T).map(k=>[k,0]));
for(const [n,r] of Object.entries(R)){
 const p=Array.from({length:N},(_,i)=>at(r,i/N));let l=0;
 for(let i=0;i<N;i++)l+=Math.hypot(...p[i].map((x,k)=>x-p[(i+1)%N][k]));maxError=Math.max(maxError,Math.abs(l-2*Math.PI));
 for(const [k,t] of Object.entries(T)){
 let md=Infinity;for(const x of p)md=Math.min(md,((x[0]-t.A[0])**2+(x[1]-t.A[1])**2+(x[2]-t.A[2])**2));
 const touches=md<.0006**2;assert.equal(touches,r.threads.includes(k));if(touches)counts[k]++;
 }
}
const histogram=[1,2,3,4].map(n=>Object.values(counts).filter(v=>v===n).length);
assert(maxError<1e-5);assert.deepStrictEqual(histogram,[8,42,12,0]);
console.log('PASS: actual HTML ring function, length error',maxError,'cusps',histogram);
