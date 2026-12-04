"""Foam cutting templates for the NOLA plane as a printable PDF (no extra libraries).

Run:  python 3d/templates/make_templates.py
Makes 3d/templates/NOLA_foam_templates.pdf:
  - page 1: how to use
  - one overview page per foam sheet with all measurements (scaled down)
  - 1:1 A4 tiles of every sheet: print at 100% / "Actual size", trim on the grey border, tape together

Dimensions are the same as 3d/plane.scad (mm).
"""
import os
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "NOLA_foam_templates.pdf")
MM = 72 / 25.4                      # PDF points per mm
SHEET_W, SHEET_H = 1000, 500        # foam sheet

# ---------------------------------------------------------------- parts (mm, origin = sheet bottom-left)
def rect(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def moved(poly, dx, dy):
    return [(px + dx, py + dy) for px, py in poly]


SPAN, CHORD, KF, AIL_C, AIL_IN, AIL_OUT = 1000, 220, 110, 55, 130, 500   # ailerons run to the tips
HS_SPAN, HS_CHORD, EL_C = 380, 100, 35
FIN_H, FIN_ROOT, FIN_TIP, RUD_C = 150, 130, 80, 40
FUS_L, FUS_H, W_NOSE, W_TAIL, KINK, RISE = 800, 80, 70, 40, 300, 40
FOAM = 3


def fus_w(x):
    return W_NOSE - (W_NOSE - W_TAIL) * x / FUS_L


# Each part: (polygon, label lines, label position, extra lines [(p1, p2, dashed, text)])
sheets = []

# Sheet 1: wing
c = SPAN / 2
wing = [(0, 0)]
for s in (-1, 1):
    pass
# wing bottom: trailing edge along y = 0, leading edge at y = 220, aileron cutouts in the trailing edge
x1, x2, x3, x4 = c - AIL_OUT, c - AIL_IN, c + AIL_IN, c + AIL_OUT
wing = [(0, 0), (x1, 0), (x1, AIL_C), (x2, AIL_C), (x2, 0), (x3, 0), (x3, AIL_C), (x4, AIL_C), (x4, 0),
        (SPAN, 0), (SPAN, CHORD), (0, CHORD)]
wing = [p for i, p in enumerate(wing) if i == 0 or p != wing[i - 1]]   # drop repeats when ailerons reach the tips
if wing[-1] == wing[0]:
    wing.pop()
wing = moved(wing, 0, 10)
AIL_LEN = AIL_OUT - AIL_IN - 1          # piece cut from the notch, 1 mm trimmed off the inner end
sheet1 = {
    "title": "SHEET 1: WING (bottom layer, KF top layer, ailerons)",
    "parts": [
        (wing, ["WING BOTTOM 1000 x 220", "leading edge = top edge"], (330, 175), [
            ((c, 10), (c, 230), True, "centre: cut here for dihedral"),
            ((0, 10 + CHORD - KF), (SPAN, 10 + CHORD - KF), True, "KF top layer back edge (110 from LE)"),
        ]),
        (rect(20, 250, AIL_LEN, AIL_C), [f"AILERON L  {AIL_LEN} x {AIL_C}", "(or use the piece cut from the notch)"], (110, 280), []),
        (rect(420, 250, AIL_LEN, AIL_C), [f"AILERON R  {AIL_LEN} x {AIL_C}"], (510, 280), []),
        (rect(0, 330, SPAN, KF), ["KF TOP LAYER 1000 x 110", "glue on the front half of the wing"], (330, 395), []),
    ],
    "dims": [((x1, 10), (x2, 10), f"aileron notch {AIL_OUT - AIL_IN} x {AIL_C} ({AIL_IN}-{AIL_OUT} from centre, to the tip)"),
             ((0, 0), (SPAN, 0), "1000")],
}
sheets.append(sheet1)

# Sheet 2: tail
elev = [(0, 0), (HS_SPAN, 0), (HS_SPAN, EL_C - 1), (HS_SPAN / 2 + 22.5, EL_C - 1), (HS_SPAN / 2 + 22.5, EL_C - 16),
        (HS_SPAN / 2 - 22.5, EL_C - 16), (HS_SPAN / 2 - 22.5, EL_C - 1), (0, EL_C - 1)]
fin = [(0, 0), (FIN_ROOT - RUD_C, 0), (FIN_ROOT - RUD_C, FIN_H), (FIN_ROOT - FIN_TIP, FIN_H)]
sheet2 = {
    "title": "SHEET 2: TAIL (stabiliser, elevator, fin x2, rudder)",
    "parts": [
        (rect(10, 10, HS_SPAN, HS_CHORD - EL_C), ["STABILISER 380 x 65", "hinge edge = top edge"], (120, 40), []),
        (moved(elev, 10, 100), ["ELEVATOR 380 x 34", "notch 45 x 15 (under rudder)"], (40, 108), []),
        (moved(fin, 430, 10), ["FIN", "x2", "glue", "both"], (455, 90), []),
        (moved(fin, 560, 10), ["FIN", "(2nd)"], (585, 90), []),
        (rect(690, 10, RUD_C - 1, FIN_H), ["RUD", "39", "x", "150"], (695, 120), []),
    ],
    "dims": [((430, 10), (520, 10), "90"), ((480, 160), (520, 160), "40"), ((430, 10), (430, 160), "150")],
}
sheets.append(sheet2)

# Sheet 3: fuselage sides
side = [(0, 0), (KINK, 0), (FUS_L, RISE), (FUS_L, FUS_H), (0, FUS_H)]
sheet3 = {
    "title": "SHEET 3: FUSELAGE SIDES x2 + NOSE DOUBLERS x2",
    "parts": [
        (moved(side, 10, 10), ["FUSELAGE SIDE (L)  800 long, nose 80 high, tail 40"], (60, 50), []),
        (moved(side, 10, 110), ["FUSELAGE SIDE (R)"], (60, 150), []),
        (rect(10, 210, KINK, FUS_H), ["NOSE DOUBLER 300 x 80"], (60, 250), []),
        (rect(330, 210, KINK, FUS_H), ["NOSE DOUBLER 300 x 80"], (380, 250), []),
    ],
    "dims": [((10, 10), (310, 10), "300 flat"), ((810, 50), (810, 90), "40"), ((10, 10), (10, 90), "80")],
}
sheets.append(sheet3)

# Sheet 4: top, bottom, formers
tw0, tw1 = W_NOSE - 2 * FOAM, W_TAIL - 2 * FOAM
top = [(0, 0), (FUS_L, (tw0 - tw1) / 2), (FUS_L, (tw0 + tw1) / 2), (0, tw0)]
f1, f2, f3 = fus_w(0) - 2 * FOAM, fus_w(120) - 2 * FOAM, fus_w(340) - 2 * FOAM
fh = FUS_H - 2 * FOAM
sheet4 = {
    "title": "SHEET 4: FUSELAGE TOP + BOTTOM, FORMERS",
    "parts": [
        (moved(top, 10, 10), ["TOP  800 long, 64 wide at nose -> 34 at tail"], (60, 38), []),
        (moved(top, 10, 100), ["BOTTOM (trim tail end to fit the slope)"], (60, 128), []),
        (rect(10, 190, f1, fh), ["F1", "nose", "64x74"], (20, 245), []),
        (rect(100, 190, f2, fh), ["F2", "120mm", "59.5x74"], (108, 245), []),
        (rect(190, 190, f3, fh), ["F3", "340mm", "51x74"], (196, 245), []),
    ],
    "dims": [],
}
sheets.append(sheet4)


# ---------------------------------------------------------------- tiny PDF writer
class PDF:
    def __init__(self):
        self.pages = []

    def page(self, w_mm, h_mm, ops):
        self.pages.append((w_mm * MM, h_mm * MM, "\n".join(ops)))

    def save(self, path):
        objs = []

        def add(data):
            objs.append(data)
            return len(objs)

        font = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
        fontb = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
        pages_id = len(objs) + 1 + 2 * len(self.pages)
        kids = []
        for w, h, content in self.pages:
            raw = zlib.compress(content.encode("latin-1"))
            cid = add(b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(raw) + raw + b"\nendstream")
            pid = add((f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 {w:.2f} {h:.2f}] "
                       f"/Resources << /Font << /F1 {font} 0 R /F2 {fontb} 0 R >> >> /Contents {cid} 0 R >>").encode())
            kids.append(pid)
        add(f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {len(kids)} >>".encode())
        cat = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode())
        out = bytearray(b"%PDF-1.4\n")
        offs = []
        for i, o in enumerate(objs, 1):
            offs.append(len(out))
            out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
        xref = len(out)
        out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
        for o in offs:
            out += f"{o:010d} 00000 n \n".encode()
        out += f"trailer\n<< /Size {len(objs) + 1} /Root {cat} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
        with open(path, "wb") as fh:
            fh.write(out)


