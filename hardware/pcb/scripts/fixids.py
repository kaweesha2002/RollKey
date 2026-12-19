import pcbnew, sys
exec(open('placement.py').read().replace("V == 'single'", "True"))
b = pcbnew.LoadBoard(sys.argv[1])
for f in b.GetFootprints():
    r = f.GetReference()
    if r in PL: f.SetFPID(pcbnew.LIB_ID(PL[r][0], PL[r][1]))
    elif r == 'U1': f.SetFPID(pcbnew.LIB_ID('RollingLock', 'ESP32_DevKitV1_30pin_Socket'))
    elif r.startswith('W'): f.SetFPID(pcbnew.LIB_ID('RollingLock', 'Jumper_Wire'))
pcbnew.SaveBoard(sys.argv[1], b)
