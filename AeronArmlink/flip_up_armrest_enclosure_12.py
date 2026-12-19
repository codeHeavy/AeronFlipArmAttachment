"""
FLIP-UP ARMREST ENCLOSURE (CadQuery — Ergonomic & Rod-Retention Edition)
==========================================================================
Converted from flip_up_armrest_enclosure_12.scad with ergonomic, aesthetic,
and stiffening-rod retention upgrades while preserving 100% of the verified
mounting hole positions, diameters, heights, and hinge geometry.

KEY UPGRADES:
  1) Center stiffening rod (Y = 0):
       - Terminates cleanly before the left mounting screw hole (no intersection).
       - Captive retention without duct tape:
           a) Counterbored entry on the back of the door knuckle + matching
              printable press-fit end plug (`rod_retainer_plug()`).
           b) Hidden underside M3 self-tapping set-screw hole (`Ø2.8 mm`)
              clamping directly onto the rod (invisible when closed).
  2) Ergonomics & aesthetics (all mounting interfaces unchanged):
       - Larger 16 mm corner radius harmonizing with the curved Aeron bracket.
       - Print-friendly 45° edge chamfers on door top, body bottom (clears
         bracket rim + prevents elephant's foot), and collar parting seam.
       - 45° support-free sculptural gussets under the body's hinge knuckles.
       - Ergonomic front (+X) finger-lift bevel on the door underside.
       - Taller (4 mm) corner locating pins nested concentrically inside the
         rounded inner corners with 1 mm self-centering lead-in chamfers.

Usage:
  - In CQ-editor / OCP CAD Viewer: run directly (uses `show_object` if present).
  - From CLI:
      python flip_up_armrest_enclosure_12.py --part both --export-stl out.stl
      python flip_up_armrest_enclosure_12.py --part assembled --export-step assy.step
"""

from __future__ import annotations

import argparse
import math
import cadquery as cq

# ==========================================================================
# [What to render]
# ==========================================================================
# "assembled" = preview body + door + hinge pin + rod retainer plug together
# "body"      = just the fixed enclosure (flat, ready to print)
# "door"      = just the door/lid (flipped flat, ready to print)
# "plug"      = just the stiffening-rod press-fit retainer plug
# "both"      = body, door, and rod plug laid out flat on the print bed
part: str = "both"  # "assembled" | "body" | "door" | "plug" | "both"
door_open_angle: float = -2.0  # degrees. 0 = closed/flat. 90 = vertical. Preview only.
plate_gap: float = 10.0  # spacing between parts when part == "both"

# ==========================================================================
# BRACKET / POST GEOMETRY (UNCHANGED — verified mounting fit)
# ==========================================================================
post_diameter: float = 13.0        # diameter of the 2 big posts
post_height: float = 14.0          # how far the posts stick up above the bracket plate
post_screw_hole_d: float = 7.5     # diameter of the hole down the center of each post
post_spacing: float = 42.75        # center-to-center distance between the 2 big posts

small_hole_d: float = 8.0          # diameter of the smaller 3rd hole
small_hole_offset_x: float = -7.0  # position of the 3rd hole, relative to LEFT post center
small_hole_offset_y: float = -13.0

bracket_plate_length: float = 90.0  # long axis of the bracket's top plate
bracket_plate_width: float = 58.0   # short axis of the bracket's top plate

# ==========================================================================
# ENCLOSURE BODY
# ==========================================================================
wall_thickness: float = 3.0
bottom_thickness: float = 4.0
top_plate_thickness: float = 3.0
side_margin: float = 6.0
enclosure_length: float = bracket_plate_length + side_margin * 2.0  # 102.0
enclosure_width: float = bracket_plate_width + side_margin * 2.0    # 70.0
cavity_height: float = post_height - top_plate_thickness            # 11.0

# Larger radius harmonizes with the curved Aeron bracket while leaving 38 mm of
# flat wall on the hinge end (clears 29 mm hinge_width with 4.5 mm per side).
corner_radius: float = 16.0

# Ergonomic / print-friendly 45° edge chamfers
body_bottom_chamfer: float = 1.5   # clears bracket lip & eliminates elephant's foot
collar_rim_chamfer: float = 0.8    # crisp shadow-line parting seam

post_hole_clearance: float = 0.6
screw_clearance_d: float = post_screw_hole_d + 1.0  # 8.5
small_hole_clearance: float = 0.4

