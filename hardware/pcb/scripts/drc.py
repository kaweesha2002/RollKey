import pcbnew, sys, re
b = pcbnew.LoadBoard(sys.argv[1])
out = sys.argv[1][:-10] + '_drc.rpt'
ok = pcbnew.WriteDRCReport(b, out, pcbnew.EDA_UNITS_MILLIMETRES, True)
t = open(out).read()
print('\n'.join(l for l in t.split('\n') if l.startswith('**')))
