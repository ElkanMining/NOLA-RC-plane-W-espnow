"""Build the NOLA plane for PicaSim from the same dimensions as 3d/plane.scad.

Writes:
  picasim/NOLA/Aeroplane.xml   physics (wings, tail, fin, fuselage, motor, masses)
  picasim/NOLA/NOLA.ac         simple 3D model (AC3D text format) with moving control surfaces
  picasim/NOLA.xml             PicaSim plane settings (launch, camera, title)

Install into PicaSim with:  python picasim/make_nola.py --install
(copies to <PicaSim>/UserData/Aeroplanes/NOLA and <PicaSim>/UserSettings/aeroplane/NOLA.xml)

Coordinates
  Physics (Aeroplane.xml): metres, X forward, Y left, Z up, origin at the balance point (CG).
  Model (.ac):             X right, Y up, Z backward (nose towards -Z), same origin.
"""
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "NOLA")
PICASIM = r"C:\Program Files (x86)\PicaSim"

# ---- dimensions from 3d/plane.scad (mm) ----
SPAN, CHORD, KF_CHORD = 1000, 220, 110
AIL_CHORD, AIL_IN, AIL_OUT = 55, 130, 500   # ailerons run to the tips
DIHEDRAL = 3.0
WING_LE_X = 120                     # wing leading edge behind the firewall
CG_BEHIND_LE = 61                   # balance point
FUS_LEN, FUS_H, FUS_W_NOSE, FUS_W_TAIL = 800, 80, 70, 40
BOTTOM_KINK_X, TAIL_RISE = 300, 40
HSTAB_SPAN, HSTAB_CHORD, ELEV_CHORD, HSTAB_X = 380, 100, 35, 690
FIN_H, FIN_ROOT, FIN_TIP, RUD_CHORD = 150, 130, 80, 40
THRUST_Z = 45                       # motor shaft above fuselage bottom
PROP_D_IN, PROP_PITCH_IN = 10, 4.5  # 1045 prop
FOAM = 3
MASS_TOTAL = 0.70                   # kg, flying weight with the 2200 mAh battery

CG = WING_LE_X + CG_BEHIND_LE       # mm behind the nose


def px(mm_from_nose):
    """distance behind the nose (mm) -> physics X (m), forward positive"""
    return (CG - mm_from_nose) / 1000.0


def m(mm):
    return mm / 1000.0


T = math.tan(math.radians(DIHEDRAL))

# ---------------------------------------------------------------- 3D model
class Model:
    def __init__(self):
        self.materials = []
        self.objects = []

    def mat(self, name, r, g, b):
        self.materials.append((name, r, g, b))
        return len(self.materials) - 1

    def obj(self, name, mat, quads):
        """quads: list of 4-point faces in physics coordinates (x fwd, y left, z up)"""
        verts, faces = [], []
        for q in quads:
            idx = []
            for p in q:
                mp = (-p[1], p[2], -p[0])          # physics -> model
                if mp not in verts:
                    verts.append(mp)
                idx.append(verts.index(mp))
            faces.append(idx)
        self.objects.append((name, mat, verts, faces))

    def write(self, path):
        L = ["AC3Db"]
        for n, r, g, b in self.materials:
            L.append(f'MATERIAL "{n}" rgb {r} {g} {b}  amb 0.4 0.4 0.4  emis 0 0 0  spec 0.2 0.2 0.2  shi 32  trans 0')
        L += ["OBJECT world", f"kids {len(self.objects)}"]
        for name, mat, verts, faces in self.objects:
            L += ["OBJECT poly", f'name "{name}"', "crease 30.000000", f"numvert {len(verts)}"]
            L += [f"{v[0]:.5f} {v[1]:.5f} {v[2]:.5f}" for v in verts]
            L.append(f"numsurf {len(faces)}")
            for f in faces:
                L += ["SURF 0x30", f"mat {mat}", "refs 4"] + [f"{i} 0 0" for i in f]
            L.append("kids 0")
        with open(path, "w", newline="\n") as fh:
            fh.write("\n".join(L) + "\n")


