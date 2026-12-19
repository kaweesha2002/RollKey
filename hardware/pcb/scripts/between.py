# report tracks that pass between two neighbouring pads (pad pitch <= 5.2 mm)
import pcbnew, sys, math, itertools
b = pcbnew.LoadBoard(sys.argv[1])
MAXP = float(sys.argv[2]) if len(sys.argv) > 2 else 5.2
def seg_inter(p1, p2, q1, q2):
    def o(a, b, c): return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    return o(p1,p2,q1)*o(p1,p2,q2) < 0 and o(q1,q2,p1)*o(q1,q2,p2) < 0
pads=[]; owner={}
for f in b.GetFootprints():
    for p in f.Pads(): pads.append(p); owner[id(p)]=f.GetReference()
tr = [t for t in b.GetTracks() if t.GetClass() == 'PCB_TRACK']
pairs = []
for a, c in itertools.combinations(pads, 2):
    pa, pc = a.GetPosition(), c.GetPosition()
    dd = math.hypot(pa.x-pc.x, pa.y-pc.y)/1e6
    gap = dd - min(a.GetSize().x,a.GetSize().y)/2e6 - min(c.GetSize().x,c.GetSize().y)/2e6
    if dd > 0.1 and ((owner[id(a)] == owner[id(c)] and dd <= MAXP) or gap < 2.5):
        pairs.append((a, c))
hits = set()
for a, c in pairs:
    A = (a.GetPosition().x, a.GetPosition().y); C = (c.GetPosition().x, c.GetPosition().y)
    for t in tr:
        if t.GetNetCode() in (a.GetNetCode(), c.GetNetCode()) and a.GetNetCode() != 0: 
            if t.GetNetCode() == a.GetNetCode() == c.GetNetCode(): continue
        if t.GetNetCode() in (a.GetNetCode(), c.GetNetCode()): continue
        S = (t.GetStart().x, t.GetStart().y); E = (t.GetEnd().x, t.GetEnd().y)
        if seg_inter(A, C, S, E):
            if b.GetLayerName(t.GetLayer()) and (a.IsOnLayer(t.GetLayer()) and c.IsOnLayer(t.GetLayer())):
                hits.add((owner[id(a)]+'.'+a.GetNumber(), owner[id(c)]+'.'+c.GetNumber(), t.GetNetname(), b.GetLayerName(t.GetLayer())))
for h in sorted(hits): print('  %s / %s  <- %s on %s' % h)
print(len(hits), 'tracks squeezed between pads')
