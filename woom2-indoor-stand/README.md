# woom 2 Indoor-Trethilfe (Rahmenständer)

Je ein A-Bock links und rechts unter der Kettenstrebe, kurz vor dem Ausfallende. Das Hinterrad hängt frei. Die Querschiene verbindet beide Böcke unter dem Reifen.

## Vor dem Druck messen → `stand.py`

| Parameter | Bedeutung | Standard |
|---|---|---|
| `STAY_Z` | Unterkante Kettenstrebe über Boden (Rad steht normal) an der Bockstelle | 152 |
| `STAY_W` | Ovalrohr Kettenstrebe: Breite quer | 18 |
| `STAY_H` | Ovalrohr Kettenstrebe: Höhe | 26 |
| `STAY_X` | Mitte–Mitte linke/rechte Kettenstrebe an der Bockstelle | 110 |
| `LIFT` | Reifen-Bodenfreiheit | 35 |

Danach `python3 stand.py` ausführen. Die Teile landen in `out/`.

Rechte Seite (Antrieb) prüfen: Kettenschutz und Kette dürfen nicht in der U-Aufnahme liegen.

## Teile (Bambu Lab H2D)

| Datei | Maße mm | Anzahl |
|---|---|---|
| `01_bock_links` | 159 × 180 × 209 | 1 |
| `02_bock_rechts_antrieb` | 159 × 180 × 209 | 1 |
| `03_querschiene` | 89 × 40 × 8 | 1 |

Druck:
- Stehend, Fußplatte unten, keine Stützen.
- PETG.
- 4 Wände, 5 Boden- und 5 Deckschichten, 20–25 % Gyroid.

Kaufteile:
- 2× Schraube M5 × 16 mit Mutter (Muttern unten in die Zungen)
- Filz oder Gummi (1 mm) in die U-Aufnahme, schützt den Lack

## Benutzung

Rad hinten anheben und die Kettenstreben in beide U-Aufnahmen legen. Vorderrad bleibt am Boden. Nur unter Aufsicht benutzen. Rutschfeste Matte unterlegen.
