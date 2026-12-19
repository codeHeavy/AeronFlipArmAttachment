/* ==========================================================================
   FLIP-UP ARMREST ENCLOSURE
   ==========================================================================
   Sits over an existing chair-arm bracket that has:
     - 2 large posts sticking up, each with a screw hole down its center
       (these are used to bolt the whole enclosure down onto the bracket)
     - 1 smaller 3rd hole, used here as an alignment / anti-rotation pin hole

   STRUCTURE (bottom to top):
     1) Solid BOTTOM plate - 2 holes for the posts to poke through, plus
        the small alignment hole.
     2) Main CAVITY - hollow, clears the post height.
     3) Solid TOP PLATE - 2 screw clearance holes, directly above the posts.
     4) COLLAR - hollow standoff walls above the top plate. This is the
        extra headroom for the door's mounting screw, which sticks down
        out of the door and needs somewhere to go before it reaches the
        top-plate holes. collar_height sets how much room that screw
        tip has.
     5) DOOR - closes down onto the top of the collar. Has the same
        2-hole layout as the top plate, since the armrest bolts through
        those same 2 screws.

   One long screw per post: through the door hole, down through the
   collar space, through the top-plate hole, down the main cavity,
   through the bottom-plate hole, and into the screw hole in the post.
   That one screw clamps door + collar/body + post all together.

   The door hinges at the BACK edge on a printed knuckle hinge. A metal
   rod/cylinder (hinge_pin_d) passes through the knuckles as the pin (not
   printed) so the door can flip up to vertical.

   *** IMPORTANT ***
   Every dimension below is an ESTIMATE, scaled off your photos against the
   5mm graph paper background. Photos have perspective/parallax error.
   MEASURE YOUR ACTUAL BRACKET WITH CALIPERS and update the values in the
   "MEASURE THESE" section before printing anything.
   ========================================================================== */

/* [What to render] */
// "assembled" = preview body + door together (door partly open, for checking fit)
// "body"      = just the fixed enclosure (flat, ready to print)
// "door"      = just the door/lid (flat, ready to print)
// "both"      = body and door laid out side by side on the print bed, both flat
part = "both"; // ["assembled","body","door","both"]
door_open_angle = -2;   // degrees. 0 = closed/flat. 90 = fully vertical. Preview only.
plate_gap = 10;         // spacing between the two parts when part == "both"

/* ===================== BRACKET / POST GEOMETRY =====================
   MEASURE THESE against your actual bracket. Values below are estimated
   from your photos on 5mm grid paper. */
post_diameter        = 13;    // diameter of the 2 big posts
post_height          = 14;    // how far the posts stick up above the bracket plate
post_screw_hole_d    = 7.5;   // diameter of the hole down the center of each post
post_spacing         = 42.75; // center-to-center distance between the 2 big posts

small_hole_d         = 8;     // diameter of the smaller 3rd hole
small_hole_offset_x  = -7;    // position of the 3rd hole, relative to LEFT post center
small_hole_offset_y  = -13;   // (measure this offset directly off your top-view photo)

bracket_plate_length = 90;    // long axis of the bracket's top plate (the traced oval)
bracket_plate_width  = 58;    // short axis of the bracket's top plate

/* ===================== ENCLOSURE BODY ===================== */
wall_thickness   = 3;
bottom_thickness = 4;
top_plate_thickness = 3;   // solid top plate, holds the 2 screw clearance holes
side_margin      = 6;      // extra material around the bracket footprint, per side
enclosure_length = bracket_plate_length + side_margin*2;
enclosure_width  = bracket_plate_width  + side_margin*2;
cavity_height    = post_height - top_plate_thickness;    // post passes THROUGH the top plate; its top face ends up flush with the top plate's outer (top) surface
corner_radius    = 5;

post_hole_clearance = 0.6;               // added to post_diameter for the bottom-plate hole
screw_clearance_d   = post_screw_hole_d + 1.0; // clearance hole through top plate AND door
small_hole_clearance = 0.4;

