"""
FLIP-UP ARMREST ENCLOSURE (CadQuery — Tapered Aeron-Matched Edition)
==========================================================================
Converted from flip_up_armrest_enclosure.scad with:
  1) Tapered Aeron-matched teardrop/stadium silhouette (from TopView.jpg):
       - Full 70 mm width at the rear (-X) lobe covering the left post and
         alignment hole, with a 34 mm flat landing for the 29 mm hinge.
       - Smooth G1 tangent-continuous taper down to a 48 mm semicircular
         nose (R24) at the front (+X) end.
       - Uniform 3.0 mm parallel-offset hollow collar wall.
       - Print-friendly 45° edge chamfers (door top, body bottom, collar rim),
         support-free 45° hinge gussets, and a front finger-lift bevel.
  2) Center stiffening rod (Y = 0) + no-tape retention:
       - Terminates cleanly before the left mounting screw hole (-28.375 mm).
       - Counterbored back entry + printable press-fit retainer plug.
       - Hidden underside M3 self-tapping set-screw hole (Ø2.8 mm).
  3) 100% preserved mounting fit:
       - All post holes, alignment hole, screw/counterbore positions,
         heights, and hinge dimensions are completely unchanged.

Usage:
  - In CQ-editor / OCP CAD Viewer: run directly (uses `show_object` if present).
  - From CLI:
      python flip_up_armrest_enclosure.py --part both --export-stl out.stl
      python flip_up_armrest_enclosure.py --part assembled --export-step assy.step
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
bracket_plate_width: float = 58.0   # short axis of the bracket's top plate (rear lobe)

# ==========================================================================
# ENCLOSURE BODY (Tapered Aeron-matched silhouette)
# ==========================================================================
wall_thickness: float = 3.0
bottom_thickness: float = 4.0
top_plate_thickness: float = 3.0
side_margin: float = 6.0
enclosure_length: float = bracket_plate_length + side_margin * 2.0  # 102.0
enclosure_width: float = bracket_plate_width + side_margin * 2.0    # 70.0 (rear width)
cavity_height: float = post_height - top_plate_thickness            # 11.0

# Tapered bracket silhouette parameters:
# - Rear (-X) lobe: full 70 mm width with R18 shoulder arcs -> 34 mm flat hinge landing
#   (clears 29 mm hinge_width with 2.5 mm flat margin per side).
# - Front (+X) nose: sleek 48 mm full semicircular nose (R24), matching the
#   tapered Aeron bracket in TopView.jpg.
rear_corner_radius: float = 18.0
front_nose_radius: float = 24.0    # front outer width = 2 * front_nose_radius = 48.0 mm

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

# Ergonomic finger-lift bevel on the underside of the front (+X) nose
finger_lift_width: float = 24.0
finger_lift_depth: float = 2.5     # inward from front nose tip
finger_lift_height: float = 2.5    # upward from door underside

# Corner locating pins on the door's underside (nested in tapered inner arcs)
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

# Tapered profile arc centers (constant for both outer profile and wall-offset cavity)
rear_arc_cx: float = -enclosure_length / 2.0 + rear_corner_radius   # -33.0
rear_arc_cy: float = enclosure_width / 2.0 - rear_corner_radius     # 17.0
front_arc_cx: float = enclosure_length / 2.0 - front_nose_radius    # +27.0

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
def tapered_bracket_prism(
    height: float,
    inset: float = 0.0,
    bottom_chamfer: float = 0.0,
    top_chamfer: float = 0.0,
) -> cq.Workplane:
    """
    G1 tangent-continuous tapered Aeron-bracket prism spanning z in [0, height].
    Shrinking both radii by `inset` produces an exact uniform parallel offset
    because (r_rear - r_front) is invariant.
    """
    r_rear = max(rear_corner_radius - inset, 0.5)
    r_front = max(front_nose_radius - inset, 0.5)

    dx = front_arc_cx - rear_arc_cx
    dy = -rear_arc_cy
    dist = math.hypot(dx, dy)
    phi = math.atan2(dy, dx)
    # Outward normal angle of the upper (+Y) tangent line
    theta = phi + math.acos((r_rear - r_front) / dist)

    # Key perimeter points (CCW)
    p_rb_back = (rear_arc_cx - r_rear, -rear_arc_cy)
    p_rb_tan = (
        rear_arc_cx + r_rear * math.cos(-theta),
        -rear_arc_cy + r_rear * math.sin(-theta),
    )
    a_rb_mid = 1.5 * math.pi - theta / 2.0
    p_rb_mid = (
        rear_arc_cx + r_rear * math.cos(a_rb_mid),
        -rear_arc_cy + r_rear * math.sin(a_rb_mid),
    )

    p_f_bot = (
        front_arc_cx + r_front * math.cos(-theta),
        r_front * math.sin(-theta),
    )
    p_f_mid = (front_arc_cx + r_front, 0.0)
    p_f_top = (
        front_arc_cx + r_front * math.cos(theta),
        r_front * math.sin(theta),
    )

    p_rt_tan = (
        rear_arc_cx + r_rear * math.cos(theta),
        rear_arc_cy + r_rear * math.sin(theta),
    )
    a_rt_mid = (theta + math.pi) / 2.0
    p_rt_mid = (
        rear_arc_cx + r_rear * math.cos(a_rt_mid),
        rear_arc_cy + r_rear * math.sin(a_rt_mid),
    )
    p_rt_back = (rear_arc_cx - r_rear, rear_arc_cy)

    solid = (
        cq.Workplane("XY")
        .moveTo(*p_rb_back)
        .threePointArc(p_rb_mid, p_rb_tan)
        .lineTo(*p_f_bot)
        .threePointArc(p_f_mid, p_f_top)
        .lineTo(*p_rt_tan)
        .threePointArc(p_rt_mid, p_rt_back)
        .close()
        .extrude(height)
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

    reach = abs(hinge_pivot_x - hinge_x)  # 7.25 mm
    z_top = hinge_pivot_z                 # 38.75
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
            # For xDir=(1,0,0), normal=(0,1,0): local Y = -global Z.
            pts = [
                (x_wall, -z_base),
                (x_wall, -z_top),
                (x_outer, -z_knuckle_bot),
            ]
            gusset = cq.Workplane(plane).polyline(pts).close().extrude(klen)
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
    bore_start_x = rod_entry_x - 2.0
    bore_len = rod_end_x - bore_start_x
    main_bore = (
        cq.Workplane(
            cq.Plane(origin=(bore_start_x, 0.0, rod_z), xDir=(0, 1, 0), normal=(1, 0, 0))
        )
        .circle((rod_d + rod_clearance) / 2.0)
        .extrude(bore_len)
    )

    plug_socket = (
        cq.Workplane(
            cq.Plane(origin=(bore_start_x, 0.0, rod_z), xDir=(0, 1, 0), normal=(1, 0, 0))
        )
        .circle(rod_plug_bore_d / 2.0)
        .extrude(2.0 + rod_plug_bore_depth)
    )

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
    """Ergonomic 45° finger-lift bevel on the underside of the front (+X) nose."""
    front_x = -hinge_side * enclosure_length / 2.0  # +51.0 when hinge_side == -1
    plane = cq.Plane(
        origin=(0.0, -finger_lift_width / 2.0, 0.0),
        xDir=(1, 0, 0),
        normal=(0, 1, 0),
    )
    z0 = total_body_height - 0.5
    z1 = total_body_height + finger_lift_height
    x_outer = front_x + (-hinge_side) * 0.5
    x_inner = front_x - (-hinge_side) * finger_lift_depth
    pts = [
        (x_outer, -z0),
        (x_outer, -z1),
        (x_inner, -z0),
    ]
    return cq.Workplane(plane).polyline(pts).close().extrude(finger_lift_width)


# ==========================================================================
# ENCLOSURE BODY
# ==========================================================================
def enclosure_body() -> cq.Workplane:
    body = tapered_bracket_prism(
        total_body_height,
        inset=0.0,
        bottom_chamfer=body_bottom_chamfer,
        top_chamfer=collar_rim_chamfer,
    )

    knuckles = hinge_knuckles(is_body=True)
    if knuckles is not None:
        body = body.union(knuckles)

    gussets = body_knuckle_gussets()
    if gussets is not None:
        body = body.union(gussets)

    # Uniform parallel-offset hollow collar above the top plate
    collar_cutout = tapered_bracket_prism(
        collar_height + 1.0,
        inset=wall_thickness,
    ).translate((0, 0, top_plate_z1))
    body = body.cut(collar_cutout)

    # Through-holes for the 2 big posts (UNCHANGED)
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

    # Through-hole for the small 3rd alignment hole/pin (UNCHANGED)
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

    # Holes in the top plate directly above the posts (UNCHANGED)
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
    Four locating pins nested concentrically inside the tapered inner collar arcs
    (2 in the rear shoulder arcs at ±135°, 2 in the front nose arc at ±40°),
    each with exact `locating_pin_tolerance` wall clearance and a 1 mm lead-in chamfer.
    """
    r_in_rear = rear_corner_radius - wall_thickness    # 15.0
    r_in_front = front_nose_radius - wall_thickness    # 21.0
    pin_r = locating_pin_d / 2.0

    r_rear_pin = max(r_in_rear - pin_r - locating_pin_tolerance, 0.0)
    r_front_pin = max(r_in_front - pin_r - locating_pin_tolerance, 0.0)

    rear_ang = math.radians(135.0)
    front_ang = math.radians(40.0)

    centers = [
        (rear_arc_cx + r_rear_pin * math.cos(rear_ang), rear_arc_cy + r_rear_pin * math.sin(rear_ang)),
        (rear_arc_cx + r_rear_pin * math.cos(rear_ang), -(rear_arc_cy + r_rear_pin * math.sin(rear_ang))),
        (front_arc_cx + r_front_pin * math.cos(front_ang), r_front_pin * math.sin(front_ang)),
        (front_arc_cx + r_front_pin * math.cos(front_ang), -r_front_pin * math.sin(front_ang)),
    ]

    pins: list[cq.Workplane] = []
    for cx, cy in centers:
        pin = (
            z_cylinder(
                cx,
                cy,
                total_body_height - locating_pin_length,
                locating_pin_d,
                locating_pin_length + 0.5,
            )
            .faces("<Z")
            .edges()
            .chamfer(locating_pin_chamfer)
        )
        pins.append(pin)

    return union_all(pins)


def door() -> cq.Workplane:
    lid = tapered_bracket_prism(
        door_thickness,
        inset=0.0,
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

    # 2 mounting holes + counterbores (UNCHANGED)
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
        plug_part = rod_retainer_plug().translate(
            (enclosure_length / 2.0 + hinge_knuckle_d + 12.0, offset_y, 0)
        )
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
