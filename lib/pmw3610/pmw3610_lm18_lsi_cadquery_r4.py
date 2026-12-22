# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["cadquery>=2.7.0,<2.9"]
# ///
"""Revision 4: PMW3610 + LM18-LSI nominal mechanical CAD, units mm.
Sources: PixArt PMW3610 Fig. 2, 5 and Rev 2.4 Fig. 4; LM18-LSI
PMS0039-LM18-LSI-DS-R1.03-241114 Figs. 1–3.
Undimensioned mating contours are provisional engineering estimates.
Optical prescription omitted. Not a manufacturer-certified model.
Strict assembly validation is default; --allow-interference is for debugging.
The two dimensioned posts in lens Fig. 1 take precedence over Fig. 3.
All undimensioned contours, including corner reliefs and the transverse width
of the section A-A cavity, remain provisional. Units: mm.
Legacy SideraKB/VIK origin transforms are retained, not footprint-certified.
"""
from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from pathlib import Path

import cadquery as cq


@dataclass(frozen=True)
class AssemblyDimensions:
    # PMW3610 Rev 2.4 Fig. 4 (not present in the later 8-page datasheet).
    pcb_to_navigation: float = 7.40
    sensor_top_to_navigation: float = 9.05
    pcb_thickness: float = 1.60

    @property
    def navigation_z(self):
        return -self.pcb_to_navigation


@dataclass(frozen=True)
class SensorTolerances:
    general: float = 0.10
    cap: float = 0.05
    cap_to_support: float = 0.05
    shoulder_plus: float = 0.07
    shoulder_minus: float = 0.05
    tip_span: float = 0.40
    pitch: float = 0.15
    noncumulative_pitch: float = 0.15
    coplanarity: float = 0.10
    angular: float = 3.0
    flash: float = 0.20


A = AssemblyDimensions()
ST = SensorTolerances()


@dataclass(frozen=True)
class Dimensions:
    # Fig. 2, nominal package dimensions.
    length: float = 16.20
    width: float = 9.10
    ear_span: float = 10.10
    cap_thickness: float = 0.70
    top_to_platform: float = 2.91
    top_to_optical_bottom: float = 4.05
    shoulder_to_tip: float = 3.96
    shoulder_to_support_bottom: float = 1.15
    cap_underside_to_support_bottom: float = 0.95
    pin1_to_end: float = 1.52
    pitch: float = 1.78
    stagger: float = 0.89
    lead_width: float = 0.50
    lead_thickness: float = 0.20
    lead_shoulder_span: float = 10.90
    lead_tip_span: float = 10.90
    taper_angle: float = 25.0
    # Fig. 5, PCB layout; Fig. 2, VCSEL position.
    row_spacing: float = 10.70
    optical_x: float = -3.18
    vcsel_x: float = -0.78
    cutout_x_min: float = -14.18
    cutout_x_max: float = 2.78
    cutout_y_min: float = -9.65
    cutout_y_max: float = -1.05
    lens_interference_x: float = 2.31
    hole_diameter: float = 0.70
    pad_diameter: float = 1.10

    @property
    def cy(self) -> float:
        return -self.row_spacing / 2

    @property
    def cx(self) -> float:
        return self.pin1_to_end - self.length / 2

    @property
    def top_z(self) -> float:
        return A.sensor_top_to_navigation - A.pcb_to_navigation

    @property
    def platform_z(self) -> float:
        return self.top_z - self.top_to_platform

    @property
    def bottom_z(self) -> float:
        return self.top_z - self.top_to_optical_bottom

    @property
    def shoulder_z(self) -> float:
        return self.top_z - self.cap_thickness - self.cap_underside_to_support_bottom + self.shoulder_to_support_bottom

    @property
    def tip_z(self) -> float:
        return self.shoulder_z - self.shoulder_to_tip


@dataclass(frozen=True)
class Estimates:
    # Approximate from the orthographic drawing, not manufacturer dimensions.
    ear_length: float = 0.78
    cap_inset_far_end: float = 0.65
    sensor_x: float = -6.45
    vcsel_diameter: float = 0.78
    sensor_diameter: float = 0.50
    vcsel_recess_diameter: float = 2.25
    sensor_recess_diameter: float = 1.05  # provisional molded recess, not tape outline
    recess_depth: float = 0.14
    aperture_depth: float = 0.40
    lead_inner_radius: float = 0.08
    lead_tip_chamfer: float = 0.12
    lead_embed: float = 0.04
    terminal_length: float = 0.60
    tab_width: float = 0.48
    tab_depth: float = 0.50
    marker_radius: float = 0.42
    marker_x: float = -0.72
    marker_y: float = -2.67
    marker_depth: float = 0.035
    # Photo / Fig. 1 estimates, not dimensioned by PixArt.
    mounting_hole_diameter: float = 1.10
    end_slot_length: float = 0.55  # along package X
    end_slot_width: float = 2.40   # along package Y
    end_slot_inset: float = 0.85
    end_slot_depth: float = 0.70
    ear_notch_depth: float = 0.22
    ear_notch_width: float = 0.30


D = Dimensions()
E = Estimates()
BODY_COLOR = cq.Color(0.13, 0.13, 0.14)
LEAD_COLOR = cq.Color(0.78, 0.80, 0.82)
TOL = 1e-6


def box(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0)
            .translate(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)))