def box(c):
    """c: 8 corners, bottom 4 then top 4, each ring in the same order"""
    b, t = c[:4], c[4:]
    return [b[::-1], t,
            [b[0], b[1], t[1], t[0]], [b[1], b[2], t[2], t[1]],
            [b[2], b[3], t[3], t[2]], [b[3], b[0], t[0], t[3]]]


def plate(x0, x1, y0, y1, z0, thick, dihedral=True):
    """flat panel from x0 (front) to x1 (back), y0..y1 (left positive), bottom at z0 (+ dihedral)"""
    def z(y):
        return z0 + (abs(y) * T if dihedral else 0)
    ring = [(x0, y0, z(y0)), (x1, y0, z(y0)), (x1, y1, z(y1)), (x0, y1, z(y1))]
    return box(ring + [(p[0], p[1], p[2] + thick) for p in ring])


def fin_shape(x_front_root, x_front_tip, x_back, z0, h, half_t):
    ring = [(x_front_root, half_t, z0), (x_back, half_t, z0), (x_back, -half_t, z0), (x_front_root, -half_t, z0)]
    top = [(x_front_tip, half_t, z0 + h), (x_back, half_t, z0 + h), (x_back, -half_t, z0 + h), (x_front_tip, -half_t, z0 + h)]
    return box(ring + top)


def build_model():
    M = Model()
    white = M.mat("foam", 0.95, 0.95, 0.95)
    red = M.mat("surfaces", 0.85, 0.1, 0.1)
    grey = M.mat("motor", 0.35, 0.35, 0.35)
    black = M.mat("prop", 0.05, 0.05, 0.05)

    # fuselage: top at z = 0 (wing sits on it), bottom rises towards the tail
    def ring(xn, z_bot):
        w = m(FUS_W_NOSE - (FUS_W_NOSE - FUS_W_TAIL) * xn / FUS_LEN) / 2
        x = px(xn)
        return [(x, w, z_bot), (x, -w, z_bot), (x, -w, 0.0), (x, w, 0.0)]
    r0, r1, r2 = ring(0, -m(FUS_H)), ring(BOTTOM_KINK_X, -m(FUS_H)), ring(FUS_LEN, -m(FUS_H - TAIL_RISE))
    fus = []
    for a, b in ((r0, r1), (r1, r2)):
        for i in range(4):
            j = (i + 1) % 4
            fus.append([a[i], a[j], b[j], b[i]])
    fus += [r0[::-1], r2]
    M.obj("Fuselage", white, fus)

    # wing: bottom sheet (ailerons cut out) + KF top layer, both with dihedral
    le, te = px(WING_LE_X), px(WING_LE_X + CHORD)
    hinge = px(WING_LE_X + CHORD - AIL_CHORD)
    kf_back = px(WING_LE_X + KF_CHORD)
    wing = []
    for s in (1, -1):
        wing += plate(le, te, 0, s * m(AIL_IN), 0, m(FOAM))
        wing += plate(le, hinge, s * m(AIL_IN), s * m(AIL_OUT), 0, m(FOAM))
        if AIL_OUT < SPAN / 2:
            wing += plate(le, te, s * m(AIL_OUT), s * m(SPAN / 2), 0, m(FOAM))
        wing += plate(le, kf_back, 0, s * m(SPAN / 2), m(FOAM), m(FOAM))
    M.obj("Wing", white, wing)
    M.obj("AileronLeft", red, plate(hinge - 0.001, te, m(AIL_IN), m(AIL_OUT), 0, m(FOAM)))
    M.obj("AileronRight", red, plate(hinge - 0.001, te, -m(AIL_IN), -m(AIL_OUT), 0, m(FOAM)))

    # tail
    st_le, st_te = px(HSTAB_X), px(HSTAB_X + HSTAB_CHORD)
    el_hinge = px(HSTAB_X + HSTAB_CHORD - ELEV_CHORD)
    hs = m(HSTAB_SPAN) / 2
    M.obj("Stabiliser", white, plate(st_le, el_hinge, -hs, hs, 0, m(FOAM), dihedral=False))
    M.obj("Elevator", red, plate(el_hinge - 0.001, st_te, -hs, hs, 0, m(FOAM), dihedral=False))
    fin_back = st_te
    rud_hinge = px(HSTAB_X + HSTAB_CHORD - RUD_CHORD)
    fin_front_root = px(HSTAB_X + HSTAB_CHORD - FIN_ROOT)
    fin_front_tip = px(HSTAB_X + HSTAB_CHORD - FIN_TIP)
    M.obj("Fin", white, fin_shape(fin_front_root, fin_front_tip, rud_hinge, m(FOAM), m(FIN_H), m(FOAM) / 2))
    M.obj("Rudder", red, fin_shape(rud_hinge - 0.001, rud_hinge - 0.001, fin_back, m(FOAM), m(FIN_H), m(FOAM) / 2))

    # motor and propeller
    zt = -m(FUS_H - THRUST_Z)
    nose = px(0)
    M.obj("Motor", grey, box([(nose, 0.014, zt - 0.014), (nose + 0.03, 0.014, zt - 0.014),
                              (nose + 0.03, -0.014, zt - 0.014), (nose, -0.014, zt - 0.014),
                              (nose, 0.014, zt + 0.014), (nose + 0.03, 0.014, zt + 0.014),
                              (nose + 0.03, -0.014, zt + 0.014), (nose, -0.014, zt + 0.014)]))
    pr = PROP_D_IN * 0.0254 / 2
    xp = nose + 0.035
    M.obj("Propeller", black, box([(xp, pr, zt - 0.008), (xp + 0.004, pr, zt - 0.008),
                                   (xp + 0.004, -pr, zt - 0.008), (xp, -pr, zt - 0.008),
                                   (xp, pr, zt + 0.008), (xp + 0.004, pr, zt + 0.008),
                                   (xp + 0.004, -pr, zt + 0.008), (xp, -pr, zt + 0.008)]))
    return M, dict(le=le, te=te, hinge=hinge, st_te=st_te, el_hinge=el_hinge,
                   rud_hinge=rud_hinge, zt=zt, xp=xp, pr=pr)


