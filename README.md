# Herman Miller Aeron Flip-Up Armrest Adapter

A 3D-printable flip-up hinge enclosure that adapts a Herman Miller Aeron chair arm bracket so the armrest pad can flip up vertically out of the way.

Includes an original OpenSCAD model (`openscad/`) and an upgraded parametric CadQuery model (`cadquery/`), each with ready-to-print `.stl` files.

---

## Visual Overview

### New CadQuery Version (`cadquery/flip_up_armrest_enclosure.py`)

![New CadQuery Version Render](renders/cadquery_version.svg)

- **STLs:** [`cadquery/stl/body_door_plug.stl`](cadquery/stl/body_door_plug.stl) (full print bed) · [`body.stl`](cadquery/stl/body.stl) · [`door.stl`](cadquery/stl/door.stl) · [`rod_plug.stl`](cadquery/stl/rod_plug.stl)

### Original OpenSCAD Version (`openscad/flip_up_armrest_enclosure.scad`)

![Original OpenSCAD Version Render](renders/openscad_version.svg)

- **STLs:** [`openscad/stl/body_door.stl`](openscad/stl/body_door.stl) (full print bed) · [`body.stl`](openscad/stl/body.stl) · [`door.stl`](openscad/stl/door.stl)

---

## Hardware & Print Notes

- **Hinge Pin:** `6.5 mm` metal rod/pin (slides through the 3 interleaved `Ø18.5 mm` knuckles).
- **Stiffening Rod:** `1/8"` (`3.175 mm`) steel rod cut to `~33–34 mm` length, retained with the printed end plug and/or an optional `M3×4` or `M3×5` grub screw from underneath.
- **Anti-Loosening Mounting Hardware:** Use **Nylon-insert lock nuts (Nyloc)** with **flat washers** (or `8 mm` metal compression-limiter sleeves) on the door mounting screws so plastic creep under elbow load cannot loosen the fasteners.
- **Recommended Material:** PETG, ABS/ASA, or PA-CF with **4–5 perimeters** and **30–40% gyroid infill**.

---

## Generating STL / STEP Files (CadQuery)

```bash
# Full print bed (body + flipped door + rod retainer plug)
python3 cadquery/flip_up_armrest_enclosure.py --part both --export-stl cadquery/stl/body_door_plug.stl

# Individual parts
python3 cadquery/flip_up_armrest_enclosure.py --part body --export-stl cadquery/stl/body.stl
python3 cadquery/flip_up_armrest_enclosure.py --part door --export-stl cadquery/stl/door.stl
python3 cadquery/flip_up_armrest_enclosure.py --part plug --export-stl cadquery/stl/rod_plug.stl

# Assembled STEP for CAD inspection
python3 cadquery/flip_up_armrest_enclosure.py --part assembled --export-step armrest_assembled.step
```