# ==========================================================================
# COLLAR (standoff above the top plate)
# ==========================================================================
collar_height: float = 22.0

# ==========================================================================
# DOOR / ARMREST LID
# ==========================================================================
door_thickness: float = 8.0
door_counterbore_d: float = 9.0
door_counterbore_depth: float = 3.0
door_top_chamfer: float = 1.5      # 45° chamfer prints cleanly upside-down on bed
door_bottom_chamfer: float = 0.8   # softened seam edge

# Ergonomic finger-lift bevel on the underside of the front (+X) edge
finger_lift_width: float = 36.0
finger_lift_depth: float = 2.5     # inward from front edge
finger_lift_height: float = 2.5    # upward from door underside

# Corner locating pins on the door's underside (nested in rounded inner corners)
locating_pin_d: float = 6.0
locating_pin_length: float = 4.0   # taller engagement with self-centering tip
locating_pin_chamfer: float = 1.0  # conical lead-in chamfer at tip
locating_pin_tolerance: float = 0.15

# ==========================================================================
# HINGE (printed knuckle hinge — UNCHANGED core fit)
# ==========================================================================
hinge_pin_d: float = 6.5           # diameter of metal hinge cylinder/rod (not printed)
hinge_pin_clearance: float = 0.3   # slip-fit clearance added to the pin hole
hinge_knuckle_d: float = 18.5      # outer diameter of each knuckle
hinge_gap: float = 0.2             # gap between adjacent knuckles
hinge_knuckle_count: int = 3       # odd number: 0,2,.. = body; 1,3,.. = door
hinge_wall_overlap: float = 2.0    # how far the knuckle sinks into its wall/edge
hinge_width: float = 29.0          # total length (along Y) spanned by the hinge assembly
hinge_side: int = -1               # -1 = near (-X) edge, +1 = far (+X) edge

# ==========================================================================
# CENTER STIFFENING ROD & RETENTION (NO DUCT TAPE)
# ==========================================================================
rod_d: float = 3.175               # 1/8" steel rod = 3.175 mm
rod_clearance: float = 0.15        # slip-fit clearance
rod_screw_margin: float = 2.5      # solid wall left before the left mounting screw hole

# Back-entry press-fit retention plug (captures the rod when door is vertical)
rod_plug_bore_d: float = 5.4       # counterbore diameter at back of door knuckle
rod_plug_bore_depth: float = 5.5   # from outer knuckle tangent inward
rod_plug_clearance: float = 0.12   # snug friction-fit clearance for printed plug
rod_plug_shaft_len: float = 3.6    # engagement length inside counterbore
rod_plug_cap_d: float = 6.6        # low-profile end cap diameter
rod_plug_cap_h: float = 1.2        # end cap thickness

# Optional hidden underside M3 self-tapping set-screw to lock the rod
rod_setscrew_d: float = 2.8        # self-tapping pilot for M3x4 or M3x5 grub/socket screw
rod_setscrew_x: float = -42.0      # midpoint between hinge edge (-51) and rod end (-28.375)

# ==========================================================================
# DERIVED VALUES
# ==========================================================================
top_plate_z0: float = bottom_thickness + cavity_height      # 15.0
top_plate_z1: float = top_plate_z0 + top_plate_thickness    # 18.0
total_body_height: float = top_plate_z1 + collar_height     # 40.0

post_x_left: float = -post_spacing / 2.0                    # -21.375
post_x_right: float = post_spacing / 2.0                    # +21.375
hinge_x: float = hinge_side * enclosure_length / 2.0        # -51.0

door_top_z: float = total_body_height + door_thickness      # 48.0
hinge_z: float = door_top_z - hinge_knuckle_d / 2.0         # 38.75

hinge_pivot_x: float = hinge_x + hinge_side * (hinge_knuckle_d / 2.0 - hinge_wall_overlap)
hinge_pivot_z: float = hinge_z

# Rod center Z and blind termination X (stops cleanly before left mounting screw)
rod_z: float = total_body_height + door_thickness / 2.0     # 44.0
rod_entry_x: float = hinge_pivot_x + hinge_side * (hinge_knuckle_d / 2.0)  # -67.5
rod_end_x: float = (
    post_x_left
    - max(screw_clearance_d, door_counterbore_d) / 2.0
    - rod_screw_margin
)  # -28.375


