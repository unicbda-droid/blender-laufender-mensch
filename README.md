# Laufender Mensch (Blender)

Ein stilisierter Low-Poly-Mensch (~1,8 m), aus Blender-Primitiven gebaut,
mit einer 17-Knochen-Armatur und einer zyklichen **Lauf-Animation**
(`RunCycle`, 24 Frames, Loop).

Erstellt und animiert vollständig per Code (Blender 5.2.2 LTS / MCP-gesteuert).

## Inhalt

| Datei | Beschreibung |
|---|---|
| `laufender-mensch.blend` | Fertige Szene: Figur `HumanRig`, Armatur, Animation, Kamera, Licht, Boden |
| `build_figur.py` | Baut die Figur + Armatur von Grund auf (Primitiven-Methode) |
| `animiere_lauf.py` | Erstellt die Lauf-Animation `RunCycle` auf der Armatur |
| `docs/architektur.md` | Rigging- & Animations-Architektur im Detail |
| `docs/setup-llama-opencode-blender.md` | Komplette Setup-Doku: llama.cpp + Qwen4 35B A3B Q4_K_M, llama-server-Start, OpenCode-Config, Blender-MCP |

## Schnellstart

1. **Fertige Szene öffnen** (einfachster Weg):
   `laufender-mensch.blend` in Blender 4.x/5.x öffnen,
   Timeline auf Frames 1–24 stellen, Leertaste drücken → Lauf-Loop.

2. **Von/null neu bauen:**
   ```bash
   blender --background --python build_figur.py --python animiere_lauf.py --python-expr "import bpy; bpy.ops.wm.save_as_mainfile(filepath='neu.blend')"
   ```
   Oder interaktiv: `build_figur.py`, dann `animiere_lauf.py` im
   Scripting-Workspace ausführen.

## Aufbau der Figur

- **Armatur `HumanRig`** an Position (2, 0, 0), 17 Bones:
  `hips → spine → chest → neck → head`, je `upper_arm → forearm → hand`
  und `thigh → shin → foot` links/rechts (Suffix `.L`/`.R`).
- **22 Körperteile** (Cubes, Zylinder, UV-Sphären), ~1,8 m groß,
  per **Bone-Parenting** an den jeweiligen Knochen gebunden
  (kein Skin-Skinning nötig, da starr segmentiert – bewusst für
  den Low-Poly-Stil gewählt).
- **Materialien** (Principled BSDF, Farbe am Node-Input):
  Skin, Shirt (blau), Pants (dunkelgrau), Shoes (schwarz), Hair (braun).

## Die Lauf-Animation

Action `RunCycle`, Frames 1–24, alle F-Curves mit **CYCLES-Modifier**
(endlos loopbar). 5 Keys pro Kanal (Frames 1/7/13/19/25):

| Kanal | Bewegung |
|---|---|
| `thigh.L/R` | pendelt ±30° um X, gegengepackt (Antagonistenpaar) |
| `shin.L/R` | Beugephase max. 40°, nur rückwärts (anatomiatisch korrekt), phasenversetzt zu den Hüften |
| `upper_arm.L/R` | ±25°, gegenläufig zu den Beinen (natürlicher Gegenschwung) |
| `forearm.L/R` | konstant gebeugt ~20–30° |
| `foot.L/R` | leichtes Kippen ±10° (Abrollen) |
| `hips` (location) | Auf und Ab um 3 cm (Schwerpunkt) |
| `spine` / `head` | leichte Vorneigung 4–6° / Gegenstabilisierung |

## Hinweise / Stolperfallen

- **Blender 4.4+ (Slotted Actions):** `action.fcurves` existiert nicht mehr –
  die F-Curves liegen in `action.layers[].strips[].channelbag(slot).fcurves`.
  `animiere_lauf.py` behandelt beide APIs.
- **Materialfarben** immer am `BSDF_PRINCIPLED`-Node-Input `Base Color`
  setzen, nicht an `material.diffuse_color` (nur Viewport-Vorschau).
- **Bone-Parenting:** Nach dem Parenting die `matrix_world` zurückschreiben,
  sonst springen die Körperteile an die Knochen-Kopflokalisation.

## Mögliche Erweiterungen

- MakeHuman-Mesh + Auto-Rig (Rigify) für realistischere Proportionen
- Skinning mit Armature-Modifier (weiche Deformation statt starrer Segmente)
- In-Place-Run mit Root-Motion oder Laufband-Scroll
- MP4-Render: `blender -b laufender-mensch.blend -a` (Folgeserie) oder
  direkt direkt als FFMPEG-Video-Output in den Render-Einstellungen.