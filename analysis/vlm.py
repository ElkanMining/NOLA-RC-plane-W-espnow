"""
Vortex Lattice Method (VLM) aerodynamic test for the NOLA RC trainer.

Pure Python, no extra libraries:   python analysis/vlm.py

Models the wing (with dihedral) and the horizontal tail as flat lifting
surfaces made of horseshoe vortices. Gives lift slope, neutral point,
static margin, induced drag / span efficiency and trim speeds.
Profile (skin friction + fuselage) drag is NOT computed by VLM; an estimated
CD0 is added separately and is marked as an estimate.

Coordinates: x aft (from wing leading edge), y right, z up. Units: m, N, s.
"""
import math

# ---------------- geometry (matches 3d/plane.scad) ----------------
SPAN, CHORD, DIHEDRAL_DEG = 1.000, 0.220, 3.0
HT_SPAN, HT_CHORD, HT_X = 0.380, 0.100, 0.570   # stab LE is 570 mm behind wing LE
HT_Z = -0.030                                    # small offset: keeps the tail out of the wake sheet
CG_X = 0.0610                                    # 61 mm behind wing LE (CG calculator result)

NW_SPAN, NW_CHORD = 24, 4     # wing panels per half... (total spanwise = 2*NW_SPAN)
NT_SPAN, NT_CHORD = 8, 2      # tail panels per half

RHO = 1.16                    # air density at 30 C, sea level (kg/m3)
G = 9.81
CD0_EST = 0.045               # estimated profile + fuselage drag (flat foam, exposed parts)
CL_MAX_EST = 1.0              # flat-plate KF wing, conservative
CASES = [("Budget", 0.650), ("Better", 0.700)]   # flying weight in kg

S_REF = SPAN * CHORD
AR = SPAN ** 2 / S_REF


def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def scale(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))


def segment(p, a, b, core=1e-14):
    """Velocity at p induced by a unit-strength vortex segment a->b (Biot-Savart)."""
    r1, r2 = sub(p, a), sub(p, b)
    c = cross(r1, r2)
    c2 = dot(c, c)
    n1, n2 = norm(r1), norm(r2)
    if c2 < core or n1 < 1e-9 or n2 < 1e-9:
        return (0.0, 0.0, 0.0)
    r0 = sub(b, a)
    k = (dot(r0, r1) / n1 - dot(r0, r2) / n2) / (4 * math.pi * c2)
    return scale(c, k)


FAR = 50.0  # trailing legs run 50 m downstream (effectively infinite)


def horseshoe(p, a, b, bound=True):
    """Unit horseshoe: trailing leg from far -> a, bound a -> b, trailing b -> far."""
    a_far, b_far = (a[0] + FAR, a[1], a[2]), (b[0] + FAR, b[1], b[2])
    v = add(segment(p, a_far, a), segment(p, b, b_far))
    if bound:
        v = add(v, segment(p, a, b))
    return v


def make_surface(span, chord, x0, z0, dihedral_deg, n_span, n_chord, tag):
    """Panels for a rectangular surface, both halves. Returns list of dicts."""
    panels = []
    d = math.radians(dihedral_deg)
    half = span / 2
    for side in (-1, 1):
        for i in range(n_span):
            s0, s1 = i * half / n_span, (i + 1) * half / n_span
            if side < 0:
                s0, s1 = -s1, -s0
            for j in range(n_chord):
                xa = x0 + j * chord / n_chord
                dx = chord / n_chord

                def pt(s, x):
                    return (x, s * math.cos(d), z0 + abs(s) * math.sin(d))

                a = pt(s0, xa + dx / 4)          # bound vortex at 1/4 panel chord
                b = pt(s1, xa + dx / 4)
                sm = (s0 + s1) / 2
                cp = pt(sm, xa + 3 * dx / 4)     # control point at 3/4 panel chord
                phi = d if sm > 0 else -d
                n = (0.0, -math.sin(phi), math.cos(phi))
                panels.append({"a": a, "b": b, "cp": cp, "n": n, "tag": tag,
                               "x_mid": (a[0] + b[0]) / 2, "y_mid": (a[1] + b[1]) / 2})
    return panels


def solve(A, rhs):
    """Gaussian elimination with partial pivoting."""
    n = len(rhs)
    M = [row[:] + [rhs[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            if f:
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))) / M[r][r]
    return x


panels = (make_surface(SPAN, CHORD, 0.0, 0.0, DIHEDRAL_DEG, NW_SPAN, NW_CHORD, "wing") +
          make_surface(HT_SPAN, HT_CHORD, HT_X, HT_Z, 0.0, NT_SPAN, NT_CHORD, "tail"))
