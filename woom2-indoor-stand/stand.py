"""woom 2 Indoor-Ständer (Hinterrad frei) – parametrisch, CadQuery.

Prinzip wie ein Rollentrainer: zwei A-Böcke drücken mit Pfannen seitlich
auf die M6-Achsschraubenköpfe (5 mm Inbus) der Hinterachse.
Links feste Pfanne, rechts Spindel (M10-Schraube) mit Druckpfanne.
Böcke stecken auf einer Querschiene (Lochraster), Vorderrad steht im Keil.

Koordinaten: X = quer, Y = Fahrtrichtung, Z = oben. Maße in mm.
Erzeugt STL/STEP in ./out
"""
import math
import os
import cadquery as cq

# ---------------- Parameter (am Rad messen und anpassen) ----------------
AXLE_H = 205.0        # Achshöhe im Ständer über Boden
TIRE_R = 165.0        # Reifen-Außenradius (14x1.40 ≈ 164 mm)
HEAD_D = 13.0         # Durchmesser Kopf der Achsschraube (messen!)
HEAD_RECESS = 2.5     # Tiefe der Aufnahme für den Schraubenkopf
PIN_D = 4.5           # Zentrierstift in den 5-mm-Inbus (0 = ohne)
PIN_L = 2.5
CUP_D = 28.0

BAR_L = 330.0         # Querschiene (H2D: max 350)
BAR_W = 60.0          # Y
BAR_H = 20.0          # Z
HOLE_X = [65 + 5 * i for i in range(14)]  # |x| = 65..130, Raster 5 mm

PLATE_T = 30.0        # Bockdicke X
HUB_L = 40.0          # Nabenlänge X (Spindelführung)
HUB_D = 56.0
LEG_W = 28.0
FOOT_Y = 135.0        # halbe Fußspreizung in Y
CLR = 0.6             # Spiel Steckverbindung

M6 = 6.6
M6_NUT_AF = 10.2
M10 = 10.5
M10_NUT_AF = 17.3
M10_NUT_H = 8.5

FRONT_LIFT = AXLE_H - TIRE_R   # Vorderrad gleich hoch anheben
TIRE_W = 40.0

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def hexagon(wp, af):
    return wp.polygon(6, af / math.cos(math.pi / 6))


def yz_poly(pts, t):
    """Polygon in YZ, extrudiert in X symmetrisch um 0 mit Dicke t."""
    return (cq.Workplane("YZ").polyline(pts).close().extrude(t)
            .translate((-t / 2, 0, 0)))


def thick_line(p0, p1, w):
    (y0, z0), (y1, z1) = p0, p1
    dy, dz = y1 - y0, z1 - z0
    n = math.hypot(dy, dz)
    ny, nz = -dz / n * w / 2, dy / n * w / 2
    return [(y0 + ny, z0 + nz), (y1 + ny, z1 + nz),
            (y1 - ny, z1 - nz), (y0 - ny, z0 - nz)]


def upright_base():
    t = PLATE_T
    apex = (0, AXLE_H)
    b = yz_poly(thick_line((-FOOT_Y + 10, 6), apex, LEG_W), t)
    b = b.union(yz_poly(thick_line((FOOT_Y - 10, 6), apex, LEG_W), t))
    for s in (-1, 1):  # Füße
        b = b.union(cq.Workplane("XY").box(t, 40, 12, centered=(True, True, False))
                    .translate((0, s * (FOOT_Y - 15), 0)))
    # Brücke über die Schiene, reicht bis in die Querstrebe
    zb = 75.0
    b = b.union(cq.Workplane("XY").box(t, BAR_W + 40, zb + 8, centered=(True, True, False)))
    yb = (FOOT_Y - 10) * (1 - (zb - 6) / (AXLE_H - 6)) + 5
    b = b.union(cq.Workplane("XY").box(t, 2 * yb, 16).translate((0, 0, zb)))
    # Nabe
    b = b.union(cq.Workplane("YZ").circle(HUB_D / 2).extrude(HUB_L)
                .translate((-HUB_L / 2, 0, AXLE_H)))
    # Kerbe für Querschiene (unten offen)
    b = b.cut(cq.Workplane("XY").box(t + 2, BAR_W + 2 * CLR, BAR_H + CLR,
                                     centered=(True, True, False)).translate((0, 0, -0.01)))
    # senkrechte M6-Bohrung + Senkung
    b = b.cut(cq.Workplane("XY").circle(M6 / 2).extrude(60).translate((0, 0, BAR_H)))
    b = b.cut(cq.Workplane("XY").circle(6.75).extrude(100).translate((0, 0, BAR_H + 12)))
    return b