def mp(p):
    """physics point -> model point string attributes"""
    return (-p[1], p[2], -p[0])


def hinge_attrs(p1, p2):
    a, b = mp(p1), mp(p2)
    return (f'hingePoint1X="{a[0]:.4f}" hingePoint1Y="{a[1]:.4f}" hingePoint1Z="{a[2]:.4f}"\n    '
            f'hingePoint2X="{b[0]:.4f}" hingePoint2Y="{b[1]:.4f}" hingePoint2Z="{b[2]:.4f}"')


# ---------------------------------------------------------------- physics
def build_physics(g):
    chord_c = (g["le"] + g["te"]) / 2
    stab_c = (px(HSTAB_X) + g["st_te"]) / 2
    fin_mean = (FIN_ROOT + FIN_TIP) / 2
    fin_c = g["st_te"] + m(fin_mean) / 2
    fus_c = px(FUS_LEN / 2)

    masses = {"wing_in": 0.02, "wing_out": 0.05, "tail": 0.03, "fin": 0.015, "fuselage": 0.10, "servos": 0.06}
    moment = (2 * masses["wing_in"] * chord_c + 2 * masses["wing_out"] * chord_c + masses["tail"] * stab_c
              + masses["fin"] * fin_c + masses["fuselage"] * fus_c + masses["servos"] * (-0.05))
    used = 2 * masses["wing_in"] + 2 * masses["wing_out"] + masses["tail"] + masses["fin"] + masses["fuselage"] + masses["servos"]
    nose_mass = MASS_TOTAL - used
    nose_x = -moment / nose_mass                      # puts the CG exactly at the origin
    zt = g["zt"]
    out_y = m(AIL_IN)
    hinge_x = g["hinge"]

    return f"""<!--
NOLA - 1 m foam KFm2 trainer (ElkanMining/NOLA-RC-plane-W-espnow), generated by picasim/make_nola.py
Aileron, elevator, rudder, throttle. Balance point 61 mm behind the wing leading edge. {MASS_TOTAL} kg.
-->

<Misc
  launchOffsetX="2.0"
  launchOffsetY="0.0"
  launchOffsetZ="0.2"
  launchSpeed="8.0"
/>
<Physics>
  <Dynamics
    wingSpan="{m(SPAN):.3f}"
    wingChord="{m(CHORD):.3f}"
    CMRollFromY="0.1"
    friction="0.5"
    frictionScaleX="1"
    frictionScaleY="2"
    frictionScaleZ="2"
    />

  <Aerodynamics>
    <!-- X forward, Y left, Z up. Wing positions: centre of chord, at the inner end of the span -->

    <Wing
      name="FuselageVertical"
      aerofoil="SystemData/Aerofoils/Symmetric/NACA0009"
      numSections="1"
      mass="0.001"
      positionX="{fus_c:.4f}"
      positionY="0.0"
      positionZ="{-m(FUS_H) / 2:.4f}"
      roll="90"
      extentsX="{m(FUS_LEN):.3f}"
      extentsY="{m(FUS_H) * 0.75:.3f}"
      extentsZ="0.01"
      wingAspectRatio="1.0"
      washFromEngineName="Engine"
      washFromEngineFraction="0.3"
    />

    <Wing
      name="Left1"
      aerofoil="SystemData/Aerofoils/SemiSymmetric/ClarkY"
      numSections="1"
      mass="{masses['wing_in']}"
      positionX="{chord_c:.4f}"
      positionY="0.0"
      positionZ="0.003"
      extentsX="{m(CHORD):.3f}"
      extentsY="{out_y:.3f}"
      extentsZ="0.006"
      roll="{DIHEDRAL}"
      wingAspectRatio="4.5"
      groundEffect="1"
      washFromEngineName="Engine"
      washFromEngineFraction="0.2"
    />

    <Wing
      name="Left2"
      aerofoil="SystemData/Aerofoils/SemiSymmetric/ClarkY"
      numSections="3"
      mass="{masses['wing_out']}"
      positionX="{chord_c:.4f}"
      positionY="{out_y:.3f}"
      positionZ="{0.003 + out_y * T:.4f}"
      extentsX="{m(CHORD):.3f}"
      extentsY="{m(SPAN / 2) - out_y:.3f}"
      extentsZ="0.006"
      roll="{DIHEDRAL}"
      wingAspectRatio="4.5"
      groundEffect="1"
      CLPerDegree="0.022"
      CDPerDegree="0.057"
      CMPerDegree="-0.013"
      flapFraction="{AIL_CHORD / CHORD:.2f}"
      degreesPerControl="15"
      controlPerChannel0="1"
    />

    <Wing name="Right1" copy="Left1" mirror="1" />
    <Wing name="Right2" copy="Left2" mirror="1" />

    <Wing
      name="Tail"
      aerofoil="SystemData/Aerofoils/Symmetric/Flat"
      numSections="2"
      mass="{masses['tail']}"
      positionX="{stab_c:.4f}"
      positionY="{-m(HSTAB_SPAN) / 2:.3f}"
      positionZ="0.0015"
      extentsX="{m(HSTAB_CHORD):.3f}"
      extentsY="{m(HSTAB_SPAN):.3f}"
      extentsZ="0.003"
      wingAspectRatio="3.8"
      groundEffect="1"
      washFromWingName1="Left1"
      washFromWingName2="Right1"
      washFromWingFraction1="0.5"
      washFromWingFraction2="0.5"
      CLPerDegree="0.022"
      CDPerDegree="0.057"
      CMPerDegree="-0.013"
      flapFraction="{ELEV_CHORD / HSTAB_CHORD:.2f}"
      degreesPerControl="15"
      washFromEngineName="Engine"
      washFromEngineFraction="0.3"
      controlPerChannel1="1"
    />

    <Wing
      name="Fin"
      aerofoil="SystemData/Aerofoils/Symmetric/Flat"
      numSections="2"
      mass="{masses['fin']}"
      positionX="{fin_c:.4f}"
      positionY="0.0"
      positionZ="0.003"
      rotationX="90.0"
      extentsX="{m(fin_mean):.3f}"
      extentsY="{m(FIN_H):.3f}"
      extentsZ="0.003"
      wingAspectRatio="1.5"
      CLPerDegree="0.022"
      CDPerDegree="0.057"
      CMPerDegree="-0.013"
      flapFraction="{RUD_CHORD / fin_mean:.2f}"
      degreesPerControl="20"
      washFromEngineName="Engine"
      washFromEngineFraction="0.3"
      controlPerChannel2="-1"
    />

    <PropellerEngine
      name="Engine"
      positionX="{g['xp']:.4f}"
      positionZ="{zt:.4f}"
      rotationY="2.0"
      numBlades="2"
      radius="{g['pr']:.4f}"
      pitch="{PROP_PITCH_IN * 0.0254:.4f}"
      bladeChord="0.01"
      CL0="0.5"
      CLPerDegree="0.1"
      CD0="0.1"
      CDInducedMultiplier="2.0"
      inertia="0.0005"
      maxTorque="2.0"
      maxRPM="8500.0"
      minRPM="0.0"
      frictionTorque="0.05"
      controlExp="0.5"
      controlRate="5"
      controlPerChannel3="1"
      audioFile="SystemData/Audio/Motor22050Mono.raw"
      audioStereo="0"
      audioSampleRate="22050"
      audioRadius="0.2"
      audioMinVolume="0"
      audioMaxVolume="1"
      audioMinFreqScale="0.2"
      audioMaxFreqScale="1.3"
      colourX="0.5"
      colourY="0.5"
      colourZ="0.5"
      colourW="0.1"
    />

    <Fuselage
      name="Fuselage"
      mass="{masses['fuselage']}"
      positionX="{fus_c:.4f}"
      positionY="0.0"
      positionZ="{-m(FUS_H) / 2:.4f}"
      extentsX="{m(FUS_LEN):.3f}"
      extentsY="{m((FUS_W_NOSE + FUS_W_TAIL) / 2):.3f}"
      extentsZ="{m(FUS_H) * 0.8:.3f}"
      CDX="2"
      CDY="2"
      CDZ="2"
      render="false"
    />
  </Aerodynamics>

  <Geometry>
    <Shape type="box" name="Battery motor ESC" mass="{nose_mass:.3f}"
      positionX="{nose_x:.4f}" positionY="0.0" positionZ="{-m(FUS_H) / 2:.4f}"
      extentsX="0.10" extentsY="0.034" extentsZ="0.025" render="false" collide="false" />
    <Shape type="box" name="Servos receiver" mass="{masses['servos']}"
      positionX="-0.05" positionY="0.0" positionZ="-0.03"
      extentsX="0.05" extentsY="0.04" extentsZ="0.02" render="false" collide="false" />
    <Shape type="box" name="Belly" mass="0.0"
      positionX="{fus_c:.4f}" positionY="0.0" positionZ="{-m(FUS_H) / 2:.4f}"
      extentsX="{m(FUS_LEN):.3f}" extentsY="{m(FUS_W_NOSE):.3f}" extentsZ="{m(FUS_H):.3f}"
      render="false" collide="true" />
  </Geometry>

  <CrashShapes>
    <CrashShape type="box" name="Prop" engineName="Engine" crashPropSpeed="30"
      positionX="{g['xp']:.4f}" positionY="0.0" positionZ="{zt:.4f}" rotationX="45"
      extentsX="0.01" extentsY="0.18" extentsZ="0.18" />
  </CrashShapes>
</Physics>

<Graphics>
  <Model name="Standard" model3DS="UserData/Aeroplanes/NOLA/NOLA.ac" modelScale="1.0"
    cullBackFace="false" unsetColourR="240" unsetColourG="240" unsetColourB="240"
    offsetX="0" offsetY="0.0" offsetZ="0.0"/>

  <ControlSurface name="AileronLeft" source="Left2" angleMultiplier="-1"
    {hinge_attrs((hinge_x, m(AIL_IN), m(AIL_IN) * T), (hinge_x, m(AIL_OUT), m(AIL_OUT) * T))} />
  <ControlSurface name="AileronRight" source="Right2" angleMultiplier="1"
    {hinge_attrs((hinge_x, -m(AIL_IN), m(AIL_IN) * T), (hinge_x, -m(AIL_OUT), m(AIL_OUT) * T))} />
  <ControlSurface name="Elevator" source="Tail" angleMultiplier="1"
    {hinge_attrs((g['el_hinge'], m(HSTAB_SPAN) / 2, 0.0015), (g['el_hinge'], -m(HSTAB_SPAN) / 2, 0.0015))} />
  <ControlSurface name="Rudder" source="Fin" angleMultiplier="-1"
    {hinge_attrs((g['rud_hinge'], 0, m(FOAM)), (g['rud_hinge'], 0, m(FOAM + FIN_H)))} />
  <ControlSurface name="Propeller" source="Engine"
    {hinge_attrs((g['xp'] - 1, 0, zt), (g['xp'], 0, zt))} />
</Graphics>

<Audio>
  <AirFlow file="SystemData/Audio/Glider22050Stereo.raw" sampleRate="22050"
    mMinSpeedRelAir="15" mFreqScalePerSpeed=".125" mMinFreqScale=".9" mMaxFreqScale="1.2"
    mVolScalePerSpeed=".02" mVolPow="2" mMaxVolume=".1" />
</Audio>
""", nose_mass, nose_x


