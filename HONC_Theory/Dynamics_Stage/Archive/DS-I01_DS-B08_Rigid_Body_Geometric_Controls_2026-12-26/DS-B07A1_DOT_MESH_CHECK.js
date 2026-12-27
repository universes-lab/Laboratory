// DS-B07-A1 · Dot · independent mesh interior sampling, R=1.
// Run from the directory containing Qf_Droplet_Study_v0_2.html.
const fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(process.argv[2]||'Qf_Droplet_Study_v0_2.html','utf8');
const script=[...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].at(-1)[1];
const prefix=script.slice(0,script.indexOf('  function measure('));
vm.runInNewContext(prefix+`
for(let mode of ['P','A','B']) for(let u of [0,.5,1,1.5,2]){
 const H=Hof(mode,rigid(u,'OT'),'mid'), G=foamGeom(H,false);
 let vertex=Infinity, tri=Infinity, seg=Infinity, trace=Infinity, inside=0;
 const pts=G.tris;
 for(let i=0;i<pts.length;i+=3){let [a,b,c]=pts.slice(i,i+3); for(let p of [a,b,c])vertex=Math.min(vertex,distH(H,p));
  // all dyadic barycentric sample points (no dependence on mesh's acceptance criterion)
  for(let m=0;m<=8;m++)for(let n=0;n<=8-m;n++){
   const p=add(add(mul(a,m/8),mul(b,n/8)),mul(c,1-(m+n)/8));
   const d=distH(H,p);tri=Math.min(tri,d);if(d < -1e-8)inside++;
  }
 }
 for(let i=0;i<G.segs.length;i+=2){for(let j=0;j<=8;j++)seg=Math.min(seg,distH(H,add(mul(G.segs[i],j/8),mul(G.segs[i+1],1-j/8))));}
 for(let i=0;i<G.hsegs.length;i+=2){for(let j=0;j<=8;j++)trace=Math.min(trace,distH(H,add(mul(G.hsegs[i],j/8),mul(G.hsegs[i+1],1-j/8))));}
 console.log(JSON.stringify({mode,u,tris:pts.length/3,vertex,tri,seg,trace,inside}));
}
})();
`,{console});