# ==========================================================================
# HELPER FUNCTIONS
# ==========================================================================
def rounded_box(
    length: float,
    width: float,
    height: float,
    radius: float,
    bottom_chamfer: float = 0.0,
    top_chamfer: float = 0.0,
) -> cq.Workplane:
    """Box centered in X/Y with z in [0, height], vertical fillets, and optional Z-face chamfers."""
    solid = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
        .edges("|Z")
        .fillet(radius)
    )
    if bottom_chamfer > 0.0:
        solid = solid.faces("<Z").edges().chamfer(bottom_chamfer)
    if top_chamfer > 0.0:
        solid = solid.faces(">Z").edges().chamfer(top_chamfer)
    return solid


def box_from_corner(
    x0: float, y0: float, z0: float, dx: float, dy: float, dz: float
) -> cq.Workplane:
    """Axis-aligned box spanning [x0, x0+dx] x [y0, y0+dy] x [z0, z0+dz]."""
    return (
        cq.Workplane("XY")
        .box(dx, dy, dz, centered=False)
        .translate((x0, y0, z0))
    )


def z_cylinder(x: float, y: float, z0: float, diameter: float, height: float) -> cq.Workplane:
    """Vertical cylinder centered at (x, y) spanning [z0, z0 + height]."""
    return (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .center(x, y)
        .circle(diameter / 2.0)
        .extrude(height)
    )


def union_all(solids: list[cq.Workplane]) -> cq.Workplane:
    """Union a non-empty list of Workplane solids."""
    result = solids[0]
    for s in solids[1:]:
        result = result.union(s)
    return result


def hinge_knuckle(y_start: float, length: float) -> cq.Workplane:
    """One hollow hinge knuckle (axis along +Y) from y_start to y_start + length."""
    plane = cq.Plane(
        origin=(hinge_pivot_x, y_start, hinge_pivot_z),
        xDir=(1, 0, 0),
        normal=(0, 1, 0),
    )
    return (
        cq.Workplane(plane)
        .circle(hinge_knuckle_d / 2.0)
        .circle((hinge_pin_d + hinge_pin_clearance) / 2.0)
        .extrude(length)
    )


def hinge_knuckles(is_body: bool) -> cq.Workplane | None:
    """Interleaved knuckles along Y belonging to either the body or the door."""
    n = hinge_knuckle_count
    total_gap = (n - 1) * hinge_gap
    klen = (hinge_width - total_gap) / n

    knuckles: list[cq.Workplane] = []
    for i in range(n):
        belongs_to_body = (i % 2 == 0)
        if belongs_to_body == is_body:
            y0 = -hinge_width / 2.0 + i * (klen + hinge_gap)
            knuckles.append(hinge_knuckle(y0, klen))

    return union_all(knuckles) if knuckles else None


def body_knuckle_gussets() -> cq.Workplane | None:
    """Support-free 45° tapered gussets under the body's knuckles blending into the wall."""
    n = hinge_knuckle_count
    total_gap = (n - 1) * hinge_gap
    klen = (hinge_width - total_gap) / n

    # Span from the knuckle center X into the wall by 1.5 mm, tapering down at 45°
    reach = abs(hinge_pivot_x - hinge_x)  # 7.25 mm
    z_top = hinge_pivot_z                 # 38.75 (inside knuckle body)
    z_knuckle_bot = hinge_pivot_z - hinge_knuckle_d / 2.0  # 29.5
    z_base = max(body_bottom_chamfer + 1.0, z_knuckle_bot - reach)  # ~22.25

    x_outer = hinge_pivot_x
    x_wall = hinge_x - hinge_side * 1.5   # overlaps 1.5 mm into wall for clean fusion

    gussets: list[cq.Workplane] = []
    for i in range(n):
        belongs_to_body = (i % 2 == 0)
        if belongs_to_body:
            y0 = -hinge_width / 2.0 + i * (klen + hinge_gap)
            plane = cq.Plane(
                origin=(0.0, y0, 0.0),
                xDir=(1, 0, 0),
                normal=(0, 1, 0),
            )
            # In this plane: local X = global X, local Y = global -Z (since xDir x normal = (0,0,1)?
            # Let's check: (1,0,0) x (0,1,0) = (0,0,1), wait: xDir x yDir = normal ->
            # yDir = normal x xDir = (0,1,0) x (1,0,0) = (0,0,-1)!
            # So local Y = -global Z. Use -z values to place accurately in global Z.
            pts = [
                (x_wall, -z_base),
                (x_wall, -z_top),
                (x_outer, -z_knuckle_bot),
            ]
            gusset = (
                cq.Workplane(plane)
                .polyline(pts)
                .close()
                .extrude(klen)
            )
            # Cut the hinge pin bore clear through the gusset just in case
            pin_bore = (
                cq.Workplane(
                    cq.Plane(
                        origin=(hinge_pivot_x, y0 - 1.0, hinge_pivot_z),
                        xDir=(1, 0, 0),
                        normal=(0, 1, 0),
                    )
                )
                .circle((hinge_pin_d + hinge_pin_clearance) / 2.0)
                .extrude(klen + 2.0)
            )
            gussets.append(gusset.cut(pin_bore))

    return union_all(gussets) if gussets else None