def cup_face(length):
    """Pfanne mit Kopfaufnahme + Zentrierstift; Pfannenfläche zeigt nach +X bei x=length."""
    c = cq.Workplane("YZ").circle(CUP_D / 2).extrude(length)
    c = c.cut(cq.Workplane("YZ").circle(HEAD_D / 2 + 0.5).extrude(HEAD_RECESS)
              .translate((length - HEAD_RECESS, 0, 0)))
    if PIN_D > 0:
        c = c.union(cq.Workplane("YZ").circle(PIN_D / 2).extrude(HEAD_RECESS + PIN_L)
                    .translate((length - HEAD_RECESS, 0, 0)))
    return c


def upright_fixed():
    """Linker Bock (Nicht-Antriebsseite), feste Pfanne zeigt nach +X (innen)."""
    b = upright_base()
    b = b.union(cup_face(10).translate((HUB_L / 2, 0, AXLE_H)))
    return b


def upright_spindle():
    """Rechter Bock, M10-Mutter außen (+X) eingelegt, Spindel nach -X (innen)."""
    b = upright_base()
    b = b.cut(cq.Workplane("YZ").circle(M10 / 2).extrude(HUB_L + 2)
              .translate((-HUB_L / 2 - 1, 0, AXLE_H)))
    b = b.cut(hexagon(cq.Workplane("YZ"), M10_NUT_AF).extrude(M10_NUT_H)
              .translate((HUB_L / 2 - M10_NUT_H, 0, AXLE_H)))
    return b


def spindle_cup():
    """Druckpfanne, sitzt lose auf der Spitze der M10-Schraube (dreht nicht mit)."""
    L = 22.0
    c = cup_face(L)
    c = c.cut(cq.Workplane("YZ").circle(10.3 / 2).extrude(14).translate((-0.01, 0, 0)))
    return c


def knob():
    r = 26.0
    k = cq.Workplane("XY").circle(r).extrude(18)
    for i in range(8):
        a = 2 * math.pi * i / 8
        k = k.cut(cq.Workplane("XY").circle(5).extrude(20)
                  .translate((r * math.cos(a), r * math.sin(a), -1)))
    k = k.cut(cq.Workplane("XY").circle(M10 / 2).extrude(20).translate((0, 0, -1)))
    k = k.cut(hexagon(cq.Workplane("XY"), M10_NUT_AF).extrude(7).translate((0, 0, 11.01)))
    return k.edges(">Z or <Z").fillet(1.5)


def crossbar():
    s = (cq.Workplane("XY").box(BAR_L, BAR_W, BAR_H, centered=(True, True, False))
         .edges("|Z").fillet(10))
    for x in HOLE_X:
        for sx in (-1, 1):
            p = (sx * x, 0, 0)
            s = s.cut(cq.Workplane("XY").circle(M6 / 2).extrude(BAR_H + 2)
                      .translate((p[0], 0, -1)))
            s = s.cut(hexagon(cq.Workplane("XY"), M6_NUT_AF).extrude(5.5)
                      .translate((p[0], 0, -0.01)))
    return s


def front_block():
    L, W, H = 180.0, TIRE_W + 40, FRONT_LIFT + 25
    blk = cq.Workplane("XY").box(W, L, H, centered=(True, True, False))
    groove = (cq.Workplane("YZ").circle(TIRE_R).extrude(TIRE_W + 2 * CLR)
              .translate((-(TIRE_W / 2 + CLR), 0, FRONT_LIFT + TIRE_R)))
    blk = blk.cut(groove)
    return blk.edges("|Z").fillet(8)


def assembly(x_left, x_right):
    a = cq.Assembly()
    a.add(crossbar(), name="crossbar", color=cq.Color(0.3, 0.3, 0.35))
    a.add(upright_fixed().translate((x_left, 0, 0)), name="upright_fixed",
          color=cq.Color(0.1, 0.5, 0.8))
    a.add(upright_spindle().translate((x_right, 0, 0)), name="upright_spindle",
          color=cq.Color(0.1, 0.5, 0.8))
    return a


PARTS = {
    "01_querschiene": crossbar,
    "02_bock_fest_links": upright_fixed,
    "03_bock_spindel_rechts": upright_spindle,
    "04_druckpfanne": spindle_cup,
    "05_drehknauf_M10": knob,
    "06_vorderradkeil": front_block,
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in PARTS.items():
        part = fn()
        cq.exporters.export(part, os.path.join(OUT, name + ".stl"), tolerance=0.05,
                            angularTolerance=0.1)
        cq.exporters.export(part, os.path.join(OUT, name + ".step"))
        bb = part.val().BoundingBox()
        print(f"{name:26s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  "
              f"V={part.val().Volume() / 1000:6.1f} cm3")
