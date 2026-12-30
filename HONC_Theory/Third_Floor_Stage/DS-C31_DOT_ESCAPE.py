"""Re-use independent geometry functions, not Claude's script. Search verified alternative outgoing rays."""
from pathlib import Path
src=Path('DS-C31_DOT_CHECK.py').read_text()
exec(src.split("F=J['foam']")[0])
for k,z in enumerate(J['pores'],1):
    for q,path in enumerate(z['ways_out'],1):
        p=np.array(path); c=p[0]; end=p[-1]; forward=end-c; forward/=np.linalg.norm(forward)
        last=end-p[-2]; last/=np.linalg.norm(last)
        candidates=[last,forward]+list(np.eye(3))+list(-np.eye(3))
        for i in range(72):
            zz=1-2*(i+.5)/72; phi=i*np.pi*(3-np.sqrt(5)); candidates.append(np.array([np.sqrt(1-zz*zz)*np.cos(phi),np.sqrt(1-zz*zz)*np.sin(phi),zz]))
        best=None
        for u in candidates:
            if u@forward<0: continue
            need=max(0,np.max((np.vstack([A,guest])-end)@u)+4.)
            target=end+need*u
            b=path_bound(np.vstack([end,target]))
            if b>1.01:
                best=(u, target, b); break
        assert best is not None, (k,q)
        print(k,q,'ray direction',np.round(best[0],10),'endpoint',np.round(best[1],10),'clearance lower bound',best[2])