def esc(t):
    return t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def text(x, y, size, t, bold=False):
    return f"BT /{'F2' if bold else 'F1'} {size:.2f} Tf {x:.2f} {y:.2f} Td ({esc(t)}) Tj ET"


def poly_ops(poly, close=True):
    o = [f"{poly[0][0]:.2f} {poly[0][1]:.2f} m"] + [f"{x:.2f} {y:.2f} l" for x, y in poly[1:]]
    return o + (["h S"] if close else ["S"])


def draw_sheet(sheet, lw, fs):
    """drawing ops in sheet mm coordinates"""
    o = [f"{lw:.3f} w 0 G 0 g", "[] 0 d"]
    for poly, labels, (lx, ly), extra in sheet["parts"]:
        o += poly_ops(poly)
        for i, ln in enumerate(labels):
            o.append(text(lx, ly - i * fs * 1.3, fs, ln, bold=(i == 0)))
        for p1, p2, dashed, label in extra:
            o += ["0 0 1 RG", f"[{3 * lw * 8:.2f} {2 * lw * 8:.2f}] 0 d" if dashed else "[] 0 d"]
            o += poly_ops([p1, p2], close=False)
            o += ["0 0 1 rg", text(min(p1[0], p2[0]) + 3, max(p1[1], p2[1]) - fs * 1.4 if p1[0] == p2[0] else p1[1] + 2, fs * 0.8, label),
                  "0 G 0 g", "[] 0 d"]
    for (a, b, label) in sheet["dims"]:
        o += ["0.8 0 0 RG 0.8 0 0 rg"] + poly_ops([a, b], close=False)
        o.append(text((a[0] + b[0]) / 2 - 8, (a[1] + b[1]) / 2 - fs * 1.3, fs * 0.8, label))
        o.append("0 G 0 g")
    return o


