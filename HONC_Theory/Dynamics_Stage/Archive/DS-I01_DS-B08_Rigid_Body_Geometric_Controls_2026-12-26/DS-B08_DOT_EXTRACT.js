const fs=require('fs'),vm=require('vm'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'Qf_Three_Latchers_Alternating_Pivots_v0_1.html'),'utf8');
let src=html.split('<script>').pop().split('</script>')[0];
src=src.replace("if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();", "BBOX[1]=bboxFor(1); BBOX[-1]=bboxFor(-1); CHK={1:runChecks(1), '-1':runChecks(-1)};");
const context={window:{},console};vm.createContext(context);vm.runInContext(src,context);
const m=context.window.__DS10;let out={profile:Array.from({length:1601},(_,i)=>m.rProf(-1+i*.0025)),start:{...m.st},cycles:{}};
for(let s of [1,-1]){m.st.sgn=s;let cams=[];for(let view of ['obl','top','side']){m.st.view=view;let a=[];for(let f of [0,4,8]){m.st.frame=f;a.push(m.camDef(1300,867))}cams.push(a)}out.cycles[s]={export:m.exportJSON(),cams};}
console.log(JSON.stringify(out));
