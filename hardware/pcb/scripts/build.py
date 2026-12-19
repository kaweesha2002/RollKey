import pcbnew, sys, os
V = sys.argv[1]            # "single" or "double"
OUT = sys.argv[2]
FP = '/usr/share/kicad/footprints'
LOCAL = os.path.abspath('RollingLock.pretty')
OX, OY = 120.0, 100.0      # absolute position of ESP32 pin 1 (EN)
mm = pcbnew.FromMM
def P(x, y): return pcbnew.VECTOR2I(mm(OX+x), mm(OY+y))

b = pcbnew.BOARD()
b.SetCopperLayerCount(2)
nets = {}
def net(n):
    if n not in nets:
        ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
    return nets[n]

def add(ref, lib, name, x, y, rot, value, pins, silk=None):
    path = LOCAL if lib == 'local' else f'{FP}/{lib}.pretty'
    f = pcbnew.FootprintLoad(path, name)
    f.SetReference(ref); f.SetValue(value)
    b.Add(f)
    f.SetPosition(P(x, y)); f.SetOrientationDegrees(rot)
    for pad in f.Pads():
        n = pins.get(pad.GetNumber())
        if n: pad.SetNet(net(n))
    f.Value().SetVisible(False)
    return f

# ---------------- ESP32 DevKit (2x15 sockets) ----------------
left  = ["EN","VP","VN","D34","D35","D32","D33","D25","D26","D27","D14","D12","D13","GND","VIN"]
right = ["D23","D22","TX0","RX0","D21","D19","D18","D5","TX2","RX2","D4","D2","D15","GND","3V3"]
espnet = {"D32":"KP_C3","D33":"KP_C2","D25":"KP_C1","D26":"KP_R4","D27":"KP_R3","D14":"KP_R2","D13":"KP_R1",
          "GND":"GND","VIN":"+5V","D23":"LED_R_IO","D22":"OLED_SCK","D21":"OLED_SDA","D19":"LED_G_IO",
          "D18":"BUZZER","RX2":"KP_C4","D4":"GATE_IO","3V3":"+3V3"}
pins = {}
for i,n in enumerate(left):
    if n in espnet: pins[str(i+1)] = espnet[n]
for i,n in enumerate(right):
    if n in espnet: pins[str(16+i)] = espnet[n]
add('U1','local','ESP32_DevKitV1_30pin_Socket',0,0,0,'ESP32 DevKit V1 30-pin',pins)

PL = {}   # placement table filled below
exec(open('placement.py').read())
for ref,(lib,name,x,y,rot,val,pinmap) in PL.items():
    add(ref,lib,name,x,y,rot,val,pinmap)

# ---------------- wire jumpers (single layer only) ----------------
def jumper(ref, a, bpos, n1, n2, board=None):
    f = pcbnew.FOOTPRINT(b)
    f.SetFPID(pcbnew.LIB_ID('RollingLock', 'Jumper_Wire'))
    f.SetReference(ref); f.SetValue('wire link')
    f.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    b.Add(f)
    f.SetPosition(P(*a))
    for num, pos, n in (('1', a, n1), ('2', bpos, n2)):
        pd = pcbnew.PAD(f); pd.SetNumber(num); pd.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        pd.SetShape(pcbnew.PAD_SHAPE_CIRCLE); pd.SetSize(pcbnew.VECTOR2I(mm(1.8), mm(1.8)))
        pd.SetDrillSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9)))
        ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); ls.AddLayer(pcbnew.F_Mask); ls.AddLayer(pcbnew.B_Mask)
        pd.SetLayerSet(ls); pd.SetPos0(pcbnew.VECTOR2I(mm(pos[0]-a[0]), mm(pos[1]-a[1]))); f.Add(pd); pd.SetPosition(P(*pos)); pd.SetNet(net(n))
    ln = pcbnew.FP_SHAPE(f); ln.SetShape(pcbnew.SHAPE_T_SEGMENT); ln.SetLayer(pcbnew.F_SilkS)
    ln.SetStart(P(*a)); ln.SetEnd(P(*bpos)); ln.SetWidth(mm(0.4)); f.Add(ln)
    f.Reference().SetPosition(P((a[0]+bpos[0])/2, (a[1]+bpos[1])/2 - 0.9)); f.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
    f.Value().SetVisible(False)
    return f
if V == 'single':
    for ref, (a, bpos, n1, n2) in JUMPERS.items(): jumper(ref, a, bpos, n1, n2)
    routes = PRE
else:
    # two-layer: same bottom routing, the OLED 3.3 V runs on the top layer instead of the wire link
    routes = [r for r in PRE if r[0] not in ('OLED_VDD', '+3V3')] + \
             [('+3V3', 0.5, [(-5.1,-1.27),(-3.6,-2.6),(19.6,-2.6),(19.6,35.56),(25.4,35.56)], 'F')]
for r in routes:
    n, w, pts = r[:3]
    lay = pcbnew.F_Cu if len(r) > 3 else pcbnew.B_Cu
    for p0, p1 in zip(pts, pts[1:]):
        tr = pcbnew.PCB_TRACK(b); tr.SetStart(P(*p0)); tr.SetEnd(P(*p1)); tr.SetWidth(mm(w))
        tr.SetLayer(lay); tr.SetNet(net(n)); tr.SetLocked(True); b.Add(tr)
# ---------------- board outline ----------------
x0,y0,x1,y1 = OUTLINE
R = 1.5
def seg(a,bb):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(P(*a)); s.SetEnd(P(*bb)); s.SetWidth(mm(0.1)); b.Add(s)
def arc(c,st,ang):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetCenter(P(*c)); s.SetStart(P(*st)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T)); s.SetWidth(mm(0.1)); b.Add(s)
seg((x0+R,y0),(x1-R,y0)); seg((x1,y0+R),(x1,y1-R)); seg((x1-R,y1),(x0+R,y1)); seg((x0,y1-R),(x0,y0+R))
arc((x1-R,y0+R),(x1-R,y0),90); arc((x1-R,y1-R),(x1,y1-R),90); arc((x0+R,y1-R),(x0+R,y1),90); arc((x0+R,y0+R),(x0,y0+R),90)

# ---------------- design rules / netclasses ----------------
ds = b.GetDesignSettings()
single = (V == 'single')
sig_w  = 0.8 if single else 0.3
pwr_w  = 1.5 if single else 1.0
clr    = 0.5 if single else 0.2
ds.m_MinClearance = mm(clr)
ds.m_TrackMinWidth = mm(0.25)
ds.m_ViasMinSize = mm(0.6); ds.m_ViasMinDrill = mm(0.3)
ds.m_CopperEdgeClearance = mm(0.5)
b.SynchronizeNetsAndNetClasses(True)
pcbnew.SaveBoard(OUT, b)
print('saved', OUT, 'nets', len(nets))