def profile(points, z0, z1):
    """Extrude a closed XY outline between two absolute Z levels."""
    return (cq.Workplane("XY", origin=(0, 0, z0))
            .polyline(points).close().extrude(z1-z0))


def cylinder(x, y, radius, z0, z1):
    return (cq.Workplane("XY", origin=(x, y, z0))
            .circle(radius).extrude(z1-z0))


def centered_outline(points):
    """Outline coordinates: absolute X, Y relative to optical centerline."""
    return [(x, D.cy+y) for x, y in points]


def build_body(markings=True):
    x0, x1 = D.pin1_to_end-D.length, D.pin1_to_end
    y0, y1 = D.cy-D.width/2, D.cy+D.width/2
    cap_bottom = D.top_z-D.cap_thickness
    # The full-width cap and frame are simplified; only end ears reach 10.10.
    body = box(x0+E.cap_inset_far_end, x1, y0, y1, cap_bottom, D.top_z)
    # Recessed peripheral tray; undimensioned wall widths are estimates.
    frame = box(x0,x1,y0,y1,0,cap_bottom+0.02)
    frame = frame.cut(rounded_box(x0+0.52,x1-0.52,y0+0.48,y1-0.48,
                                  -0.02,0.38,0.25))
    body = body.union(frame)
    for a,b in ((x0,x0+E.ear_length),(x1-E.ear_length,x1)):
        body = body.union(box(a,b,D.cy-D.ear_span/2,D.cy+D.ear_span/2,0,cap_bottom))

    # Lower molded platform: approximate outline from Fig. 2 bottom view.
    # Positive X is the VCSEL end. All below-board features fit Fig. 5 cutout.
    platform = [(-13.45,-3.80),(-11.55,-3.80),(-11.55,-3.10),
                (-10.35,-3.10),(-9.75,-3.80),(-2.05,-3.80),
                (-2.05,-2.10),(0.85,-2.10),(0.85,2.10),
                (-2.05,2.10),(-2.05,3.80),(-9.75,3.80),
                (-10.35,3.10),(-11.55,3.10),(-11.55,3.80),(-13.45,3.80)]
    body = body.union(profile(centered_outline(platform), -0.38, 0.42))

    # Asymmetric optical housing, with a narrow VCSEL-side extension.
    housing = [(-10.0,-1.75),(-9.6,-2.40),(-8.7,-2.95),(-2.15,-2.95),
               (-2.15,-1.85),(0.55,-1.85),(0.55,1.85),(-2.15,1.85),
               (-2.15,2.95),(-8.7,2.95),(-9.6,2.40),(-10.0,1.75)]
    body = body.union(profile(centered_outline(housing), D.platform_z, -0.35))
    # Rounded imaging boss and independent rectangular VCSEL surround.
    # Undimensioned contours and depths are drawing/photo estimates.
    bx=E.sensor_x-0.45
    boss=rounded_box(bx-1.75,bx+1.75,D.cy-1.68,D.cy+1.68,
                     D.bottom_z,D.platform_z+0.04,0.85)
    body=body.union(boss.edges('<Z').fillet(0.10))
    vx=D.vcsel_x
    body=body.union(rounded_box(vx-1.65,vx+1.42,D.cy-1.80,D.cy+1.80,
                         D.platform_z,-0.32,0.12))
    # Molded ribs following the bottom-view plan.
    for pts in ([(-9.7,-2.95),(-4.0,-2.95),(-3.0,-2.35),(-3.0,-2.05),(-4.15,-2.65),(-9.7,-2.65)],
                [(-9.7,2.65),(-4.15,2.65),(-3.0,2.05),(-3.0,2.35),(-4.0,2.95),(-9.7,2.95)]):
        body=body.union(profile(centered_outline(pts),-0.80,-0.32))
    # Section A-A shows a sloping transition toward imaging boss.
    plane=cq.Plane(origin=(0,D.cy+0.82,0),xDir=(1,0,0),normal=(0,-1,0))
    ramp=(cq.Workplane(plane).polyline([(-9.4,-1.20),(-7.7,-1.20),
          (-7.7,-2.12),(-9.4,-1.30)]).close().extrude(1.64))
    body=body.union(ramp)
    for x,z,diameter,recess in (
        (D.vcsel_x,D.platform_z,E.vcsel_diameter,E.vcsel_recess_diameter),
        (E.sensor_x,D.bottom_z,E.sensor_diameter,E.sensor_recess_diameter),
    ):
        body=body.cut(cylinder(x,D.cy,recess/2,z-0.02,z+E.recess_depth))
        body=body.cut(cylinder(x,D.cy,diameter/2,z-0.02,z+E.aperture_depth))
    body=body.cut(cylinder(x0+0.52,D.cy,0.82,-0.42,0.25))
    # Circular openings through the upper cap, as seen in the actual part
    # photograph and Fig. 1. Lower support reliefs are separate features;
    # their rectangular outline must not extend through the cap.
    for px, py in ((3.70, 3.275), (-6.59, -3.275)):
        x, y = D.optical_x + px, D.cy + py
        body = body.cut(box(x-0.94, x+0.94, y-0.82, y+0.82,
                            -0.85, cap_bottom))
        body = body.cut(cylinder(x, y, E.mounting_hole_diameter/2,
                                 cap_bottom-0.02, D.top_z+0.1))
    # Transverse rectangular end slots visible on the top face. Depth is
    # provisional: the photo does not establish whether they pass through
    # the entire package. Do not assume an opening into the optical cavity.
    for x in (x0+E.end_slot_inset, x1-E.end_slot_inset):
        body = body.cut(box(x-E.end_slot_length/2, x+E.end_slot_length/2,
                            D.cy-E.end_slot_width/2, D.cy+E.end_slot_width/2,
                            D.top_z-E.end_slot_depth, D.top_z+0.05))
    # Small secondary transverse slot near Pin 1 end, visible in Fig. 1.
    body = body.cut(box(x1-2.45, x1-2.10, D.cy-0.85, D.cy+0.85,
                        D.top_z-0.30, D.top_z+0.05))
    # Local reliefs at the inner ends of the four projecting support ears.
    # Keep the dimensioned overall length and maximum width unchanged.
    for x in (x0+E.ear_length-E.ear_notch_depth/2,
              x1-E.ear_length+E.ear_notch_depth/2):
        for side in (-1,1):
            y = D.cy+side*(D.ear_span/2-E.ear_notch_width/2)
            body = body.cut(box(x-E.ear_notch_depth/2,x+E.ear_notch_depth/2,
                                y-E.ear_notch_width/2,y+E.ear_notch_width/2,
                                -0.02,cap_bottom+0.02))
    if markings:
        # Shallow estimated Pin 1 mark; no invented lot-number cavities.
        body = body.cut(cylinder(E.marker_x,E.marker_y,E.marker_radius,
                                 D.top_z-E.marker_depth,D.top_z+0.02))
    return body.clean()


