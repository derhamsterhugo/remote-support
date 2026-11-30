"""woom 2 Indoor-Trethilfe – Rad wird nur hineingestellt (kein Werkzeug, kein Achsausbau).

Hinterrad: steht zwischen zwei Rollen (608-Lager, M8-Achsen) in einem Bock mit
seitlichen Führungswangen. Vorderrad: steht in einer Mulde mit Wangen gleicher Höhe.
Die Wangen halten das Rad aufrecht, die Rollen lassen das Hinterrad frei drehen.

Koordinaten: X = quer, Y = Fahrtrichtung, Z = oben. Maße in mm. Ausgabe in ./out
"""
import math
import os
import cadquery as cq

# ---------------- Parameter ----------------
TIRE_R = 165.0        # Reifen-Außenradius (14x1.40, ETRTO 37-254 ≈ 164 mm) – messen!
TIRE_W = 37.0         # Reifenbreite
GAP = 4.5             # Spiel je Seite zwischen Reifen und Wange
W_IN = TIRE_W + 2 * GAP

CHEEK_T = 14.0        # Wangendicke
CHEEK_H = 100.0       # Wangenhöhe über Boden
BASE_T = 8.0          # Bodenplatte
BASE_X = 280.0        # Breite (Kippstabilität quer), H2D max 350
REAR_Y = 240.0        # Länge Hinterradbock
FRONT_Y = 220.0       # Länge Vorderradmulde
LEAD_IN = 8.0         # Einführschräge oben innen
RIB_N = 3             # Stützrippen je Wange außen

ROLLER_D = 30.0
ROLLER_Y = 55.0       # halber Rollenabstand
ROLLER_Z = BASE_T + ROLLER_D / 2 + 5.0
BEARING_D = 22.15     # 608
BEARING_W = 7.0
WASHER = 1.6          # M8-Scheibe je Seite
ROLLER_L = W_IN - 2 * WASHER - 0.8
M8 = 8.4
M8_NUT_AF = 13.2

AXLE_H = ROLLER_Z + math.sqrt((TIRE_R + ROLLER_D / 2) ** 2 - ROLLER_Y ** 2)
TIRE_BOTTOM = AXLE_H - TIRE_R

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def hexagon(wp, af):
    return wp.polygon(6, af / math.cos(math.pi / 6))


def cradle(length):
    """Bodenplatte + zwei Wangen mit Einführschräge und Außenrippen."""
    base = (cq.Workplane("XY").box(BASE_X, length, BASE_T, centered=(True, True, False))
            .edges("|Z").fillet(15))
    xo = W_IN / 2 + CHEEK_T / 2
    for s in (-1, 1):
        cheek = (cq.Workplane("XY").box(CHEEK_T, length, CHEEK_H, centered=(True, True, False))
                 .translate((s * xo, 0, 0)))
        base = base.union(cheek)
        rib_len = 60.0
        for i in range(RIB_N):
            y = -length / 2 + 12 + i * (length - 24) / (RIB_N - 1)
            x0 = s * (W_IN / 2 + CHEEK_T)
            pts = [(x0, BASE_T), (x0 + s * rib_len, BASE_T), (x0, CHEEK_H - 15)]
            rib = (cq.Workplane("XZ").polyline(pts).close().extrude(5)
                   .translate((0, y + 2.5, 0)))
            base = base.union(rib)
    for s in (-1, 1):
        x = s * W_IN / 2
        pts = [(x, CHEEK_H + 0.01), (x + s * LEAD_IN, CHEEK_H + 0.01), (x, CHEEK_H - LEAD_IN * 2)]
        ch = (cq.Workplane("XZ").polyline(pts).close().extrude(length + 2)
              .translate((0, (length + 2) / 2, 0)))
        base = base.cut(ch)
    return base


def rear_stand():
    b = cradle(REAR_Y)
    for s in (-1, 1):
        b = b.cut(cq.Workplane("XY").box(W_IN, ROLLER_D + 8, BASE_T + 2, centered=(True, True, False))
                  .translate((0, s * ROLLER_Y, -1)))
    xo = W_IN / 2 + CHEEK_T
    for s in (-1, 1):
        b = b.cut(cq.Workplane("YZ").circle(M8 / 2).extrude(2 * xo + 2)
                  .translate((-xo - 1, s * ROLLER_Y, ROLLER_Z)))
        b = b.cut(hexagon(cq.Workplane("YZ"), M8_NUT_AF).extrude(7)
                  .translate((xo - 6.5, s * ROLLER_Y, ROLLER_Z)))
    return b


def roller():
    r = cq.Workplane("XY").circle(ROLLER_D / 2).extrude(ROLLER_L)
    r = r.cut(cq.Workplane("XY").circle(M8 / 2 + 0.6).extrude(ROLLER_L + 2).translate((0, 0, -1)))
    r = r.cut(cq.Workplane("XY").circle(BEARING_D / 2).extrude(BEARING_W).translate((0, 0, -0.01)))
    r = r.cut(cq.Workplane("XY").circle(BEARING_D / 2).extrude(BEARING_W)
              .translate((0, 0, ROLLER_L - BEARING_W + 0.01)))
    return r


def front_stand():
    b = cradle(FRONT_Y)
    sad = cq.Workplane("XY").box(W_IN + 0.2, FRONT_Y, TIRE_BOTTOM + 30, centered=(True, True, False))
    sad = sad.cut(cq.Workplane("YZ").circle(TIRE_R).extrude(W_IN + 2)
                  .translate((-W_IN / 2 - 1, 0, TIRE_BOTTOM + TIRE_R)))
    return b.union(sad)


PARTS = {
    "01_hinterrad_rollenbock": rear_stand,
    "02_rolle_2x": roller,
    "03_vorderrad_mulde": front_stand,
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        os.remove(os.path.join(OUT, f))
    print(f"Achshöhe {AXLE_H:.1f} mm, Reifen unten {TIRE_BOTTOM:.1f} mm, Innenweite {W_IN:.1f} mm, "
          f"Rollenlänge {ROLLER_L:.1f} mm")
    for name, fn in PARTS.items():
        part = fn()
        cq.exporters.export(part, os.path.join(OUT, name + ".stl"), tolerance=0.05,
                            angularTolerance=0.1)
        cq.exporters.export(part, os.path.join(OUT, name + ".step"))
        bb = part.val().BoundingBox()
        print(f"{name:26s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  "
              f"V={part.val().Volume() / 1000:6.1f} cm3")
