from itertools import product
# Fixed initial address geometry per C13/C18: g -> h.
def step(t, lo, branch):
    if branch=='Qc': return t, (t-1 if lo==t else t)
    if branch=='Qt': return 2*lo+1-t,lo
    raise ValueError(branch)
for g,h in product(('Qc','Qt'),repeat=2):
    tg,lg=step(0,0,g)
    th,lh=step(1,1,h)
    same=tg==th
    attached=th in (lg,lg+1) and not same
    print(g,h,'g=',(tg,(lg,lg+1)),'h=',(th,(lh,lh+1)),'collision=',same,'named link retained=',attached)
    assert not attached