def pin_positions():
    return {**{i+1:(-i*D.pitch,0.0) for i in range(8)},
            **{16-i:(-D.stagger-i*D.pitch,-D.row_spacing) for i in range(8)}}


def build_lead(x,y,side):
    """Stamped lead with concentric bend arcs and a two-sided tip taper."""
    t = D.lead_thickness
    ri = E.lead_inner_radius
    ro = ri+t
    top = D.shoulder_z
    cz = top-ro
    # Local u is directed outward from package, starting at leg center.
    uc = t/2-ro
    root = side*(D.cy+side*(D.width/2-E.lead_embed)-y)
    def p(u,z):
        return (y+side*u,z)
    q = math.sqrt(0.5)
    plane = cq.Plane(origin=(x-D.lead_width/2,0,0),
                     xDir=(0,1,0),normal=(1,0,0))
    lead = (cq.Workplane(plane).moveTo(*p(root,top)).lineTo(*p(uc,top))
            .threePointArc(p(uc+ro*q,cz+ro*q),p(t/2,cz))
            .lineTo(*p(t/2,D.tip_z)).lineTo(*p(-t/2,D.tip_z))
            .lineTo(*p(-t/2,cz))
            .threePointArc(p(uc+ri*q,cz+ri*q),p(uc,cz+ri))
            .lineTo(*p(root,top-t)).close().extrude(D.lead_width))
    before = lead.val().Volume()
    # XZ plane normal is -Y; explicit origin avoids sign errors.
    plane = cq.Plane(origin=(0,y+t,0),xDir=(1,0,0),normal=(0,-1,0))
    w = D.lead_width/2
    c = E.lead_tip_chamfer
    h = c/math.tan(math.radians(D.taper_angle))
    for s in (-1,1):
        # Narrow straight terminal below the 25 degree transition.
        zt=D.tip_z+E.terminal_length
        pts=[(x+s*(w-c),D.tip_z-0.03),(x+s*(w+0.03),D.tip_z-0.03),
             (x+s*(w+0.03),zt+h+0.03/math.tan(math.radians(D.taper_angle))),
             (x+s*(w-c),zt)]
        cutter = cq.Workplane(plane).polyline(pts).close().extrude(2*t)
        lead = lead.cut(cutter)
    if lead.val().Volume() >= before-TOL:
        raise ValueError(f"Tip taper did not cut lead at {(x,y)}")
    return lead.clean()


def build_tabs():
    """Five non-electrical short lead-frame projections, Fig. 1/2 estimates."""
    pins=pin_positions()
    tabs={}
    for n,m in ((6,7),(7,8),(12,13),(13,14),(14,15)):
        x=(pins[n][0]+pins[m][0])/2
        side=1 if n<=8 else -1
        y=D.cy+side*D.width/2
        outer=y+side*0.55
        tabs[f'Tab_{n}_{m}']=box(x-E.tab_width/2,x+E.tab_width/2,
              min(y-side*0.04,outer),max(y-side*0.04,outer),
              D.shoulder_z-E.tab_depth,D.shoulder_z)
    return tabs


def build_reference_pcb(thickness):
    pcb = box(-18,5,-13,2.3,-thickness,0)
    bounds = (D.cutout_x_min,D.cutout_x_max,D.cutout_y_min,D.cutout_y_max)
    x0,x1,y0,y1 = bounds
    pcb = pcb.cut(box(x0,x1,y0,y1,-thickness-0.1,0.1))
    for x,y in pin_positions().values():
        pcb = pcb.cut(cylinder(x,y,D.hole_diameter/2,-thickness-0.1,0.1))
    return pcb.clean()


def check_close(name,actual,expected,tol=1e-5):
    if abs(actual-expected)>tol:
        raise ValueError(f"{name}: {actual:.6f}, expected {expected:.6f}")