/* ===================== COLLAR (standoff above the top plate) =====================
   Extra hollow headroom above the top plate so the mounting screw, which
   sticks down out of the closed door, has somewhere to go before it
   reaches the top-plate holes. */
collar_height = 22;

/* ===================== DOOR / ARMREST LID =====================
   The door has the SAME 2-hole layout as the enclosure top plate (directly
   over the 2 posts) - the armrest bolts on through those same holes. */
door_thickness             = 8;
door_counterbore_d         = 9;   // recess so the screw head sits flush/below the surface
door_counterbore_depth     = 3;

// small corner pins on the door's underside that drop into the collar
// and sit close to the inner wall to stop the door wobbling laterally
// when closed
locating_pin_d         = 6;    // diameter of each corner locating pin
locating_pin_length    = collar_height - 20; // how far it drops into the collar (keeps clear of the top plate)
locating_pin_tolerance = 0.15;  // gap between the pin and the inner wall face

/* ===================== HINGE (printed knuckle hinge) =====================
   A 6.5mm metal rod/cylinder passes through the knuckles as the hinge pin.
   It is NOT printed - just sized as a through-hole here. */
hinge_pin_d          = 6.5;   // diameter of your hinge cylinder/rod
hinge_pin_clearance  = 0.3;   // slip-fit clearance added to the pin hole
hinge_knuckle_d      = 18.5;    // outer diameter of each knuckle (keep >= pin_d + ~6mm of wall)
hinge_gap            = 0.2;   // gap between adjacent knuckles
hinge_knuckle_count  = 3;     // odd number: on a 3-count, 2 knuckles go to one part, 1 to the other
hinge_wall_overlap   = 2;     // how far the knuckle sinks into its wall/edge to fuse solidly
hinge_width          = 29;    // total length (along the width) the hinge assembly spans - does NOT need to span the full wall width. Centered by default.
hinge_side           = -1;    // -1 = hinge on the near (-X) edge, +1 = hinge on the far (+X) edge

rod_d = 3.175; // 1/8" diameter = 3.175mm
rod_clearance = 0.15;

$fn = 64;

// ---------------------------------------------------------------------
// DERIVED VALUES - you shouldn't need to touch these
// ---------------------------------------------------------------------
// z where the top plate starts / ends
top_plate_z0 = bottom_thickness + cavity_height;
top_plate_z1 = top_plate_z0 + top_plate_thickness;
// overall height of the fixed enclosure (bottom .. top of the collar, where the door rests)
total_body_height = top_plate_z1 + collar_height;

post_x_left  = -post_spacing/2;
post_x_right =  post_spacing/2;
hinge_x      = hinge_side * enclosure_length/2;   // which end of the enclosure the hinge is on

// door_top_z is the plane the knuckle's top point and the door's own top
// face must share (so the door can be flipped onto that plane and print
// its hinge barrel support-free - see door_for_print()). hinge_z is
// SOLVED from that requirement, rather than fixed at total_body_height,
// so it stays correct for any hinge_knuckle_d / door_thickness combo.
door_top_z = total_body_height + door_thickness;
hinge_z    = door_top_z - hinge_knuckle_d/2;   // seam / knuckle-center height

// The knuckles don't sit ON the wall face - they sit further out,
// overlapping into the wall by hinge_wall_overlap to fuse solidly. The
// REAL pin axis is therefore offset from hinge_x, not equal to it. Any
// rotation of the door for preview must pivot around THIS point, or the
// door's own knuckle geometry sweeps off-axis and clips the wall.
hinge_pivot_x = hinge_x + hinge_side * (hinge_knuckle_d/2 - hinge_wall_overlap);
hinge_pivot_z = hinge_z;

// ======================================================================
// HELPER MODULES
// ======================================================================

module rounded_box(l, w, h, r) {
    hull() {
        for (xs = [-1, 1])
            for (ys = [-1, 1])
                translate([xs*(l/2 - r), ys*(w/2 - r), 0])
                    cylinder(r = r, h = h);
    }
}

