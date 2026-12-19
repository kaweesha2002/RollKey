# Generates footprint: ESP32 DOIT DevKit V1, 30 pin, on 2x 1x15 female sockets
import os, uuid
ROW = 25.4      # distance between the two pin rows (measure your board!)
P = 2.54
left  = ["EN","VP","VN","D34","D35","D32","D33","D25","D26","D27","D14","D12","D13","GND","VIN"]
right = ["D23","D22","TX0","RX0","D21","D19","D18","D5","TX2","RX2","D4","D2","D15","GND","3V3"]
# module outline (approx. DOIT 30-pin board 28.3 x 51.5 mm)
mx0, mx1 = ROW/2-14.15, ROW/2+14.15
my0, my1 = -11.0, 14*P+4.9
def u(): return str(uuid.uuid4())
L=[]
L.append('(footprint "ESP32_DevKitV1_30pin_Socket" (version 20221018) (generator pcbnew) (layer "F.Cu")')
L.append('  (descr "ESP32 DOIT DevKit V1 30-pin on two 1x15 2.54mm female sockets, row spacing %.2fmm")'%ROW)
L.append('  (tags "ESP32 DevKit socket")')
L.append('  (attr through_hole)')
L.append('  (fp_text reference "U1" (at %.2f %.2f) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))) (tstamp %s))'%(ROW/2, -2.0, u()))
L.append('  (fp_text value "ESP32_DevKit_V1" (at %.2f %.2f) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))) (tstamp %s))'%(ROW/2, 18, u()))
def line(x0,y0,x1,y1,layer,w):
    L.append('  (fp_line (start %.3f %.3f) (end %.3f %.3f) (stroke (width %.2f) (type solid)) (layer "%s") (tstamp %s))'%(x0,y0,x1,y1,w,layer,u()))
def rect(x0,y0,x1,y1,layer,w):
    line(x0,y0,x1,y0,layer,w); line(x1,y0,x1,y1,layer,w); line(x1,y1,x0,y1,layer,w); line(x0,y1,x0,y0,layer,w)
def text(t,x,y,layer,s=0.7,just=None):
    j = ' (justify %s)'%just if just else ''
    L.append('  (fp_text user "%s" (at %.3f %.3f) (layer "%s") (effects (font (size %.2f %.2f) (thickness %.2f))%s) (tstamp %s))'%(t,x,y,layer,s,s,s*0.15,j,u()))
# fab outline of the dev board + antenna / USB marks
rect(mx0,my0,mx1,my1,"F.Fab",0.1)
text("ANTENNA",ROW/2,my0+2,"F.Fab",1)
text("USB",ROW/2,my1-2,"F.Fab",1)
# silkscreen: socket outlines
for x in (0, ROW):
    rect(x-1.33,-1.33,x+1.33,14*P+1.33,"F.SilkS",0.12)
# courtyard only around sockets (low parts may sit under the board, sockets are 8.5mm high)
for x in (0, ROW):
    rect(x-1.8,-1.8,x+1.8,14*P+1.8,"F.CrtYd",0.05)
# pin labels on silkscreen, inside the rows
for i,n in enumerate(left):
    text(n, 1.5, i*P, "F.SilkS", 0.8, "left")
for i,n in enumerate(right):
    text(n, ROW-1.5, i*P, "F.SilkS", 0.8, "right")
for i,n in enumerate(left):
    shape = "rect" if i==0 else "oval"
    L.append('  (pad "%d" thru_hole %s (at 0 %.2f) (size 1.7 1.7) (drill 1) (layers "*.Cu" "*.Mask") (tstamp %s))'%(i+1,shape,i*P,u()))
for i,n in enumerate(right):
    L.append('  (pad "%d" thru_hole oval (at %.2f %.2f) (size 1.7 1.7) (drill 1) (layers "*.Cu" "*.Mask") (tstamp %s))'%(16+i,ROW,i*P,u()))
L.append(')')
os.makedirs("RollingLock.pretty",exist_ok=True)
open("RollingLock.pretty/ESP32_DevKitV1_30pin_Socket.kicad_mod","w").write("\n".join(L)+"\n")
print("ok")