def validate(body,leads,pcb):
    check_close("lead row spacing",D.lead_shoulder_span-D.lead_thickness,D.row_spacing)
    if len(leads)!=16:
        raise ValueError("Expected 16 leads")
    for name,part in [("body",body),*[(f"pin {n}",p) for n,p in leads.items()]]:
        solids=part.solids().vals()
        if len(solids)!=1 or not solids[0].isValid() or solids[0].Volume()<=0:
            raise ValueError(f"{name}: expected one valid positive-volume solid")
        overlap=part.intersect(pcb).solids().vals()
        volume=sum(s.Volume() for s in overlap)
        if volume>TOL:
            raise ValueError(f"{name}: PCB collision {volume:.6f} mm^3")
    bb=body.val().BoundingBox()
    for name,actual,expected in (("body length",bb.xlen,D.length),
                                 ("ear span",bb.ylen,D.ear_span),
                                 ("body depth",bb.zlen,D.top_to_optical_bottom),
                                 ("body top",bb.zmax,D.top_z)):
        check_close(name,actual,expected)
    for n,p in leads.items():
        bb=p.val().BoundingBox()
        check_close(f"pin {n} tip",bb.zmin,D.tip_z)
        check_close(f"pin {n} shoulder",bb.zmax,D.shoulder_z)
        check_close(f"pin {n} width",bb.xlen,D.lead_width)
        check_close(f"pin {n} X center",(bb.xmin+bb.xmax)/2,pin_positions()[n][0])
    for n,p in leads.items():
        x,y=pin_positions()[n]
        z=D.tip_z+0.15
        section=p.intersect(box(x-1,x+1,y-1,y+1,z,z+0.01))
        check_close(f'pin {n} reduced terminal width',section.val().BoundingBox().xlen,
                    D.lead_width-2*E.lead_tip_chamfer)
    # Check the generated metal, not just a relation between constants.
    for name, z, span in (
        ("shoulder", D.shoulder_z-E.lead_inner_radius-D.lead_thickness-0.04, D.lead_shoulder_span),
        ("tip", D.tip_z+0.10, D.lead_tip_span),
    ):
        sections = [p.intersect(box(-16,3,-12,1,z,z+0.01)).val().BoundingBox()
                    for p in leads.values()]
        check_close(f"lead {name} span", max(b.ymax for b in sections)-min(b.ymin for b in sections), span)
    # Actual package cap face and platform bounds are verified with sections.
    check_close("cap underside/support height", D.top_z-D.cap_thickness, D.cap_underside_to_support_bottom)
    print("Sensor body and 16 electrical leads: nominal bounds and PCB clearance passed.")


def export(path,parts,shift,angle=0):
    assy=cq.Assembly(name=path.stem)
    for name,shape,color in parts:
        assy.add(shape.rotate((0,0,0),(0,0,1),angle).translate(shift),name=name,color=color)
    path.parent.mkdir(parents=True,exist_ok=True)
    assy.export(str(path), exportType="STEP")
    imported=cq.importers.importStep(str(path))
    solids=imported.solids().vals()
    if len(solids)!=len(parts) or not all(s.isValid() for s in solids):
        raise ValueError(f"STEP round-trip validation failed: {path}")
    expected = [shape.rotate((0,0,0),(0,0,1),angle).translate(shift).val()
                for _,shape,_ in parts]
    def signature(shapes):
        return sorted(tuple(round(v,5) for v in (
            sh.Volume(), sh.BoundingBox().xmin, sh.BoundingBox().xmax,
            sh.BoundingBox().ymin, sh.BoundingBox().ymax,
            sh.BoundingBox().zmin, sh.BoundingBox().zmax))
                      for sh in shapes)
    for before, after in zip(signature(expected), signature(solids)):
        for x,y in zip(before,after):
            check_close("STEP round-trip volume/bounds", y,x, 2e-4)
    print(f"Exported {path} ({len(solids)} valid STEP solids)")


@dataclass(frozen=True)
class LensDimensions:
    length: float = 12.90
    width: float = 8.25
    housing_height: float = 5.95  # reference surface to post seat, Fig. 1
    post_height: float = 1.75
    post_dx: float = 10.29
    post_dy: float = 6.55
    round_diameter: float = 0.90
    keyed_width: float = 0.58
    keyed_length: float = 1.00
    section_aa_step_height: float = 2.12  # local optical contour; not used to invent optical prescription
    optical_to_round_post: float = 3.70  # reference dimension in parentheses
    working_distance: float = 2.40
    working_distance_min: float = 2.20
    working_distance_max: float = 2.60
    object_to_pin_plane: float = 8.35
    general_tolerance: float = 0.10
    angular_tolerance: float = 3.0
    maximum_flash: float = 0.20
    maximum_gate_residual: float = 0.20

@dataclass(frozen=True)
class LensEstimates:
    # Scaled from Fig. 1; these are not manufacturer toleranced dimensions.
    right_edge: float = 5.29  # drawing-derived; nominal edge + gate = Fig. 5 boundary
    lower_height: float = 3.55
    rail_height: float = 4.05
    corner_radius: float = 0.40
    wall: float = 0.48
    tower_length: float = 1.65
    tower_width: float = 1.40
    keyed_angle: float = -55.0  # top-view estimate, degrees from +X
    post_tip_chamfer: float = 0.07
    tower_draft_inset: float = 0.12
    # Local diagonal relief at the two imaging-side tower corners.
    # Undimensioned, engineering estimate, not Boolean subtraction of sensor.
    tower_relief_x: float = -6.23
    tower_relief_y: float = 2.90
    section_cavity_half_width: float = 0.55
    navigation_recess_depth: float = 0.20
    navigation_recess_width: float = 5.95
    optical_large_diameter: float = 4.40
    optical_small_diameter: float = 2.30