pdf = PDF()

# page 1: instructions (A4 portrait)
lines = [
    ("NOLA RC plane - foam cutting templates", 16, True),
    ("Foam: 3 mm polyfoam / depron, 4 sheets of 1000 x 500 mm", 11, False),
    ("", 11, False),
    ("PRINTING", 12, True),
    ("Print at 100% / 'Actual size' (NOT 'Fit to page'). Check the 100 mm test line on every", 10, False),
    ("tile with a ruler before cutting anything.", 10, False),
    ("", 10, False),
    ("ASSEMBLY", 12, True),
    ("Each tile is named like  S1 R1 C3  (sheet 1, row 1, column 3). Rows count from the bottom.", 10, False),
    ("Trim each tile on its grey border, lay them out in rows and columns, tape them together", 10, False),
    ("so the black lines continue across the joins. Blank tiles are left out.", 10, False),
    ("", 10, False),
    ("CUTTING", 12, True),
    ("Tape the template onto the foam (or trace it with a pen), then cut with a sharp knife", 10, False),
    ("along a metal ruler in 2-3 light passes. Black = cut line. Blue dashed = guide line, do", 10, False),
    ("not cut through (dihedral centre line, KF layer edge).", 10, False),
    ("Ailerons: the piece you cut out of each wing notch IS the aileron (370 x 55, runs to the tip):", 10, False),
    ("trim 1 mm off its inner end so it does not rub. The separate aileron outlines are spares.", 10, False),
    ("Hinges (ailerons, elevator, rudder are separate pieces): leave a 1 mm gap, tape along the", 10, False),
    ("top, fold the flap fully down and tape the bottom too.", 10, False),
    ("", 10, False),
    ("You can also skip printing: the overview pages give every measurement - draw the parts", 10, False),
    ("straight onto the foam with a ruler and a set square.", 10, False),
    ("", 10, False),
    ("Made from 3d/plane.scad (github.com/ElkanMining/NOLA-RC-plane-W-espnow).", 9, False),
]
ops = ["0 g"]
y = 270
for t, s, b in lines:
    ops.append(text(20 * MM, y * MM, s, t, b))
    y -= s * 0.55 + 2