def build_settings(template):
    """Take PicaSim's own Jackdaw settings file and change what differs for NOLA."""
    import re
    rep = {
        "mType": "3",
        "mName": "UserData/Aeroplanes/NOLA",
        "mThumbnail": "SystemSettings/Thumbnails/Jackdaw.jpg",
        "mTitle": "NOLA",
        "mInfo": "Our 1 m foam KFm2 trainer: aileron, elevator, rudder, throttle. Hand launch, 0.70 kg, A2212 + 10x4.5 prop.",
        "mPreferredController": "SystemSettings/Controller/TwoSticksWithThrottle.xml",
        "mLaunchSpeed": "9",
        "mLaunchAngleUp": "8",
        "mLaunchUp": "1.3",
        "mLaunchForwards": "1.5",
        "mLaunchLeft": "-1.5",
        "mLaunchOffsetUp": "0",
        "mRelaunchWhenStationary": "1",
        "mFlatLaunchMethod": "0",
        "mChaseCamDistance": "1.6",
        "mChaseCamHeight": "0.4",
    }
    for k, v in rep.items():
        template, n = re.subn(rf'\b{k}="[^"]*"', f'{k}="{v}"', template, count=1)
        if n != 1:
            raise SystemExit(f"setting {k} not found in template")
    return template