def hinge_wall_slots() -> cq.Workplane | None:
    """Notches cut into the body wall at Y-bands owned by the door's knuckles."""
    n = hinge_knuckle_count
    total_gap = (n - 1) * hinge_gap
    klen = (hinge_width - total_gap) / n

    slot_clearance = 0.6
    slot_z0 = hinge_z - hinge_knuckle_d / 2.0 - 1.0
    slot_z1 = total_body_height + 1.0
    slot_margin = wall_thickness + hinge_knuckle_d + 3.0
    slot_x0 = hinge_x - slot_margin
    slot_xlen = 2.0 * slot_margin

    slots: list[cq.Workplane] = []
    for i in range(n):
        belongs_to_body = (i % 2 == 0)
        if not belongs_to_body:
            y0 = -hinge_width / 2.0 + i * (klen + hinge_gap) - slot_clearance / 2.0
            slot_ylen = klen + slot_clearance
            slots.append(
                box_from_corner(slot_x0, y0, slot_z0, slot_xlen, slot_ylen, slot_z1 - slot_z0)
            )

    return union_all(slots) if slots else None


def door_hinge_slots() -> cq.Workplane | None:
    """Notches cut through the door at Y-bands owned by the body's knuckles."""
    n = hinge_knuckle_count
    total_gap = (n - 1) * hinge_gap
    klen = (hinge_width - total_gap) / n

    slot_clearance = 0.6
    slot_z0 = total_body_height - 1.0
    slot_z1 = door_top_z + 1.0
    slot_margin = wall_thickness + hinge_knuckle_d + 3.0
    slot_x0 = hinge_x - slot_margin
    slot_xlen = 2.0 * slot_margin - 10.0

    slots: list[cq.Workplane] = []
    for i in range(n):
        belongs_to_body = (i % 2 == 0)
        if belongs_to_body:
            y0 = -hinge_width / 2.0 + i * (klen + hinge_gap) - slot_clearance / 2.0
            slot_ylen = klen + slot_clearance
            slots.append(
                box_from_corner(slot_x0, y0, slot_z0, slot_xlen, slot_ylen, slot_z1 - slot_z0)
            )

    return union_all(slots) if slots else None


def door_rod_hole() -> cq.Workplane:
    """
    Center stiffening rod bore (Y = 0) with:
      1) Main Ø(rod_d + rod_clearance) blind bore from back of door knuckle
         stopping cleanly before the left mounting screw hole (at rod_end_x).
      2) Counterbored entry socket at the back of the knuckle for the
         press-fit retainer plug (`rod_retainer_plug()`).
      3) Hidden underside M3 self-tapping set-screw pilot hole (`Ø2.8 mm`)
         stopping at the rod centerline so you can optionally lock the rod.
    """
    # Main blind bore from outside the knuckle to rod_end_x
    bore_start_x = rod_entry_x - 2.0
    bore_len = rod_end_x - bore_start_x
    main_bore = (
        cq.Workplane(
            cq.Plane(origin=(bore_start_x, 0.0, rod_z), xDir=(0, 1, 0), normal=(1, 0, 0))
        )
        .circle((rod_d + rod_clearance) / 2.0)
        .extrude(bore_len)
    )

    # Counterbored socket for the printable press-fit end plug
    plug_socket = (
        cq.Workplane(
            cq.Plane(origin=(bore_start_x, 0.0, rod_z), xDir=(0, 1, 0), normal=(1, 0, 0))
        )
        .circle(rod_plug_bore_d / 2.0)
        .extrude(2.0 + rod_plug_bore_depth)
    )

    # Hidden underside M3 set-screw hole (from door bottom up to rod center)
    setscrew_hole = z_cylinder(
        rod_setscrew_x,
        0.0,
        total_body_height - 1.0,
        rod_setscrew_d,
        door_thickness / 2.0 + 1.0,
    )

    return main_bore.union(plug_socket).union(setscrew_hole)