// One hinge knuckle: a short cylinder (axis along Y) with the pin hole
// bored through it, positioned along the hinge edge and fused into the
// owning part by overlapping into the wall/door edge.
module hinge_knuckle(y_start, len) {
    translate([hinge_pivot_x, y_start, hinge_pivot_z])
        rotate([-90, 0, 0])
            difference() {
                cylinder(d = hinge_knuckle_d, h = len);
                translate([0, 0, -1])
                    cylinder(d = hinge_pin_d + hinge_pin_clearance, h = len + 2);
            }
}

// Generates the full set of interleaved knuckles along the width of the
// part, alternating between "body" and "door". is_body=true returns the
// knuckles that belong to the fixed enclosure; is_body=false returns the
// ones that belong to the door.
module hinge_knuckles(is_body) {
    n = hinge_knuckle_count;
    total_gap = (n - 1) * hinge_gap;
    klen = (hinge_width - total_gap) / n;
    for (i = [0 : n - 1]) {
        belongs_to_body = (i % 2 == 0); // knuckle 0,2,4.. = body ; 1,3.. = door
        if (belongs_to_body == is_body) {
            y0 = -hinge_width/2 + i * (klen + hinge_gap);
            hinge_knuckle(y0, klen);
        }
    }
}

// Cuts a notch into the top of the back wall at every Y-band that
// belongs to the DOOR's knuckles (not the body's). Without this, the
// wall is solid all the way across and the door's knuckle segments have
// nowhere to go when the door swings closed - they'd be sitting inside
// solid wall material instead of passing freely through it.
module hinge_wall_slots() {
    n = hinge_knuckle_count;
    total_gap = (n - 1) * hinge_gap;
    klen = (hinge_width - total_gap) / n;

    slot_clearance = 0.6;                 // a little extra room so the knuckle isn't a press-fit
    // cut from just below the knuckle's lowest point, all the way up
    // past the actual top of the wall (total_body_height) - not just up
    // to hinge_z, since hinge_z can sit above or below the wall's top
    // depending on hinge_knuckle_d vs door_thickness
    slot_z0        = hinge_z - hinge_knuckle_d/2 - 1;
    slot_z1        = total_body_height + 1;
    // spans generously on BOTH sides of hinge_x so it works regardless of
    // hinge_side (the knuckle protrudes toward hinge_x + hinge_side*offset)
    slot_margin    = wall_thickness + hinge_knuckle_d + 3;
    slot_x0        = hinge_x - slot_margin;
    slot_xlen      = 2 * slot_margin;

    for (i = [0 : n - 1]) {
        belongs_to_body = (i % 2 == 0);
        if (!belongs_to_body) { // door-owned band -> cut a slot here
            y0 = -hinge_width/2 + i * (klen + hinge_gap) - slot_clearance/2;
            slot_ylen = klen + slot_clearance;
            translate([slot_x0, y0, slot_z0])
                cube([slot_xlen, slot_ylen, slot_z1 - slot_z0]);
        }
    }
}

// Cuts a notch through the DOOR at every Y-band that belongs to the
// BODY's knuckles (the opposite of hinge_wall_slots). The body's
// knuckles are fixed in place and don't move - but the door's slab
// rotates around them, so the door needs clearance at those bands or it
// would collide with the body's knuckles both at rest and while opening.
module door_hinge_slots() {
    n = hinge_knuckle_count;
    total_gap = (n - 1) * hinge_gap;
    klen = (hinge_width - total_gap) / n;

    slot_clearance = 0.6;
    // cut all the way through the door's thickness (with a little margin
    // above and below) at these bands - the body's knuckle occupies the
    // full door thickness here by construction (see hinge_z / door_top_z)
    slot_z0     = total_body_height - 1;
    slot_z1     = door_top_z + 1;
    slot_margin = wall_thickness + hinge_knuckle_d + 3;
    slot_x0     = hinge_x - slot_margin;
    slot_xlen   = 2 * slot_margin - 10;

