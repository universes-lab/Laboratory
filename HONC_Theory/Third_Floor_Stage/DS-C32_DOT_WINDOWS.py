"""All window-neighbour cells: independent minimum separation from *every* solid trajectory."""
from pathlib import Path
src=Path('DS-C32_DOT_CHECK.py').read_text().split("old=json.load")[0]
exec(src)
F=J['foam']; W=np.array(F['sites']); L=F['box_side']; center=np.array(F['box_center']); occ=F['occupied']; size=len(W)
s=W[:,:3]-center; w=W[:,3]; shifts=np.array(list(itertools.product((-1,0,1),repeat=3)))*L
im=(s[None]+shifts[:,None]).reshape(-1,3); wi=np.tile(w,27); ids=np.tile(np.arange(size),27)
def geom(i):
 d=im-s[i]; l=np.linalg.norm(d,axis=1); j=np.flatnonzero(l>1e-10);d=d[j];l=l[j];U=d/l[:,None];H=(l*l+w[i]-wi[j])/(2*l);use=l<6.2
 V=HalfspaceIntersection(np.c_[U[use],-H[use]],np.zeros(3)).intersections; vals=V@U.T-H;assert vals.max()<1e-8
 active=np.flatnonzero((np.abs(vals)<1e-8).sum(0)>=3)
 return U[active],H[active],ids[j[active]],j[active],V
win=set()
for k in F['pore_cells']:
 U,H,ix,j,V=geom(k);win.update(map(int,ix[ix>=len(occ)]))
win-=set(F['pore_cells'])
for i in sorted(win):
 U,H,ix,j,V=geom(i);c=W[i,:3]
 t=((A-c)@U.T-H-.5-.5*np.sqrt(np.maximum(0,1-(T@U.T)**2))).max(1).min()
 r=min(((P-c)@U.T-H).max(1).min()-e for P,e,_ in samples.values());g=((guest-c)@U.T-H-1).max(1).min()
 print('window neighbour',i,'conservative separation',min(t,r,g))