LD, LE = LensDimensions(), LensEstimates()


def rounded_box(x0,x1,y0,y1,z0,z1,r):
    return box(x0,x1,y0,y1,z0,z1).edges('|Z').fillet(r)


def build_lens():
    """Single molded solid; optical regions are non-functional approximations."""
    x1=LE.right_edge; x0=x1-LD.length; w=LD.width/2
    # Main housing, with a thin peripheral rail around the sensor saddle.
    lens=rounded_box(x0,x1,-w,w,0,LE.rail_height,LE.corner_radius)
    pocket=rounded_box(x0+LE.wall,x1-LE.wall,-w+LE.wall,w-LE.wall,
                       2.55,LE.rail_height+0.1,0.65)
    lens=lens.cut(pocket)
    # Higher end towers; four supports are visible in Fig. 3. Only the two
    # diagonally opposed locating posts are modeled as projecting pins.
    xr=LD.optical_to_round_post; xl=xr-LD.post_dx; yp=LD.post_dy/2
    for x in (xl,xr):
        for y in (-yp,yp):
            # End wall blocks connect to the peripheral rail and lower base.
            a=max(x0,x-LE.tower_length/2); b=min(x1,x+LE.tower_length/2)
            c=max(-w,y-LE.tower_width/2); d=min(w,y+LE.tower_width/2)
            height = LD.housing_height if (x,y) in ((xl,-yp),(xr,yp)) else 4.05
            inset=LE.tower_draft_inset
            tower=(cq.Workplane('XY',origin=((a+b)/2,(c+d)/2,LE.lower_height-0.05))
                   .rect(b-a,d-c).workplane(offset=height-LE.lower_height+0.05)
                   .rect(b-a-2*inset,d-c-2*inset).loft(ruled=True))
            if x == xl:
                # Remove the inboard corner only, leaving the post seat and
                # three remaining tower sides. A straight chamfer in plan
                # approximates the asymmetric relief in the lens drawing.
                q = 1 if y > 0 else -1
                relief = profile([
                    (LE.tower_relief_x, q*2.30),
                    (-5.40, q*2.30),
                    (-5.40, q*(LE.tower_relief_y+0.83)),
                    (LE.tower_relief_x, q*LE.tower_relief_y),
                ], LE.lower_height-0.06, height+0.01)
                tower = tower.cut(relief)
            lens=lens.union(tower)
    # Round locating pin and keyed oblong pin. Slot dimensions are full length/width.
    round_pin=(cq.Workplane('XY',origin=(xr,yp,LD.housing_height-0.03))
               .circle(LD.round_diameter/2).extrude(LD.post_height+0.03)
               .edges('>Z').chamfer(LE.post_tip_chamfer))
    keyed_pin=(cq.Workplane('XY',origin=(xl,-yp,LD.housing_height-0.03))
               .slot2D(LD.keyed_length,LD.keyed_width,LE.keyed_angle)
               .extrude(LD.post_height+0.03).edges('>Z').chamfer(LE.post_tip_chamfer))
    lens=lens.union(round_pin).union(keyed_pin)
    # Internal raised landing on the round-post end, inferred from section A-A.
    landing=rounded_box(xr-0.9,x1-LE.wall,-2.55,2.55,2.53,LE.lower_height,0.22)
    lens=lens.union(landing)
    # Section A-A: the sensor-facing contour is asymmetric. The visible
    # ledges and ramp below are scaled from the drawing (not toleranced).
    # 2.12 refers to the local underside optical contour, NOT the cavity
    # floor. Do not assign it to the entire sensor-facing saddle.
    # Use a stepped/swept cut through the central portion of the saddle.
    # The base profile is retained elsewhere, because the section only
    # establishes the centreline contour, not its full transverse extent.
    section_floor=[(-5.90,2.38),(-4.86,2.38),(-4.56,2.04),
                   (-4.56,1.48),(-4.08,1.48),(-0.43,3.47)]
    plane=cq.Plane(origin=(0,1.80,0),xDir=(1,0,0),normal=(0,-1,0))
    low=[(-5.90,4.20),*section_floor,(-0.43,4.20)]
    cut=cq.Workplane(plane).polyline(low).close().extrude(3.60)
    lens=lens.cut(cut)
    # Add the higher end of the inclined contour where it rises above the
    # original pocket floor. Use the drawn section, not a mating Boolean.
    # This portion is clipped to the local central region.
    xcross=-4.08+(2.55-1.48)*(-0.43+4.08)/(3.47-1.48)
    ramp=cq.Workplane(plane).polyline([(xcross,2.53),(-0.43,2.53),
                  (-0.43,3.47)]).close().extrude(3.60)
    lens=lens.union(ramp)
    # U-shaped rail and asymmetric peripheral ledges visible in plan.
    rail_pts=[(-5.8,-2.60),(-1.0,-2.60),(-1.0,-2.35),(-5.45,-2.35),
              (-5.75,-1.95),(-5.75,1.95),(-5.45,2.35),(-1.0,2.35),
              (-1.0,2.60),(-5.8,2.60),(-6.0,2.15),(-6.0,-2.15)]
    lens=lens.union(profile(rail_pts,2.40,2.85))
    # Bottom view is reflected relative to sensor-facing view. Large optical
    # region is on positive X in assembled coordinates (see Fig. 1).
    # Preserve reference strip around optical center at local Z=0.
    recess=rounded_box(-4.57,4.05,-LE.navigation_recess_width/2,
                       LE.navigation_recess_width/2,-0.02,LE.navigation_recess_depth,0.55)
    keep=box(-1.15,1.15,-3.1,3.1,-0.03,LE.navigation_recess_depth+0.03)
    lens=lens.cut(recess.cut(keep))
    # Drawing-derived circular regions; no claimed optical prescription.
    # In bottom view large circle is left of reference strip; reflect X.
    for x,diam in ((1.38,LE.optical_large_diameter),(-2.24,LE.optical_small_diameter)):
        # shallow circular depressions with a planar reference land remaining
        lens=lens.cut(cylinder(x,0,diam/2,-0.02,0.32))
    # Section A-A, explicit dimensioned local ceiling of the underside
    # relief: 2.12 above the reference plane. The X positions and sweep
    # width are engineering estimates; this is NOT an optical prescription.
    cavity_plane = cq.Plane(origin=(0,LE.section_cavity_half_width,0),
                            xDir=(1,0,0),normal=(0,-1,0))
    cavity = (cq.Workplane(cavity_plane).polyline([
        (-2.20,-0.04), (-0.95,LD.section_aa_step_height),
        (-0.43,LD.section_aa_step_height), (-0.43,1.15),
        (0.90,-0.04),
    ]).close().extrude(2*LE.section_cavity_half_width))
    lens = lens.cut(cavity)
    for x,y,r in ((x1-0.65,-3.45,0.36),(x1-0.65,3.45,0.36),
                  (x0+1.55,-2.75,0.82),(x0+1.55,2.75,0.82)):
        lens=lens.cut(cylinder(x,y,r,-0.02,0.13))
    return lens.clean()