    for (i = [0 : n - 1]) {
        belongs_to_body = (i % 2 == 0);
        if (belongs_to_body) { // body-owned band -> cut a slot here
            y0 = -hinge_width/2 + i * (klen + hinge_gap) - slot_clearance/2;
            slot_ylen = klen + slot_clearance;
            translate([slot_x0, y0, slot_z0])
                cube([slot_xlen, slot_ylen, slot_z1 - slot_z0]);
        }
    }
}

module door_rod_hole() {
    translate([-enclosure_length, 0, total_body_height + door_thickness/2])
        rotate([0, 90, 0])
            cylinder(
                d = rod_d + rod_clearance,
                h = enclosure_length
            );
}

// ======================================================================
// ENCLOSURE BODY (fixed part - screws down to the chair bracket)
// Solid bottom, hollow main cavity, solid top plate with 2 screw holes,
// then a hollow collar standoff above that gives the door's protruding
// screw somewhere to go, topped by where the door closes.
// ======================================================================
module enclosure_body() {
    difference() {
        union() {
            rounded_box(enclosure_length, enclosure_width, total_body_height, corner_radius);
            hinge_knuckles(is_body = true);
        }

        // main cavity between bottom and top plate - REMOVED so the body
        // is solid here. (Was a rounded_box cutout from z=bottom_thickness,
        // height=cavity_height - left here as a comment in case you want
        // it back.)
        // translate([0, 0, bottom_thickness])
        //     rounded_box(enclosure_length - 2*wall_thickness,
        //                 enclosure_width  - 2*wall_thickness,
        //                 cavity_height,
        //                 max(corner_radius - wall_thickness, 0.5));

        // collar hollow - above the top plate, gives the protruding screw
        // tip room before it reaches the top-plate holes
        translate([0, 0, top_plate_z1])
            rounded_box(enclosure_length - 2*wall_thickness,
                        enclosure_width  - 2*wall_thickness,
                        collar_height + 1,
                        max(corner_radius - wall_thickness, 0.5));

        // through-holes for the 2 big posts - now run the FULL height from
        // the bottom face up through where the cavity used to be, since
        // that space is now solid material instead of open air
        for (px = [post_x_left, post_x_right])
            translate([px, 0, -1])
                cylinder(d = post_diameter + post_hole_clearance, h = bottom_thickness + cavity_height + 2);

        // through-hole for the small 3rd alignment hole/pin
        translate([post_x_left + small_hole_offset_x, small_hole_offset_y, -1])
            cylinder(d = small_hole_d + small_hole_clearance, h = bottom_thickness + 2);

        // notches for the door's knuckles to sit in / pass through
        hinge_wall_slots();

        // holes in the TOP plate, directly above the posts - sized to the
        // POST diameter (not the screw), so the post's body passes fully
        // through the top plate and its flat top face lands flush with
        // the top plate's outer surface, where the door closes. The
        // screw itself threads into the post's own smaller center hole.
        for (px = [post_x_left, post_x_right])
            translate([px, 0, top_plate_z0 - 1])
                cylinder(d = post_diameter + post_hole_clearance, h = top_plate_thickness + 2);
    }
}

// Fills the gap between the door's edge (at hinge_x) and its own
// knuckles (centered further out at hinge_pivot_x). The knuckle only
// naturally overlaps the door slab through hinge_wall_overlap - a thin
// sliver - so this adds a solid bridge across exactly the z-band where
// the knuckle and the door slab already share the same plane
// (total_body_height .. door_top_z, i.e. the door's own thickness).
module door_knuckle_bridge() {
    n = hinge_knuckle_count;
    total_gap = (n - 1) * hinge_gap;
    klen = (hinge_width - total_gap) / n;

    bx0 = min(hinge_x, hinge_pivot_x);
    bx1 = max(hinge_x, hinge_pivot_x);

    for (i = [0 : n - 1]) {
        belongs_to_body = (i % 2 == 0);
        if (!belongs_to_body) { // door-owned band
            y0 = -hinge_width/2 + i * (klen + hinge_gap);
            translate([bx0, y0, total_body_height+3])
                cube([bx1 - bx0, klen, door_thickness - 3]);
        }
    }
}

