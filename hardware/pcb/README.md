# Rolling Code Lock – ESP32 carrier PCB (KiCad 7)

Two versions of the same board, 48.3 × 57.3 mm, all parts through-hole:

| Folder | Copper | Notes |
|---|---|---|
| `single_layer_PCB` | bottom only | made to the vendor's single-sided rules: every track at least 0.8 mm (power and ground 1.2 to 1.5 mm), every gap at least 0.5 mm, ground fill 0.8 mm gap with 1.0 mm spokes. One wire link **W1** on the component side. Send `ORDER_bottom_copper_top_view_100pct.pdf` |
| `two_layer_PCB` | top + bottom | for a PCB fab. Same bottom routing; the OLED 3.3 V runs on the top layer (no wire link, no vias). GND pour on both sides. Tracks 0.5 mm / 1.2 mm |

All tracks are hand-placed, straight and at 45°: no track runs between two pins of a part, and none squeezes through a gap narrower than 2.5 mm between parts.

Open the `.kicad_pro` in KiCad 7 or newer. Both boards: 0 unconnected items; the only DRC messages left are cosmetic silkscreen overlaps.
Fab files are in `gerbers/` (also zipped). The single-layer folder has `ORDER_bottom_copper_top_view_100pct.pdf` (bottom copper, top/design view, not mirrored, outline and drill marks, 1:1 on A4) and `assembly_component_side.pdf` showing where every part goes, since the vendor does not print silkscreen.

## Before ordering – check these
1. **ESP32 pin-row spacing** is 25.4 mm (DOIT DevKit V1, 30 pin). Measure yours; if it is 22.86 mm change `ROW` in `scripts/mk_esp32_fp.py` and rebuild.
2. The ESP32 sits on **8.5 mm female sockets**. Low parts are placed under it, and its antenna overhangs the top edge on purpose (better WiFi, smaller board).
3. Fit the two **M3 screws (H1, H2)** before plugging in the ESP32 – they are under it.

## Connectors (all modules plug in after assembly)
| Ref | Type | Pins (pin 1 first) | Goes to |
|---|---|---|---|
| J1 | 1×4 header | VDD(3.3 V), GND, SCK, SDA | OLED (matches schematic order – check your module) |
| J2 | 1×8 header | R1 R2 R3 R4 C1 C2 C3 C4 (pin 1 at bottom, R1) | 4×4 keypad ribbon |
| J3 | JST-XH 2 | +5 V, GND | UPS module 5 V output (module mounted separately, battery side away from board) |
| J4 | JST-XH 4 | IN+ (fused 5 V), IN−, OUT−, OUT+ (9 V) | Boost converter – set it to 9 V **before** connecting the lock |
| J5 | JST-XH 2 | SOL− (MOSFET drain), +9 V | Solenoid lock |
| J6 | JST-XH 4 | Red LED, Green LED, Buzzer, GND | Front-panel harness: LED anodes, buzzer +, common ground (220 Ω resistors are on the board) |

## Parts
U1 ESP32 DevKit V1 30-pin + 2× 1×15 female socket · Q1 IRLZ44N (TO-220, standing) · D1 1N4007 (or 1N5822) · F1 3 A radial fuse 5.08 mm (TR5) or 3 A PTC · C1, C2 470 µF 25 V (10 mm, 5 mm pitch) · C3, C4 100 nF ceramic 5 mm · R1, R2, R3 220 Ω, R4 10 kΩ (mounted standing, 2.54 mm pitch) · W1 insulated wire link (single-layer board only).

## GPIO map (from the schematic)
Red LED D23 · Green LED D19 · Buzzer D18 · MOSFET gate D4 · OLED SCK D22 / SDA D21 · Keypad rows D13 D14 D27 D26, cols D25 D33 D32 D16(RX2).

`scripts/` holds the Python that generated, routed (checked these boards.
