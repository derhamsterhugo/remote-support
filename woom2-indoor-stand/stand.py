"""woom 2 Indoor-Trethilfe – Rahmenständer (Hinterrad hängt frei).

Je ein A-Bock links und rechts. Die Kettenstrebe wird kurz vor dem Ausfallende
von oben in eine U-Aufnahme gelegt, das Hinterrad hängt in der Luft.
Optional verbindet eine Querschiene unter dem Reifen beide Böcke (empfohlen,
sonst können einzelne Böcke beim Treten seitlich wegkippen).

Koordinaten: X = quer (+ = außen), Y = Fahrtrichtung, Z = oben. Maße in mm.
Ausgabe in ./out
"""
import math
import os
import cadquery as cq

# ---------------- am Rad messen ----------------
STAY_Z = 152.0    # Unterkante Kettenstrebe über Boden, Rad normal auf dem Boden, an der Bockstelle
STAY_W = 18.0     # Ovalrohr Kettenstrebe: Breite (quer) an der Bockstelle
STAY_H = 26.0     # Ovalrohr Kettenstrebe: Höhe an der Bockstelle
STAY_X = 110.0    # Abstand Mitte linke – Mitte rechte Kettenstrebe an der Bockstelle
LIFT = 35.0       # wie weit das Hinterrad angehoben wird (Reifen über Boden)

# ---------------- Konstruktion ----------------
LINER = 1.0       # Platz je Seite für Filz/Gummi-Einlage (Lackschutz)
U_W = STAY_W + 2 * LINER + 1.0
U_H = STAY_H + 2 * LINER + 1.0
U_D = 0.75 * U_H  # umschließt das Oval bis 3/4 der Höhe
LEAD = 4.0        # Einführfase oben

T = 34.0          # Bockdicke quer
TOP_Y = 18.0      # halbe Kopfbreite längs (passt zwischen Ausfallende und Ständer)
FOOT_Y = 90.0     # halbe Fußlänge längs
LEG = 22.0        # Schenkelstärke
BASE_T = 6.0      # Bodenplatte
OUT_X = 90.0      # Fußplatte nach außen (Kippsicherheit)
IN_X = 35.0       # Zunge nach innen für die Querschiene

BAR_W = 40.0      # Querschiene (Y)
BAR_T = 8.0
M5 = 5.4
M5_NUT_AF = 8.2
SLOT = 15.0       # Verstellweg je Seite

SADDLE_Z = STAY_Z + LIFT
TOP_Z = SADDLE_Z + U_D

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def hexagon(wp, af):
    return wp.polygon(6, af / math.cos(math.pi / 6))


def yz_prism(pts, x0, x1):
    return cq.Workplane("YZ").polyline(pts).close().extrude(x1 - x0).translate((x0, 0, 0))


def stand(side):
    """side = +1 rechts (Antrieb), -1 links. Kettenstrebe liegt bei x = 0."""
    outer = [(-FOOT_Y, 0), (FOOT_Y, 0), (TOP_Y, TOP_Z), (-TOP_Y, TOP_Z)]
    b = yz_prism(outer, -T / 2, T / 2)

    # Öffnung im A (spitzbogig, druckt ohne Stützen)
    k = LEG / math.cos(math.atan((FOOT_Y - TOP_Y) / TOP_Z))
    apex_z = SADDLE_Z - 35
    y_at = lambda z: (FOOT_Y - (FOOT_Y - TOP_Y) * z / TOP_Z) - k
    hole = [(-y_at(BASE_T), BASE_T), (y_at(BASE_T), BASE_T), (0, apex_z)]
    b = b.cut(yz_prism(hole, -T / 2 - 1, T / 2 + 1))

    # Fußplatte: außen breit, innen Zunge
    x_out, x_in = side * (T / 2 + OUT_X), -side * (T / 2 + IN_X)
    plate = (cq.Workplane("XY").box(abs(x_out - x_in), 2 * FOOT_Y, BASE_T, centered=(True, True, False))
             .edges("|Z").fillet(12).translate(((x_out + x_in) / 2, 0, 0)))
    b = b.union(plate)

    # U-Aufnahme mit Fase
    b = b.cut(cq.Workplane("XZ").ellipse(U_W / 2, U_H / 2).extrude(2 * TOP_Y + 2)
              .translate((0, TOP_Y + 1, SADDLE_Z + U_H / 2)))
    b = b.cut(cq.Workplane("XY").box(U_W, 2 * TOP_Y + 2, U_D, centered=(True, True, False))
              .translate((0, 0, SADDLE_Z + U_H / 2)))
    for s in (-1, 1):
        x = s * U_W / 2
        tri = [(x, TOP_Z + 0.01), (x + s * LEAD, TOP_Z + 0.01), (x, TOP_Z - LEAD)]
        b = b.cut(cq.Workplane("XZ").polyline(tri).close().extrude(2 * TOP_Y + 2)
                  .translate((0, TOP_Y + 1, 0)))

    # Bohrung + Muttertasche (unten) in der Zunge
    xh = -side * (T / 2 + IN_X / 2 + 3)
    b = b.cut(cq.Workplane("XY").circle(M5 / 2).extrude(BASE_T + 2).translate((xh, 0, -1)))
    b = b.cut(hexagon(cq.Workplane("XY"), M5_NUT_AF).extrude(4).translate((xh, 0, -0.01)))
    return b


def crossbar():
    xh = STAY_X / 2 - (T / 2 + IN_X / 2 + 3)
    L = 2 * (xh + SLOT + 12)
    bar = (cq.Workplane("XY").box(L, BAR_W, BAR_T, centered=(True, True, False))
           .edges("|Z").fillet(8))
    for s in (-1, 1):
        bar = bar.cut(cq.Workplane("XY").slot2D(2 * SLOT + M5, M5).extrude(BAR_T + 2)
                      .translate((s * xh, 0, -1)))
    return bar


PARTS = {
    "01_bock_links": lambda: stand(-1),
    "02_bock_rechts_antrieb": lambda: stand(+1),
    "03_querschiene": crossbar,
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        os.remove(os.path.join(OUT, f))
    print(f"Auflage Kettenstrebe {SADDLE_Z:.0f} mm, Bockhöhe {TOP_Z:.0f} mm, U-Breite {U_W:.0f} mm")
    for name, fn in PARTS.items():
        part = fn()
        cq.exporters.export(part, os.path.join(OUT, name + ".stl"), tolerance=0.05,
                            angularTolerance=0.1)
        cq.exporters.export(part, os.path.join(OUT, name + ".step"))
        bb = part.val().BoundingBox()
        print(f"{name:26s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f}  "
              f"V={part.val().Volume() / 1000:6.1f} cm3")