// Small locating pins on the underside of the door, near each corner.
// When the door closes they drop down into the collar and sit just
// inside the enclosure's inner wall faces, taking up the lateral slop
// that otherwise lets the door wobble side to side when closed.
module door_locating_pins() {
    inner_half_length = enclosure_length/2 - wall_thickness;
    inner_half_width  = enclosure_width/2  - wall_thickness;
    inner_corner_r    = max(corner_radius - wall_thickness, 0.5);

    // pull the pin in from the mathematical corner by the fillet radius
    // (so its square-ish footprint clears the rounded inner corner) plus
    // the tolerance plus its own half-width
    offset_x = inner_half_length - locating_pin_tolerance - locating_pin_d/2;
    offset_y = inner_half_width  - locating_pin_tolerance - locating_pin_d/2;

    for (sx = [-1, 1])
        for (sy = [-1, 1])
            translate([sx*offset_x, sy*offset_y, total_body_height - locating_pin_length])
                cylinder(d = locating_pin_d, h = locating_pin_length);
}

// ======================================================================
// DOOR (moving part - your armrest screws to the top of this, through
// the same 2 holes that line up with the posts/enclosure top plate)
// ======================================================================
module door() {
    difference() {
        union() {
            translate([0, 0, total_body_height])
                rounded_box(enclosure_length, enclosure_width, door_thickness, corner_radius);
            hinge_knuckles(is_body = false);
            door_knuckle_bridge();
            door_locating_pins();
        }

        // the 2 mounting holes - same layout as the enclosure top plate,
        // directly above the posts - with a counterbore so the screw head
        // sits flush. The screw shank below the door drops into the
        // collar space when the door is closed.
        for (px = [post_x_left, post_x_right]) {
            translate([px, 0, total_body_height - 1])
                cylinder(d = screw_clearance_d, h = door_thickness + 2);

            translate([px, 0, total_body_height + door_thickness - door_counterbore_depth])
                cylinder(d = door_counterbore_d, h = door_counterbore_depth + 1);
        }

        // notches so the enclosure's own (fixed) knuckles have room to
        // sit and rotate freely relative to the door
        door_hinge_slots();
        
        door_rod_hole();
    }
}

// Flips the door upside-down around the door_top_z plane (the plane the
// knuckle-top and the door's top face share). After this flip that plane
// sits on the bed at z=0, so the round knuckle is tangent to the bed
// along its full length - the standard support-free way to print a
// horizontal round hinge barrel.
module door_for_print() {
    rotate([0, 180, 0])
        translate([0, 0, -door_top_z])
            door();
}

// Visual only - represents the 6mm metal rod/cylinder you insert as the
// hinge pin. Not printed. Only shown in "assembled" mode.
module hinge_pin_preview() {
    color("silver")
        translate([hinge_pivot_x, -enclosure_width/2 - 2, hinge_pivot_z])
            rotate([-90, 0, 0])
                cylinder(d = hinge_pin_d, h = enclosure_width + 4);
}

// ======================================================================
// OUTPUT
// ======================================================================
if (part == "body") {
    enclosure_body();

} else if (part == "door") {
    // flipped so the knuckle-top/door-top plane sits on the bed - see
    // door_for_print() - this prints the hinge knuckle support-free
    door_for_print();

} else if (part == "both") {
    // both parts, flat on the bed, side by side (offset along Y so
    // neither part's footprint overlaps the other)
    translate([0, -(enclosure_width/2 + plate_gap + enclosure_width/2), 0])
        enclosure_body();

    translate([0, (enclosure_width/2 + plate_gap + enclosure_width/2), 0])
        door_for_print();

} else { // "assembled" preview
    enclosure_body();
    color("lightblue", 0.9)
        translate([hinge_pivot_x, 0, hinge_pivot_z])
            rotate([0, door_open_angle, 0])
                translate([-hinge_pivot_x, 0, -hinge_pivot_z])
                    door();
    hinge_pin_preview();
}