def main():
    os.makedirs(OUT, exist_ok=True)
    M, g = build_model()
    M.write(os.path.join(OUT, "NOLA.ac"))
    phys, nose_mass, nose_x = build_physics(g)
    with open(os.path.join(OUT, "Aeroplane.xml"), "w", newline="\n") as fh:
        fh.write(phys)
    print(f"model + physics written to {OUT}")
    print(f"nose mass (battery, motor, ESC) {nose_mass:.3f} kg at {nose_x * 1000:.0f} mm in front of the CG")

    tpl = os.path.join(PICASIM, "SystemSettings", "Aeroplane", "Jackdaw.xml")
    settings_path = os.path.join(HERE, "NOLA.xml")
    if os.path.exists(tpl):
        with open(tpl, encoding="utf-8", errors="replace") as fh:
            settings = build_settings(fh.read())
        with open(settings_path, "w", newline="\n") as fh:
            fh.write(settings)
        print(f"settings written to {settings_path}")
    elif not os.path.exists(settings_path):
        raise SystemExit("PicaSim not found and no NOLA.xml yet; install PicaSim first")

    if "--install" in sys.argv:
        dst = os.path.join(PICASIM, "UserData", "Aeroplanes", "NOLA")
        os.makedirs(dst, exist_ok=True)
        for f in ("Aeroplane.xml", "NOLA.ac"):
            shutil.copy(os.path.join(OUT, f), dst)
        shutil.copy(settings_path, os.path.join(PICASIM, "UserSettings", "Aeroplane", "NOLA.xml"))
        print(f"installed into {PICASIM}")


if __name__ == "__main__":
    main()