def rod_retainer_plug() -> cq.Workplane:
    """
    Printable press-fit end plug for the stiffening rod bore.
    Insert the 1/8" steel rod (~33-34 mm long), then press this plug into the
    back counterbore of the door knuckle to capture the rod with zero tape.
    Printed flat on its cap (cap at z = 0, shaft pointing +Z).
    """
    shaft_r = (rod_plug_bore_d - rod_plug_clearance) / 2.0
    cap_r = rod_plug_cap_d / 2.0

    cap = (
        cq.Workplane("XY")
        .circle(cap_r)
        .extrude(rod_plug_cap_h)
        .faces("<Z")
        .edges()
        .chamfer(0.35)
    )
    shaft = (
        cq.Workplane("XY")
        .workplane(offset=rod_plug_cap_h)
        .circle(shaft_r)
        .extrude(rod_plug_shaft_len)
        .faces(">Z")
        .edges()
        .chamfer(0.6)
    )
    return cap.union(shaft)


def front_finger_lift_cutout() -> cq.Workplane:
    """Ergonomic 45° finger-lift bevel on the underside of the front (+X) door edge."""
    front_x = -hinge_side * enclosure_length / 2.0  # +51.0 when hinge_side == -1
    # Wedge prism along Y centered at Y = 0
    plane = cq.Plane(
        origin=(0.0, -finger_lift_width / 2.0, 0.0),
        xDir=(1, 0, 0),
        normal=(0, 1, 0),
    )
    # Remember local Y = -global Z for xDir=(1,0,0), normal=(0,1,0)
    z0 = total_body_height - 0.5
    z1 = total_body_height + finger_lift_height
    x_outer = front_x + (-hinge_side) * 0.5
    x_inner = front_x - (-hinge_side) * finger_lift_depth
    pts = [
        (x_outer, -z0),
        (x_outer, -z1),
        (x_inner, -z0),
    ]
    return (
        cq.Workplane(plane)
        .polyline(pts)
        .close()
        .extrude(finger_lift_width)
    )


# ==========================================================================
# ENCLOSURE BODY
# ==========================================================================
def enclosure_body() -> cq.Workplane:
    body = rounded_box(
        enclosure_length,
        enclosure_width,
        total_body_height,
        corner_radius,
        bottom_chamfer=body_bottom_chamfer,
        top_chamfer=collar_rim_chamfer,
    )

    knuckles = hinge_knuckles(is_body=True)
    if knuckles is not None:
        body = body.union(knuckles)

    gussets = body_knuckle_gussets()
    if gussets is not None:
        body = body.union(gussets)

    # Collar hollow above the top plate
    collar_cutout = rounded_box(
        enclosure_length - 2.0 * wall_thickness,
        enclosure_width - 2.0 * wall_thickness,
        collar_height + 1.0,
        max(corner_radius - wall_thickness, 0.5),
    ).translate((0, 0, top_plate_z1))
    body = body.cut(collar_cutout)

    # Through-holes for the 2 big posts (bottom face up through cavity)
    for px in (post_x_left, post_x_right):
        body = body.cut(
            z_cylinder(
                px,
                0.0,
                -1.0,
                post_diameter + post_hole_clearance,
                bottom_thickness + cavity_height + 2.0,
            )
        )

    # Through-hole for the small 3rd alignment hole/pin
    body = body.cut(
        z_cylinder(
            post_x_left + small_hole_offset_x,
            small_hole_offset_y,
            -1.0,
            small_hole_d + small_hole_clearance,
            bottom_thickness + 2.0,
        )
    )

    # Notches for the door's knuckles
    wall_slots = hinge_wall_slots()
    if wall_slots is not None:
        body = body.cut(wall_slots)

    # Holes in the top plate directly above the posts (sized to post diameter)
    for px in (post_x_left, post_x_right):
        body = body.cut(
            z_cylinder(
                px,
                0.0,
                top_plate_z0 - 1.0,
                post_diameter + post_hole_clearance,
                top_plate_thickness + 2.0,
            )
        )

    return body


