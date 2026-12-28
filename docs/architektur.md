# Architektur: Rigging & Animation

## Warum Primitiven statt MakeHuman?

MakeHuman ist auf dem System nicht installiert, und der Import eines
MakeHuman-Meshes würde manuelles Rigging + Skin-Weight-Painting erfordern.
Bewusst gewählt: **Blockfigur aus Primitiven + Bone-Parenting** –
schnell, deterministisch per Skript reproduzierbar, stilistisch sauber.

Alternativen, falls gewünscht:

| Weg | Aufwand | Ergebnis |
|---|---|---|
| MakeHuman + Rigify | hoch | realistische Proportionen, weiche Deformation |
| Blender Smart UV + Mixamo-Export | mittel | Mixamo bietet fertige Lauf-Clips, requires Upload |
| Primitive + Bone-Parenting (aktuell) | niedrig | Low-Poly-Stil, voll skriptgesteuert |

## Bone-Hierarchie

```
hips
└── spine
    └── chest
        ├── neck
        │   └── head
        ├── upper_arm.L ── forearm.L ── hand.L
        ├── upper_arm.R ── forearm.R ── hand.R
        ├── thigh.L ── shin.L ── foot.L
        └── thigh.R ── shin.R ── foot.R
```

Alle Koordinaten in Knochen-Lokalraum; die Armatur selbst steht bei
Weltposition (2, 0, 0).

## Bone-Parenting-Technik

Jedes Körperteil wird nach dem Erstellen per Weltmatrix an seinen Knochen
gehangen:

```python
mw = obj.matrix_world.copy()
obj.parent = arm
obj.parent_type = 'BONE'
obj.parent_bone = <bone_name>
obj.matrix_world = mw   # Springen verhindern
```

Vorteil: keine Skin-Weights nötig, jede Bewegung des Knochens bewegt
das starr zugehörige Segment exakt mit.

## Animationskurven-Struktur

5 Keys (Frames 1, 7, 13, 19, 25) pro Kanal; Frame 25 identisch zu Frame 1.
Durch den CYCLES-Modifier wiederholt Blender Frame 1–24 beliebig oft.

Phasenlogik (Lauf = zwei gegengepackte Antagonistenpaare):

```
Frame:      1     7    13    19    25
thigh.L:   +30    0   -30     0   +30   (Bein L vorne -> hinten -> vorne)
shin.L:     -5  -35   -40   -10    -5   (Knie nur in Rückwärtsphase gebeugt)
thigh.R:   -30    0   +30     0   -30   (exakt gegenphasig)
upper.R:   +25    0   -25     0   +25   (Arm rechts = Bein links)
```

Die Beugephase des Knies ist bewusst **nicht** sinusförmig, sondern
nur in der Hälfte des Zyklus aktiv – wie beim echten Laufen.