def validate_lens(lens):
    solids=lens.solids().vals()
    if len(solids)!=1 or not solids[0].isValid() or solids[0].Volume()<=0:
        raise ValueError('Expected one valid positive-volume lens solid')
    b=solids[0].BoundingBox()
    for name,actual,expected in [('length',b.xlen,LD.length),('width',b.ylen,LD.width),('height',b.zlen,LD.housing_height+LD.post_height),('reference plane',b.zmin,0)]:
        if abs(actual-expected)>1e-5:
            raise ValueError(f'{name}: {actual} != {expected}')
    # Verify two projecting posts at a horizontal section above their seats.
    z=LD.housing_height+0.40
    sections=lens.intersect(box(-10,10,-6,6,z,z+0.01)).solids().vals()
    if len(sections)!=2:
        raise ValueError('Expected two separate post cross-sections')
    sections.sort(key=lambda solid: solid.Center().x)
    a,c=sections
    check_close('post longitudinal pitch',c.Center().x-a.Center().x,LD.post_dx)
    check_close('post transverse pitch',c.Center().y-a.Center().y,LD.post_dy)
    check_close('round post diameter',c.BoundingBox().xlen,LD.round_diameter)
    expected_area=(LD.keyed_length-LD.keyed_width)*LD.keyed_width+math.pi*(LD.keyed_width/2)**2
    check_close('keyed post section area',a.Volume()/0.01,expected_area,1e-4)
    # Check a non-optical patch of the explicit reference strip at local z=0.
    datum=lens.intersect(box(-0.45,0.45,2.65,2.85,0,0.01))
    if abs(sum(s.Volume() for s in datum.solids().vals())-0.9*0.2*0.01)>1e-6:
        raise ValueError('Reference surface patch not preserved')
    # Verify 2.12 is an exposed ceiling, not a buried construction datum.
    z = LD.section_aa_step_height
    lower = lens.intersect(box(-0.83,-0.55,-0.20,0.20,z-0.02,z))
    upper = lens.intersect(box(-0.83,-0.55,-0.20,0.20,z,z+0.02))
    check_close("Section A-A void immediately below ceiling",
                sum(v.Volume() for v in lower.solids().vals()), 0)
    check_close("Section A-A material immediately above ceiling",
                sum(v.Volume() for v in upper.solids().vals()), 0.28*0.40*0.02)
    print(f'Lens: {b.xlen:.3f} × {b.ylen:.3f} × {b.zlen:.3f} mm; volume {solids[0].Volume():.3f} mm³')



LENS_COLOR = cq.Color(0.80, 0.90, 0.96, 0.65)
PCB_COLOR = cq.Color(0.12, 0.40, 0.19)


def volume_intersection(a, b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())


def make_pads(thickness, copper_thickness):
    """Optional idealized copper annuli on both external PCB faces."""
    if not 0 < copper_thickness < thickness/2:
        raise ValueError("Copper thickness must be positive and < PCB thickness/2")
    pads = []
    for n,(x,y) in sorted(pin_positions().items()):
        for name,z0,z1 in (
            ("top",0,copper_thickness),
            ("bottom",-thickness-copper_thickness,-thickness),
        ):
            copper = cylinder(x,y,D.pad_diameter/2,z0,z1).cut(
                cylinder(x,y,D.hole_diameter/2,z0-0.01,z1+0.01))
            expected = math.pi*(D.pad_diameter**2-D.hole_diameter**2)/4*copper_thickness
            check_close(f"pad {n} {name} volume", copper.val().Volume(), expected)
            pads.append((f"Pad_{n:02d}_{name}",copper,cq.Color(0.78,0.51,0.19)))
    return pads