# ==========================================================================
# DOOR / ARMREST LID
# ==========================================================================
def door_knuckle_bridge() -> cq.Workplane | None:
    """Solid bridge connecting the door's edge to its own knuckles (overlaps past chamfer)."""
    n = hinge_knuckle_count
    total_gap = (n - 1) * hinge_gap
    klen = (hinge_width - total_gap) / n

    # Extend 2.0 mm into the door slab so the bridge fuses solidly past door_top_chamfer
    x_slab = hinge_x - hinge_side * 2.0
    bx0 = min(x_slab, hinge_pivot_x)
    bx1 = max(x_slab, hinge_pivot_x)

    bridges: list[cq.Workplane] = []
    for i in range(n):
        belongs_to_body = (i % 2 == 0)
        if not belongs_to_body:
            y0 = -hinge_width / 2.0 + i * (klen + hinge_gap)
            bridges.append(
                box_from_corner(
                    bx0,
                    y0,
                    total_body_height + 3.0,
                    bx1 - bx0,
                    klen,
                    door_thickness - 3.0,
                )
            )

    return union_all(bridges) if bridges else None


def door_locating_pins() -> cq.Workplane:
    """
    Four corner locating pins nested concentrically inside the rounded inner
    collar corners, with 1 mm self-centering lead-in chamfers at their tips.
    """
    inner_half_length = enclosure_length / 2.0 - wall_thickness
    inner_half_width = enclosure_width / 2.0 - wall_thickness
    inner_corner_r = max(corner_radius - wall_thickness, 0.5)

    # Center of inner corner arc
    arc_cx = inner_half_length - inner_corner_r
    arc_cy = inner_half_width - inner_corner_r
    # Radial distance from arc center so pin clears the curved inner wall by tolerance
    radial_offset = max(inner_corner_r - locating_pin_d / 2.0 - locating_pin_tolerance, 0.0)
    diag = radial_offset / math.sqrt(2.0)

    offset_x = arc_cx + diag
    offset_y = arc_cy + diag

    pins: list[cq.Workplane] = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            pin = (
                z_cylinder(
                    sx * offset_x,
                    sy * offset_y,
                    total_body_height - locating_pin_length,
                    locating_pin_d,
                    locating_pin_length + 0.5,  # 0.5 mm overlap into door underside
                )
                .faces("<Z")
                .edges()
                .chamfer(locating_pin_chamfer)
            )
            pins.append(pin)

    return union_all(pins)


def door() -> cq.Workplane:
    lid = rounded_box(
        enclosure_length,
        enclosure_width,
        door_thickness,
        corner_radius,
        bottom_chamfer=door_bottom_chamfer,
        top_chamfer=door_top_chamfer,
    ).translate((0, 0, total_body_height))

    knuckles = hinge_knuckles(is_body=False)
    if knuckles is not None:
        lid = lid.union(knuckles)

    bridge = door_knuckle_bridge()
    if bridge is not None:
        lid = lid.union(bridge)

    lid = lid.union(door_locating_pins())

    # 2 mounting holes + counterbores (exact verified positions & sizes)
    for px in (post_x_left, post_x_right):
        lid = lid.cut(
            z_cylinder(
                px,
                0.0,
                total_body_height - 1.0,
                screw_clearance_d,
                door_thickness + 2.0,
            )
        )
        lid = lid.cut(
            z_cylinder(
                px,
                0.0,
                total_body_height + door_thickness - door_counterbore_depth,
                door_counterbore_d,
                door_counterbore_depth + 1.0,
            )
        )

    # Notches for the body's fixed knuckles
    d_slots = door_hinge_slots()
    if d_slots is not None:
        lid = lid.cut(d_slots)

    # Center stiffening rod bore + plug counterbore + hidden underside M3 set-screw
    lid = lid.cut(door_rod_hole())

    # Front finger-lift bevel
    lid = lid.cut(front_finger_lift_cutout())

    return lid


