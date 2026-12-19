import pcbnew, sys, json, os
V, PCB = sys.argv[1], sys.argv[2]
single = V == 'single'
OX, OY = 120.0, 100.0
mm = pcbnew.FromMM
def P(x, y): return pcbnew.VECTOR2I(mm(OX+x), mm(OY+y))
b = pcbnew.LoadBoard(PCB)
for z in list(b.Zones()): b.Remove(z)
for d in list(b.GetDrawings()):
    if d.GetClass() == 'PCB_TEXT': b.Remove(d)

def text(s, x, y, layer, h=1.0, mirror=False, rot=0, bold=False):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(h*0.15 if not bold else h*0.2))
    t.SetMirrored(mirror); t.SetTextAngleDegrees(rot); b.Add(t); return t

title = 'single layer PCB' if single else 'two layer PCB'
text(title, 11.2, 14.6, pcbnew.F_SilkS, 1.2, bold=True)
text('Rolling Code Lock', 11.2, 16.6, pcbnew.F_SilkS, 0.8)
text('M3 screws first', 11.2, 18.2, pcbnew.F_SilkS, 0.8)
if single:
    text(title, 10.0, 21.5, pcbnew.B_Cu, 1.0, mirror=True, bold=True)   # readable from copper side
else:
    text(title, 11.2, 14.8, pcbnew.B_SilkS, 1.2, mirror=True, bold=True)
# connector pin labels (headers)
for i, s in enumerate(['VDD', 'GND', 'SCK', 'SDA']):
    t = text(s, -7.6, -1.27 + i*2.54, pcbnew.F_SilkS, 0.8); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
for i, s in enumerate(['C4', 'C3', 'C2', 'C1', 'R4', 'R3', 'R2', 'R1']):
    t = text(s, -7.6, 10.16 + i*2.54, pcbnew.F_SilkS, 0.8); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)

# ground pour(s)
x0, y0, x1, y1 = -9.4, -5.6, 38.8, 51.6
layers = [pcbnew.B_Cu] if single else [pcbnew.F_Cu, pcbnew.B_Cu]
gnd = b.FindNet('GND')
for L in layers:
    z = pcbnew.ZONE(b); z.SetLayer(L); z.SetNet(gnd)
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)): ol.Append(mm(OX+x), mm(OY+y))
    z.SetLocalClearance(mm(0.8 if single else 0.3))
    z.SetMinThickness(mm(0.8 if single else 0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.8 if single else 0.5)); z.SetThermalReliefSpokeWidth(mm(1.0 if single else 0.6))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName('GND_' + b.GetLayerName(L))
    b.Add(z)
filler = pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)

# project file: net classes + rule tweaks
pro = PCB[:-10] + '.kicad_pro'
j = json.load(open(pro))
ns = j.setdefault('net_settings', {})
dflt = dict(ns['classes'][0]) if ns.get('classes') else {}
sig, pw, clr = (0.8, 1.5, 0.5) if single else (0.5, 1.2, 0.2)
dflt.update({'name': 'Default', 'track_width': sig, 'clearance': clr, 'via_diameter': 0.8, 'via_drill': 0.4})
pwr = dict(dflt); pwr.update({'name': 'Power', 'track_width': pw})
ns['classes'] = [dflt, pwr]
ns['netclass_patterns'] = [{'netclass': 'Power', 'pattern': n} for n in ['GND', '+5V', '+5V_F', '+9V', 'SOL-']]
r = j['board']['design_settings']['rules']
r['min_text_height'] = 0.7
r['min_clearance'] = clr
r['min_track_width'] = 0.8 if single else 0.2
j['board']['design_settings'].setdefault('rule_severities', {})['lib_footprint_issues'] = 'ignore'
j['board']['design_settings']['rule_severities']['lib_footprint_mismatch'] = 'ignore'
json.dump(j, open(pro, 'w'), indent=2)
print('finished', PCB)