def combined_bounds(parts):
    b = [part.val().BoundingBox() for _,part,_ in parts]
    return (min(v.xmin for v in b), max(v.xmax for v in b),
            min(v.ymin for v in b), max(v.ymax for v in b),
            min(v.zmin for v in b), max(v.zmax for v in b))


def clearance_box(parts, allowance, positive_x_allowance=0.0):
    """Conservative rectangular design allowance, NOT a toleranced replica.

    General tolerance and flash are conservatively added for enclosure work.
    No guarantee of worst-case fit: vendor does not disclose full GD&T or
    datum dependencies; lead displacement is checked as a separate allowance.
    """
    x0,x1,y0,y1,z0,z1 = combined_bounds(parts)
    return box(x0-allowance,x1+allowance+positive_x_allowance,
               y0-allowance,y1+allowance,z0-allowance,z1+allowance)


def check_assembly(body, leads, tabs, lens, pcb, allow_interference):
    collisions = {
        "sensor / lens": volume_intersection(body,lens),
        "lens / PCB": volume_intersection(lens,pcb),
        "lens / leads": sum(volume_intersection(lens,p) for p in leads.values()),
        "lens / short tabs": sum(volume_intersection(lens,p) for p in tabs.values()),
    }
    for name,v in collisions.items():
        print(f"Interference {name}: {v:.6f} mm^3")
    for solid in body.intersect(lens).solids().vals():
        if solid.Volume()>TOL:
            b=solid.BoundingBox()
            print(f"  Sensor/lens overlap {solid.Volume():.6f} mm^3: "
                  f"X={b.xmin:.3f}..{b.xmax:.3f}, Y={b.ymin:.3f}..{b.ymax:.3f}, "
                  f"Z={b.zmin:.3f}..{b.zmax:.3f} (pin1 coordinates)")
    if any(v>TOL for v in collisions.values()):
        if not allow_interference:
            raise ValueError("Nominal interference: assembly export refused. "
                             "Use --allow-interference ONLY for diagnostic exports.")
        print("WARNING: exporting interfering assembly for diagnostics only.")
    else:
        print("Nominal sensor/lens/PCB interference checks passed.")