def door_for_print() -> cq.Workplane:
    """Flip the door upside-down around door_top_z so it prints support-free."""
    return (
        door()
        .translate((0, 0, -door_top_z))
        .rotate((0, 0, 0), (0, 1, 0), 180.0)
    )


def hinge_pin_preview() -> cq.Workplane:
    """Visual only: metal hinge pin rod (not printed, shown in assembled mode)."""
    plane = cq.Plane(
        origin=(hinge_pivot_x, -enclosure_width / 2.0 - 2.0, hinge_pivot_z),
        xDir=(1, 0, 0),
        normal=(0, 1, 0),
    )
    return (
        cq.Workplane(plane)
        .circle(hinge_pin_d / 2.0)
        .extrude(enclosure_width + 4.0)
    )


# ==========================================================================
# OUTPUT / ASSEMBLY
# ==========================================================================
def build(part_mode: str = part, open_angle: float = door_open_angle) -> cq.Workplane | cq.Assembly:
    if part_mode == "body":
        return enclosure_body()

    if part_mode == "door":
        return door_for_print()

    if part_mode == "plug":
        return rod_retainer_plug()

    if part_mode == "both":
        offset_y = enclosure_width + plate_gap
        body_part = enclosure_body().translate((0, -offset_y, 0))
        door_part = door_for_print().translate((0, offset_y, 0))
        plug_part = rod_retainer_plug().translate((enclosure_length / 2.0 + 15.0, offset_y, 0))
        assy = cq.Assembly(name="flip_up_armrest_enclosure_both")
        assy.add(body_part, name="body")
        assy.add(door_part, name="door")
        assy.add(plug_part, name="rod_retainer_plug")
        return assy

    if part_mode == "assembled":
        body_part = enclosure_body()
        door_part = door().rotate(
            (hinge_pivot_x, 0.0, hinge_pivot_z),
            (hinge_pivot_x, 1.0, hinge_pivot_z),
            open_angle,
        )
        pin_part = hinge_pin_preview()

        # Position the retainer plug seated in the back of the door knuckle
        plug_seated = (
            rod_retainer_plug()
            .rotate((0, 0, 0), (0, 1, 0), 90.0)
            .translate((rod_entry_x - rod_plug_cap_h + 1.5, 0.0, rod_z))
            .rotate(
                (hinge_pivot_x, 0.0, hinge_pivot_z),
                (hinge_pivot_x, 1.0, hinge_pivot_z),
                open_angle,
            )
        )

        assy = cq.Assembly(name="flip_up_armrest_enclosure_assembled")
        assy.add(body_part, name="body")
        assy.add(door_part, name="door", color=cq.Color(0.68, 0.85, 0.90, 0.9))
        assy.add(pin_part, name="hinge_pin", color=cq.Color(0.75, 0.75, 0.75, 1.0))
        assy.add(plug_seated, name="rod_retainer_plug", color=cq.Color(0.95, 0.55, 0.20, 1.0))
        return assy

    raise ValueError(
        f"Unknown part mode: {part_mode!r}. Expected 'body', 'door', 'plug', 'both', or 'assembled'."
    )


# Support CQ-editor's built-in `show_object`
if "show_object" in globals():
    result = build(part, door_open_angle)
    show_object(result, name=f"armrest_{part}")  # type: ignore[name-defined]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build Flip-Up Armrest Enclosure with CadQuery")
    parser.add_argument(
        "--part",
        choices=["assembled", "body", "door", "plug", "both"],
        default=part,
        help="Which part/layout to build (default: %(default)s)",
    )
    parser.add_argument(
        "--door-open-angle",
        type=float,
        default=door_open_angle,
        help="Door opening angle in degrees for 'assembled' mode (default: %(default)s)",
    )
    parser.add_argument("--export-step", type=str, help="Output path for STEP file")
    parser.add_argument("--export-stl", type=str, help="Output path for STL file")
    args = parser.parse_args()

    model = build(args.part, args.door_open_angle)

    if args.export_step:
        if isinstance(model, cq.Assembly):
            model.save(args.export_step)
        else:
            cq.exporters.export(model, args.export_step)
        print(f"Exported STEP to {args.export_step}")

    if args.export_stl:
        shape = model.toCompound() if isinstance(model, cq.Assembly) else model
        cq.exporters.export(shape, args.export_stl)
        print(f"Exported STL to {args.export_stl}")