N = len(panels)
AIC = [[dot(horseshoe(pi["cp"], pj["a"], pj["b"]), pi["n"]) for pj in panels] for pi in panels]


def run(alpha_deg):
    al = math.radians(alpha_deg)
    vinf = (math.cos(al), 0.0, math.sin(al))
    gam = solve(AIC, [-dot(vinf, p["n"]) for p in panels])
    lift = {"wing": 0.0, "tail": 0.0}
    moment_le = 0.0           # lift moment about wing LE (nose-down positive)
    di = 0.0
    for p, g in zip(panels, gam):
        l = sub(p["b"], p["a"])
        f = scale(cross(vinf, l), RHO * g)            # Kutta-Joukowski (unit speed)
        L = f[2] * math.cos(al) - f[0] * math.sin(al)
        lift[p["tag"]] += L
        moment_le += L * p["x_mid"]
        # induced drag (near field): downwash from all trailing legs at the bound vortex midpoint
        mid = scale(add(p["a"], p["b"]), 0.5)
        w = (0.0, 0.0, 0.0)
        for pj, gj in zip(panels, gam):
            w = add(w, scale(horseshoe(mid, pj["a"], pj["b"], bound=False), gj))
        fi = scale(cross(w, l), RHO * g)
        di += fi[0] * math.cos(al) + fi[2] * math.sin(al)
    q = 0.5 * RHO
    return {"alpha": alpha_deg, "CL": (lift["wing"] + lift["tail"]) / (q * S_REF),
            "CL_wing": lift["wing"] / (q * S_REF), "CL_tail": lift["tail"] / (q * S_REF),
            "M": moment_le, "L": lift["wing"] + lift["tail"], "CDi": di / (q * S_REF), "gam": gam}


r0, r1 = run(0.0), run(4.0)
dCL = (r1["CL"] - r0["CL"]) / math.radians(4.0)
x_np = (r1["M"] - r0["M"]) / (r1["L"] - r0["L"])
sm = (x_np - CG_X) / CHORD
e = r1["CL"] ** 2 / (math.pi * AR * r1["CDi"]) if r1["CDi"] > 0 else float("nan")
tail_share = (r1["CL_tail"] - r0["CL_tail"]) / (r1["CL"] - r0["CL"])

print("NOLA RC trainer - Vortex Lattice Method results")
print("=" * 56)
print(f"Wing: span {SPAN*1000:.0f} mm, chord {CHORD*1000:.0f} mm, area {S_REF*100:.1f} dm2, "
      f"aspect ratio {AR:.2f}, dihedral {DIHEDRAL_DEG:.0f} deg")
print(f"Tail: span {HT_SPAN*1000:.0f} mm, chord {HT_CHORD*1000:.0f} mm, LE {HT_X*1000:.0f} mm behind wing LE")
print(f"Panels: {N}")
print()
print(f"Lift slope (whole plane)   CL_alpha = {dCL:.2f} per rad ({dCL*math.pi/180:.4f} per deg)")
print(f"Tail share of lift slope   {tail_share*100:.1f} %")
print(f"Span efficiency e          {e:.2f}")
print(f"Neutral point              {x_np*1000:.1f} mm behind wing LE")
print(f"CG (calculator)            {CG_X*1000:.1f} mm behind wing LE")
print(f"Static margin              {sm*100:.1f} % of chord  ({'STABLE' if sm > 0.05 else 'CHECK'})")
print()
print("alpha  CL     CL_wing  CL_tail  CDi")
for a in (0, 2, 4, 6, 8):
    r = run(float(a))
    print(f"{a:4d}  {r['CL']:.3f}  {r['CL_wing']:.3f}    {r['CL_tail']:.3f}    {r['CDi']:.4f}")
print()
e = min(e, 0.85)   # VLM e ignores the fuselage and wing-tip losses; 0.85 is a realistic cap
print(f"Span efficiency used for the speed estimates: {e:.2f}")
for name, m in CASES:
    W = m * G
    v_stall = math.sqrt(2 * W / (RHO * S_REF * CL_MAX_EST))
    v_best = math.sqrt(2 * W / (RHO * S_REF)) / (math.pi * AR * e * CD0_EST) ** 0.25
    cl_best = math.sqrt(math.pi * AR * e * CD0_EST)
    ld_max = cl_best / (2 * CD0_EST)
    print(f"{name} ({m*1000:.0f} g): stall {v_stall*3.6:.1f} km/h, best glide {v_best*3.6:.1f} km/h "
          f"(CL {cl_best:.2f}), max L/D ~{ld_max:.1f} (CD0 estimate {CD0_EST})")