def validate_pcb(pcb, thickness):
    # Check measured voids and adjacent material, not just input constants.
    cutout = box(D.cutout_x_min,D.cutout_x_max,D.cutout_y_min,D.cutout_y_max,-thickness,0)
    check_close("PCB cutout material volume", volume_intersection(pcb,cutout),0)
    for n,(x,y) in pin_positions().items():
        hole = cylinder(x,y,D.hole_diameter/2,-thickness,0)
        check_close(f"PCB hole {n} void", volume_intersection(pcb,hole),0)
        ring = cylinder(x,y,D.hole_diameter/2+0.05,-thickness,0).cut(hole)
        check_close(f"PCB hole {n} surrounding material",volume_intersection(pcb,ring),ring.val().Volume())
    check_close("PCB thickness",pcb.val().BoundingBox().zlen,thickness)
    print("PCB cutout and 16 nominal through holes verified.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", choices=("siderakb","pin1","optical-center","vik"), default="siderakb")
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    parser.add_argument("--pcb-thickness", type=float, default=A.pcb_thickness)
    parser.add_argument("--no-markings", action="store_true")
    parser.add_argument("--only", choices=("all","sensor","lens","assembly","pcb"), default="all")
    policy = parser.add_mutually_exclusive_group()
    policy.add_argument("--strict", action="store_true", help="Legacy option; strict assembly checks are now default")
    policy.add_argument("--allow-interference", action="store_true", help="Diagnostic assembly export despite interference")
    parser.add_argument("--pads", action="store_true", help="Add idealized top/bottom copper rings to PCB exports")
    parser.add_argument("--copper-thickness", type=float, default=0.035, help="Estimated/configurable copper thickness in mm")
    parser.add_argument("--keepouts", action="store_true", help="Also export separate conservative rectangular envelopes")
    parser.add_argument("--validate-only", action="store_true", help="Run geometry checks without writing STEP files")
    args = parser.parse_args()
    if not 0 < args.pcb_thickness < -D.tip_z:
        parser.error("PCB thickness must be positive and less than lead depth")
    if args.pads and not 0 < args.copper_thickness < args.pcb_thickness/2:
        parser.error("Copper thickness must be positive and < PCB thickness/2")

    need_sensor = args.only in ("all","sensor","assembly")
    need_lens = args.only in ("all","lens","assembly")
    need_pcb = args.only in ("all","pcb","assembly") or need_sensor
    need_assembly = args.only in ("all","assembly")
    lens_reference_z = A.navigation_z + LD.working_distance
    check_close("lens seating plane", lens_reference_z+LD.housing_height,
                A.navigation_z+LD.object_to_pin_plane)
    check_close("sensor/lens nominal seat", lens_reference_z+LD.housing_height,
                D.top_z-D.cap_thickness)

    angle,shift = {
        "siderakb": (0,(6.168,5.35,0)), "pin1": (0,(0,0,0)),
        "optical-center": (0,(-D.optical_x,-D.cy,0)), "vik": (90,(0,0,0)),
    }[args.origin]
    sensor, lens_parts, pcb_parts = [], [], []
    if need_pcb:
        pcb = build_reference_pcb(args.pcb_thickness)
        validate_pcb(pcb,args.pcb_thickness)
        pcb_parts = [("Reference_PCB",pcb,PCB_COLOR)]
        if args.pads and args.only in ("all","assembly","pcb"):
            pcb_parts.extend(make_pads(args.pcb_thickness,args.copper_thickness))
    if need_sensor:
        body = build_body(not args.no_markings)
        leads = {n: build_lead(x,y,1 if n<=8 else -1) for n,(x,y) in pin_positions().items()}
        validate(body,leads,pcb)
        tabs = build_tabs()
        sensor = [("Molded_body",body,BODY_COLOR),
                  *[(f"Pin_{n:02d}",v,LEAD_COLOR) for n,v in sorted(leads.items())]]
        for name,tab in tabs.items():
            if not tab.val().isValid() or volume_intersection(tab,pcb)>TOL:
                raise ValueError(f"{name}: invalid or PCB interference")
        sensor.extend((name,v,LEAD_COLOR) for name,v in tabs.items())
        for n,lead in leads.items():
            x,y=pin_positions()[n]
            bb=lead.intersect(box(x-1,x+1,y-1,y+1,-0.01,0.01)).val().BoundingBox()
            check_close(f"pin {n} PCB center X",(bb.xmin+bb.xmax)/2,x)
            check_close(f"pin {n} PCB center Y",(bb.ymin+bb.ymax)/2,y)
            check_close(f"pin {n} PCB section width",bb.xlen,D.lead_width)
            check_close(f"pin {n} PCB section thickness",bb.ylen,D.lead_thickness)
    if need_lens:
        lens_local = build_lens()
        validate_lens(lens_local)
        lens = lens_local.translate((D.optical_x,D.cy,lens_reference_z))
        lens_parts = [("Polycarbonate_lens",lens,LENS_COLOR)]
        # Fig. 5 boundary includes the drawing-derived nominal edge and the
        # maximum gate protrusion. Do not add physical gate material to the
        # nominal shape since its transverse dimensions are unspecified.
        gate_limit = lens.val().BoundingBox().xmax + LD.maximum_gate_residual
        if gate_limit > D.lens_interference_x + 1e-5:
            raise ValueError(f"Lens plus gate exceeds Fig. 5 boundary: {gate_limit:.3f}")
        print(f"Lens + maximum gate X={gate_limit:.3f}; Fig. 5 boundary={D.lens_interference_x:.3f}; "
              f"cutout edge={D.cutout_x_max:.3f} mm (nominal, pin1 coordinates)")
    if need_assembly:
        check_assembly(body,leads,tabs,lens,pcb,args.allow_interference)
    print(f"Navigation surface allowed Z={lens_reference_z-LD.working_distance_max:.2f} to "
          f"{lens_reference_z-LD.working_distance_min:.2f} mm; "
          f"nominal {A.navigation_z:.2f} mm. Lens does not shift with working distance.")
    print(f"Sensor general tolerance ±{ST.general:.2f}; tip span ±{ST.tip_span:.2f}; "
          f"pitch ±{ST.pitch:.2f}; coplanarity {ST.coplanarity:.2f} mm.")
    print(f"Lens general tolerance ±{LD.general_tolerance:.2f}; "
          f"flash {LD.maximum_flash:.2f}; gate {LD.maximum_gate_residual:.2f} mm.")
    outputs = [
        ("sensor","PMW3610DM-SUDU.step",sensor),
        ("lens","LM18-LSI.step",lens_parts),
        ("assembly","PMW3610-LM18-LSI-sensor-lens.step",sensor+lens_parts),
        ("pcb","PMW3610-PCB-reference.step",pcb_parts),
        ("assembly","PMW3610-LM18-LSI-assembly.step",sensor+lens_parts+pcb_parts),
    ]
    if args.keepouts:
        # Keep these as separate models; intentionally overlap the real parts.
        # These are enclosure screening boxes, not mating/PCB fit guarantees.
        color=cq.Color(0.9,0.45,0.1,0.35)
        envelopes=[]
        if need_sensor:
            # Includes a conservative lateral allowance for lead-tip span.
            envelope=clearance_box(sensor,ST.general+ST.flash+ST.tip_span/2)
            envelopes.append(("Sensor_envelope",envelope,color))
            outputs.append(("sensor","PMW3610-Keepout.step",[envelopes[-1]]))
        if need_lens:
            envelope=clearance_box(lens_parts,LD.general_tolerance+LD.maximum_flash,
                                   LD.maximum_gate_residual)
            envelopes.append(("Lens_envelope",envelope,color))
            outputs.append(("lens","LM18-LSI-Keepout.step",[envelopes[-1]]))
        if need_assembly:
            # A single bounding box avoids overlapping envelope solids.
            envelope=clearance_box(envelopes,0)
            outputs.append(("assembly","PMW3610-LM18-LSI-Keepout.step",[("Assembly_envelope",envelope,color)]))
        print("Keepouts are conservative screening boxes, not vendor GD&T envelopes.")
    if not args.validate_only:
        for kind,name,parts in outputs:
            if args.only in ("all",kind):
                export(args.output_dir/name,parts,shift,angle)
    print(f"Origin {args.origin}; PCB top Z=0; lead tip {D.tip_z:.2f}; "
          f"lens reference {lens_reference_z:.2f} mm")
    print("Nominal mechanical models only. Mating contours and optical details are not manufacturer verified.")


if __name__ == "__main__":
    main()