pdf.page(210, 297, ops)

# overview pages: A4 landscape, sheet scaled to 270 mm wide
SC = 270 / SHEET_W
for i, sh in enumerate(sheets, 1):
    k = SC * MM
    ops = ["0 g", text(13 * MM, 198 * MM, 13, sh["title"], True),
           text(13 * MM, 192 * MM, 9, f"Overview, NOT to scale for cutting (1:{1 / SC:.1f}). All sizes in mm. Sheet 1000 x 500.")]
    ops += ["q", f"{k:.4f} 0 0 {k:.4f} {13 * MM:.2f} {40 * MM:.2f} cm", "0.5 0.5 0.5 RG 1.5 w"] + poly_ops(rect(0, 0, SHEET_W, SHEET_H))
    ops += draw_sheet(sh, lw=1.2, fs=14) + ["Q"]
    pdf.page(297, 210, ops)

# 1:1 tiles: A4 portrait, 10 mm margins
PW, PH, MG = 210, 297, 10
TW, TH = PW - 2 * MG, PH - 2 * MG - 12      # leave room for the header
n_tiles = 0
for i, sh in enumerate(sheets, 1):
    cols = -(-SHEET_W // TW)
    rows = -(-SHEET_H // TH)
    for r in range(rows):
        for cc in range(cols):
            x0, y0 = cc * TW, r * TH
            used = any(min(p[0] for p in poly) < x0 + TW and max(p[0] for p in poly) > x0 and
                       min(p[1] for p in poly) < y0 + TH and max(p[1] for p in poly) > y0
                       for poly, *_ in sh["parts"])
            if not used:
                continue
            n_tiles += 1
            ox, oy = MG, MG
            ops = ["0 g", text(MG * MM, (PH - MG - 5) * MM, 11, f"S{i} R{r + 1} C{cc + 1}", True),
                   text((MG + 32) * MM, (PH - MG - 5) * MM, 8,
                        f"{sh['title'][:60]}  |  print at 100%  |  rows from bottom, columns from left"),
                   # 100 mm test line
                   "0 G 0.6 w", f"{(MG + 90) * MM:.2f} {(PH - MG - 10) * MM:.2f} m {(MG + 190) * MM:.2f} {(PH - MG - 10) * MM:.2f} l S",
                   f"{(MG + 90) * MM:.2f} {(PH - MG - 11.5) * MM:.2f} m {(MG + 90) * MM:.2f} {(PH - MG - 8.5) * MM:.2f} l S",
                   f"{(MG + 190) * MM:.2f} {(PH - MG - 11.5) * MM:.2f} m {(MG + 190) * MM:.2f} {(PH - MG - 8.5) * MM:.2f} l S",
                   text((MG + 125) * MM, (PH - MG - 9) * MM, 7, "100 mm test line"),
                   # tile border (trim line)
                   "0.6 0.6 0.6 RG 0.5 w", f"{ox * MM:.2f} {oy * MM:.2f} {TW * MM:.2f} {TH * MM:.2f} re S",
                   "q", f"{ox * MM:.2f} {oy * MM:.2f} {TW * MM:.2f} {TH * MM:.2f} re W n",
                   f"{MM:.5f} 0 0 {MM:.5f} {(ox - x0) * MM:.3f} {(oy - y0) * MM:.3f} cm"]
            ops += draw_sheet(sh, lw=0.35, fs=5) + ["Q"]
            pdf.page(PW, PH, ops)

pdf.save(OUT)
print(f"{OUT}: {len(pdf.pages)} pages ({len(sheets)} overview + {n_tiles} tiles + 1 info)")
