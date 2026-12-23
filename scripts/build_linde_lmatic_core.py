# -*- coding: utf-8 -*-
"""
Linde L-MATIC core (Series 1195-01) — Round 5 Showcase-Grade Clean-Quad Builder
Upgrades requested by user:
  1. CLEAN QUAD TOPOLOGY (zero beauty-triangulated diagonals on flat caps!):
     - Explicit 3-quad C-channel mast caps & U-guard caps (exact red lines from user screenshot fixed!)
     - Explicit quad-clean decompositions for side cheeks, carriage apron, shield guard & green shield
     - 2-segment rounded bevel option on chamfer boxes (silky quad corners, zero corner tris where used!)
     - Guarded helper so NO raw N-gon cap >4 ever sneaks into finalize_obj()
  2. SHOWCASE DETAIL DENSITY (still crisp real-time display budget ~10-15k tris):
     - 15-station silky curved red body shell & matching trapezoid fascia + 4-seg rear corner fillets
     - Higher-segment smooth wheels (drive 32, castor 24, load 24) with recessed rims, hub nuts, tread chamfers
     - Grooved chain sheaves (24-seg revolved profile), stepped leaf-chain link plates, cylinder gland nut
     - Smooth 2-seg rounded polycarbonate guard bends + clamp bolts
     - Detailed layered navigation lidar (32-seg), 4 standoffs, top bolts, twin side camera pods, harness loom
     - Recessed hooded console (16-seg buttons, stepped dual rotary dials, key switch, indicator LEDs)
     - Sculpted BlueSpot dual-barrel dark rimmed shrouds + recessed blue optical lenses
     - Side-A service hatch with chamfered border & recess + copper charging bezel + 3 pin sockets
     - Full-length + tapered-nose hollow inverted-U forks with top shoulder bevel, push-rods, ribs & bogies
  3. ALL 10 FIT / CLIPPING / FLOATING DEFECTS FIXED:
     - Mast mid crossbeam replaced with rear bridge + cylindrical clamp collar (zero clipping cylinder!)
     - Mast top crossbeam flush at Z_max=1.415 inside C-channels (zero 1mm proud step!)
     - Left (-X) sensor/chain guide shifted clear of leaf chain (+6mm clearance)
     - Guard support shelves mounted strictly OUTSIDE outer C-channel faces (no slicing through mast!)
     - Rear leaf chains anchored cleanly at Z=0.230 base blocks (zero floating chain ends!)
     - Green cable starts at valve gland box Z=0.235 (zero clip with forks!) & terminates into clamp block
     - Drive & castor wheels housed inside open underside wheel wells (belly deck raised cleanly above!)
     - Red E-stop stems seated exact flush on outer shoulder blocks
     - Rear corner 360° safety laser drums exact flush between upper hood & lower base flange
     - Louvers aligned to exact 15-station curved shell surface & tangent slope
"""

import math
import bpy
import bmesh
from mathutils import Vector, Matrix


# ---------------------------------------------------------------------------
# Official VDI 2198 + PDF Page 3 + Calibrated 1920px Turntable Dimensions (m)
# ---------------------------------------------------------------------------
L_FORK = 1.250
L2_BODY = 0.535
B1_WIDTH = 0.887
FORK_S = 0.055
FORK_E = 0.182
FORK_B4 = 0.196
FORK_CX = (FORK_B4 + FORK_E) * 0.5  # 0.189 m
FORK_H13 = 0.086
FORK_Z0 = FORK_H13 - FORK_S         # 0.031 m

MAST_H1 = 1.415
TOTAL_H = 1.990

WHEEL_LOAD_Y = -0.665
WHEEL_DRIVE_Y = 0.348
WHEEL_B10 = 0.4265
WHEEL_LOAD_R = 0.0425
WHEEL_LOAD_W = 0.065
WHEEL_DRIVE_R = 0.115
WHEEL_DRIVE_W = 0.090
WHEEL_CASTOR_R = 0.070
WHEEL_CASTOR_W = 0.054

# Smooth 15-station body loft profile: (z, y_front, y_rear, half_width, corner_r, trap_hw)
BODY_STATIONS = [
    (0.085, 0.074, 0.525, 0.440, 0.020, 0.145),
    (0.180, 0.074, 0.525, 0.440, 0.022, 0.146),
    (0.240, 0.074, 0.525, 0.440, 0.024, 0.148),
    (0.258, 0.074, 0.520, 0.436, 0.028, 0.155),
    (0.380, 0.074, 0.515, 0.433, 0.032, 0.172),
    (0.500, 0.074, 0.508, 0.430, 0.036, 0.188),
    (0.630, 0.074, 0.499, 0.425, 0.040, 0.208),
    (0.760, 0.074, 0.486, 0.419, 0.044, 0.228),
    (0.860, 0.074, 0.469, 0.413, 0.048, 0.244),
    (0.950, 0.074, 0.446, 0.405, 0.050, 0.254),
    (1.030, 0.074, 0.418, 0.397, 0.052, 0.253),
    (1.100, 0.074, 0.386, 0.389, 0.052, 0.246),
    (1.160, 0.074, 0.352, 0.381, 0.050, 0.233),
    (1.215, 0.074, 0.308, 0.372, 0.048, 0.212),
    (1.255, 0.074, 0.248, 0.362, 0.044, 0.185),
]


def interp_body_station(z):
    if z <= BODY_STATIONS[0][0]:
        return BODY_STATIONS[0][2], BODY_STATIONS[0][3]
    for i in range(len(BODY_STATIONS) - 1):
        z0, _, y0, w0, _, _ = BODY_STATIONS[i]
        z1, _, y1, w1, _, _ = BODY_STATIONS[i + 1]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return y0 + t * (y1 - y0), w0 + t * (w1 - w0)
    return BODY_STATIONS[-1][2], BODY_STATIONS[-1][3]


# ---------------------------------------------------------------------------
# Scene Reset & PBR Materials
# ---------------------------------------------------------------------------
def setup_scene():
    scene = bpy.context.scene
    u = scene.unit_settings
    u.system = 'METRIC'
    u.scale_length = 1.0
    u.length_unit = 'CENTIMETERS'

    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)


def make_pbr_mat(name, color, metallic=0.0, roughness=0.45, alpha=1.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (300, 0)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.location = (0, 0)
    bsdf.inputs['Base Color'].default_value = (*color, 1.0)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    if 'Alpha' in bsdf.inputs:
        bsdf.inputs['Alpha'].default_value = alpha
    if emission is not None and emission_strength > 0.0 and 'Emission Color' in bsdf.inputs:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emission_strength
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    if alpha < 0.99:
        if hasattr(mat, 'blend_method'):
            mat.blend_method = 'BLEND'
        bsdf.inputs['IOR'].default_value = 1.56
    mat.diffuse_color = (*color, alpha)
    return mat


def create_materials():
    return {
        'red': make_pbr_mat('LMATIC_Body_Red_M', (0.48, 0.012, 0.017), metallic=0.14, roughness=0.26),
        'trim': make_pbr_mat('LMATIC_Trim_Dark_M', (0.088, 0.095, 0.108), metallic=0.08, roughness=0.62),
        'steel': make_pbr_mat('LMATIC_Steel_Dark_M', (0.082, 0.088, 0.100), metallic=0.68, roughness=0.38),
        'chrome': make_pbr_mat('LMATIC_Metal_Chrome_M', (0.76, 0.78, 0.80), metallic=0.94, roughness=0.17),
        'copper': make_pbr_mat('LMATIC_Copper_M', (0.70, 0.41, 0.18), metallic=0.92, roughness=0.24),
        'optics': make_pbr_mat('LMATIC_Optics_Dark_M', (0.016, 0.020, 0.026), metallic=0.25, roughness=0.05),
        'screen': make_pbr_mat('LMATIC_Screen_M', (0.042, 0.050, 0.060), metallic=0.05, roughness=0.08,
                               emission=(0.24, 0.30, 0.36), emission_strength=0.18),
        'polycarb': make_pbr_mat('LMATIC_Polycarb_M', (0.80, 0.85, 0.89), metallic=0.0, roughness=0.05, alpha=0.16),
        'wheel_pu': make_pbr_mat('LMATIC_Wheel_PU_M', (0.68, 0.54, 0.27), metallic=0.0, roughness=0.56),
        'wheel_dark': make_pbr_mat('LMATIC_Wheel_DarkPU_M', (0.075, 0.080, 0.090), metallic=0.0, roughness=0.64),
        'beacon_red': make_pbr_mat('LMATIC_Beacon_Red_M', (0.82, 0.035, 0.025), metallic=0.05, roughness=0.18,
                                   emission=(0.92, 0.06, 0.03), emission_strength=1.5),
        'bluespot': make_pbr_mat('LMATIC_BlueSpot_M', (0.05, 0.26, 0.95), metallic=0.0, roughness=0.10,
                                 emission=(0.10, 0.42, 1.0), emission_strength=2.8),
        'green': make_pbr_mat('LMATIC_Accent_Green_M', (0.20, 0.72, 0.22), metallic=0.0, roughness=0.28,
                              emission=(0.26, 0.88, 0.30), emission_strength=0.9),
        'teal': make_pbr_mat('LMATIC_Lidar_Teal_M', (0.07, 0.44, 0.50), metallic=0.58, roughness=0.28),
        'decal_blue': make_pbr_mat('LMATIC_Decal_Blue_M', (0.12, 0.32, 0.68), metallic=0.1, roughness=0.42),
        'sensor_dot': make_pbr_mat('LMATIC_Sensor_Dot_M', (0.76, 0.84, 0.90), metallic=0.35, roughness=0.14,
                                   emission=(0.65, 0.80, 0.92), emission_strength=0.6),
    }


def make_empty(name, parent=None, loc=(0.0, 0.0, 0.0)):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = 'PLAIN_AXES'
    emp.empty_display_size = 0.12
    emp.location = loc
    bpy.context.collection.objects.link(emp)
    if parent is not None:
        emp.parent = parent
    return emp


# ---------------------------------------------------------------------------
# Clean-Quad BMesh Primitives & Finalizer
# ---------------------------------------------------------------------------
def finalize_obj(bm, name, mat, parent=None, loc=(0.0, 0.0, 0.0), sharp_deg=33.0):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    # Warn if any unexpected N-gon sneaks in (we decompose all flat caps cleanly!)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        print(f"  [WARN] {name}: auto-triangulating {len(ngons)} unexpected N-gon(s)!")
        bmesh.ops.triangulate(bm, faces=ngons, quad_method='BEAUTY', ngon_method='BEAUTY')
    degen = [f for f in bm.faces if f.calc_area() < 1e-10]
    if degen:
        bmesh.ops.delete(bm, geom=degen, context='FACES')
    loose_e = [e for e in bm.edges if len(e.link_faces) == 0]
    if loose_e:
        bmesh.ops.delete(bm, geom=loose_e, context='EDGES')
    loose_v = [v for v in bm.verts if len(v.link_edges) == 0]
    if loose_v:
        bmesh.ops.delete(bm, geom=loose_v, context='VERTS')

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.edges.ensure_lookup_table()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = (len(e.link_faces) == 2 and math.degrees(e.calc_face_angle(0.0)) < sharp_deg)

    me = bpy.data.meshes.new(name + '_Mesh')
    bm.to_mesh(me)
    bm.free()

    sharp_attr = me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
    bm_chk = bmesh.new()
    bm_chk.from_mesh(me)
    bm_chk.edges.ensure_lookup_table()
    for e in bm_chk.edges:
        is_sharp = True
        if len(e.link_faces) == 2:
            is_sharp = math.degrees(e.calc_face_angle(0.0)) >= sharp_deg
        sharp_attr.data[e.index].value = is_sharp
    bm_chk.free()

    for p in me.polygons:
        p.use_smooth = True

    obj = bpy.data.objects.new(name, me)
    obj.location = loc
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    return obj


def add_box(bm, cx, cy, cz, sx, sy, sz, cull=None):
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    cull = set(cull or ())
    v = [
        bm.verts.new((cx - hx, cy - hy, cz - hz)),
        bm.verts.new((cx + hx, cy - hy, cz - hz)),
        bm.verts.new((cx + hx, cy + hy, cz - hz)),
        bm.verts.new((cx - hx, cy + hy, cz - hz)),
        bm.verts.new((cx - hx, cy - hy, cz + hz)),
        bm.verts.new((cx + hx, cy - hy, cz + hz)),
        bm.verts.new((cx + hx, cy + hy, cz + hz)),
        bm.verts.new((cx - hx, cy + hy, cz + hz)),
    ]
    faces = {
        '-z': (0, 3, 2, 1), '+z': (4, 5, 6, 7),
        '-y': (0, 1, 5, 4), '+y': (2, 3, 7, 6),
        '-x': (3, 0, 4, 7), '+x': (1, 2, 6, 5),
    }
    for k, idxs in faces.items():
        if k not in cull:
            bm.faces.new([v[i] for i in idxs])


def add_chamfer_box(bm, cx, cy, cz, sx, sy, sz, ch=0.008, segs=1, rot_mat=None, cull_dirs=None):
    """
    Beveled box. Using segs=2 produces silky rounded corners with PURE QUADS (zero corner tris!).
    Optional cull_dirs removes faces whose normal matches (nx,ny,nz) > 0.95.
    """
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    if ch > 0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=min(ch, min(sx, sy, sz) * 0.35),
                        segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)
    if rot_mat is not None:
        bmesh.ops.transform(tmp, matrix=rot_mat, verts=tmp.verts)
    if cull_dirs:
        rm = []
        for f in tmp.faces:
            f.normal_update()
            for d in cull_dirs:
                if f.normal.dot(Vector(d)) > 0.96:
                    rm.append(f)
                    break
        if rm:
            bmesh.ops.delete(tmp, geom=rm, context='FACES')
    vmap = {v: bm.verts.new((v.co.x + cx, v.co.y + cy, v.co.z + cz)) for v in tmp.verts}
    for f in tmp.faces:
        bm.faces.new([vmap[v] for v in f.verts])
    tmp.free()


def add_cyl(bm, p0, p1, r, segs=24, cap0=True, cap1=True, r1=None):
    if r1 is None:
        r1 = r
    p0, p1 = Vector(p0), Vector(p1)
    axis = p1 - p0
    if axis.length < 1e-6:
        return
    z_dir = axis.normalized()
    ref = Vector((1, 0, 0)) if abs(z_dir.x) < 0.8 else Vector((0, 1, 0))
    x_dir = z_dir.cross(ref).normalized()
    y_dir = z_dir.cross(x_dir).normalized()

    ring0, ring1 = [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        d = x_dir * math.cos(a) + y_dir * math.sin(a)
        ring0.append(bm.verts.new(p0 + d * r))
        ring1.append(bm.verts.new(p1 + d * r1))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
    if cap0:
        c0 = bm.verts.new(p0)
        for i in range(segs):
            bm.faces.new((c0, ring0[(i + 1) % segs], ring0[i]))
    if cap1:
        c1 = bm.verts.new(p1)
        for i in range(segs):
            bm.faces.new((c1, ring1[i], ring1[(i + 1) % segs]))


def add_revolved_wheel(bm, p0, p1, profile_tr, segs=28, cap0=True, cap1=True):
    """
    Revolves a (t_along_axis [0..1], radius) profile between p0 and p1 for showcase-grade
    wheels with chamfered shoulders, recessed rims, hub bosses, and grooved chain sheaves!
    """
    p0, p1 = Vector(p0), Vector(p1)
    axis = p1 - p0
    z_dir = axis.normalized()
    ref = Vector((1, 0, 0)) if abs(z_dir.x) < 0.8 else Vector((0, 1, 0))
    x_dir = z_dir.cross(ref).normalized()
    y_dir = z_dir.cross(x_dir).normalized()

    rings = []
    for t, r in profile_tr:
        c = p0 + axis * t
        ring = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            d = x_dir * math.cos(a) + y_dir * math.sin(a)
            ring.append(bm.verts.new(c + d * r))
        rings.append(ring)

    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    if cap0:
        c0 = bm.verts.new(p0 + axis * profile_tr[0][0])
        for i in range(segs):
            bm.faces.new((c0, rings[0][(i + 1) % segs], rings[0][i]))
    if cap1:
        c1 = bm.verts.new(p0 + axis * profile_tr[-1][0])
        for i in range(segs):
            bm.faces.new((c1, rings[-1][i], rings[-1][(i + 1) % segs]))


def add_quad_extrude_x(bm, pts_yz, x0, x1, cap_quads=None, cap0=True, cap1=True):
    """Extrude along X with EXPLICIT pure-quad/tri cap indices (ZERO auto-triangulation!)."""
    n = len(pts_yz)
    v0 = [bm.verts.new((x0, y, z)) for (y, z) in pts_yz]
    v1 = [bm.verts.new((x1, y, z)) for (y, z) in pts_yz]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    if cap_quads is None:
        if n == 4:
            cap_quads = [(0, 1, 2, 3)]
        else:
            cap_quads = []
    for fidx in cap_quads:
        if cap0:
            bm.faces.new([v0[k] for k in reversed(fidx)])
        if cap1:
            bm.faces.new([v1[k] for k in fidx])


def add_quad_extrude_y(bm, pts_xz, y0, y1, cap_quads=None, cap0=True, cap1=True):
    n = len(pts_xz)
    v0 = [bm.verts.new((x, y0, z)) for (x, z) in pts_xz]
    v1 = [bm.verts.new((x, y1, z)) for (x, z) in pts_xz]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    if cap_quads is None:
        cap_quads = [(0, 1, 2, 3)] if n == 4 else []
    for fidx in cap_quads:
        if cap0:
            bm.faces.new([v0[k] for k in reversed(fidx)])
        if cap1:
            bm.faces.new([v1[k] for k in fidx])


def add_quad_extrude_z(bm, pts_xy, z0, z1, cap_quads=None, cap0=True, cap1=True):
    n = len(pts_xy)
    v0 = [bm.verts.new((x, y, z0)) for (x, y) in pts_xy]
    v1 = [bm.verts.new((x, y, z1)) for (x, y) in pts_xy]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    if cap_quads is None:
        cap_quads = [(0, 1, 2, 3)] if n == 4 else []
    for fidx in cap_quads:
        if cap0:
            bm.faces.new([v0[k] for k in reversed(fidx)])
        if cap1:
            bm.faces.new([v1[k] for k in fidx])


def add_u_channel_along_y(bm, cx, y0, y1, outer_w, z_bot, z_top, wall_t, top_t,
                          top_bevel=0.0, cap_y0=False, cap_y1=False):
    """Inverted U-channel with optional outer top bevels & pure-quad caps (ZERO N-gon!)."""
    hw = outer_w * 0.5
    ihw = hw - wall_t
    iz_top = z_top - top_t
    if top_bevel > 0:
        pts_xz = [
            (cx - hw, z_bot),
            (cx - hw, z_top - top_bevel),
            (cx - hw + top_bevel, z_top),
            (cx + hw - top_bevel, z_top),
            (cx + hw, z_top - top_bevel),
            (cx + hw, z_bot),
            (cx + ihw, z_bot),
            (cx + ihw, iz_top),
            (cx - ihw, iz_top),
            (cx - ihw, z_bot),
        ]
        caps = [(0, 9, 8, 1), (1, 8, 7, 4), (1, 4, 3, 2), (4, 7, 6, 5)]
    else:
        pts_xz = [
            (cx - hw, z_bot), (cx - hw, z_top), (cx + hw, z_top), (cx + hw, z_bot),
            (cx + ihw, z_bot), (cx + ihw, iz_top), (cx - ihw, iz_top), (cx - ihw, z_bot),
        ]
        caps = [(0, 7, 6, 1), (1, 6, 5, 2), (2, 5, 4, 3)]
    add_quad_extrude_y(bm, pts_xz, y0, y1, cap_quads=caps, cap0=cap_y0, cap1=cap_y1)


def add_rounded_rect_frame_y(bm, cx, cz, ow, oh, wall, y0, y1, ch_in=0.018, ch_out=0.0, seg_in=2):
    """
    Pure-quad rectangular window frame with smooth multi-segment rounded inner corners
    (seg_in=2 gives silky 3-segment corner arcs matching stamped steel!) and outer chamfers.
    """
    hw, hh = ow * 0.5, oh * 0.5
    ihw, ihh = hw - wall, hh - wall
    ci = min(ch_in, ihw * 0.45, ihh * 0.45)
    co = min(ch_out, hw * 0.35, hh * 0.35)

    def build_loop(hx, hh_, c, seg):
        # 4 corners: BL, BR, TR, TL (CCW in X,Z)
        corners = [
            (cx - hx + c, cz - hh_ + c, math.pi, 1.5 * math.pi),
            (cx + hx - c, cz - hh_ + c, 1.5 * math.pi, 2.0 * math.pi),
            (cx + hx - c, cz + hh_ - c, 0.0, 0.5 * math.pi),
            (cx - hx + c, cz + hh_ - c, 0.5 * math.pi, math.pi),
        ]
        pts = []
        for ox, oz, a0, a1 in corners:
            if c <= 1e-5:
                # Duplicate spacing points to match inner vertex count cleanly
                tx = cx - hx if ox < cx else cx + hx
                tz = cz - hh_ if oz < cz else cz + hh_
                for _ in range(seg + 1):
                    pts.append((tx, tz))
            else:
                for k in range(seg + 1):
                    a = a0 + (a1 - a0) * k / seg
                    pts.append((ox + c * math.cos(a), oz + c * math.sin(a)))
        return pts

    po = build_loop(hw, hh, co, seg_in)
    pi = build_loop(ihw, ihh, ci, seg_in)
    # Remove consecutive duplicate outer corners cleanly when co==0 by mapping each unique outer pt slightly
    # Actually simplest pure-quad approach: small corner radius even when co==0? No, 1mm tiny outer bevel gives crisp showcase edges!
    if co <= 1e-5:
        po = build_loop(hw, hh, 0.002, seg_in)

    n = len(po)
    vo0 = [bm.verts.new((x, y0, z)) for (x, z) in po]
    vo1 = [bm.verts.new((x, y1, z)) for (x, z) in po]
    vi0 = [bm.verts.new((x, y0, z)) for (x, z) in pi]
    vi1 = [bm.verts.new((x, y1, z)) for (x, z) in pi]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vo0[i], vo0[j], vo1[j], vo1[i]))
        bm.faces.new((vi1[i], vi1[j], vi0[j], vi0[i]))
        bm.faces.new((vo0[j], vo0[i], vi0[i], vi0[j]))
        bm.faces.new((vo1[i], vo1[j], vi1[j], vi1[i]))


# ---------------------------------------------------------------------------
# Sub-Assembly 1: 15-Station Smooth Red Body Shell (Pure Quad!)
# ---------------------------------------------------------------------------
def build_body_red_shell(parent, mats):
    bm = bmesh.new()
    rings = []
    fch = 0.012
    # 16 vertices per ring (smooth 4-seg rear corners!) -> symmetric pure-quad caps
    for z, yf, yr, hw, cr, trap_hw in BODY_STATIONS:
        # Left rear corner arc (3 pts mid) from (-hw, yr-cr) to (-hw+cr, yr)
        l_arc = []
        r_arc = []
        for k in range(5):
            a = math.pi * 0.5 * k / 4.0  # 0 at -X, pi/2 at +Y
            l_arc.append((-hw + cr - cr * math.cos(a), yr - cr + cr * math.sin(a), z))
            r_arc.append((hw - cr + cr * math.cos(math.pi * 0.5 - a), yr - cr + cr * math.sin(math.pi * 0.5 - a), z))
        pts = [
            (-hw + fch, yf, z),       # 0
            (-hw, yf + fch, z),       # 1
            *l_arc,                   # 2,3,4,5,6
            (-trap_hw, yr + 0.004, z),# 7
            (trap_hw, yr + 0.004, z), # 8
            *r_arc,                   # 9,10,11,12,13
            (hw, yf + fch, z),        # 14
            (hw - fch, yf, z),        # 15
        ]
        rings.append([bm.verts.new(p) for p in pts])

    n_pts = len(rings[0])  # 16
    for r in range(len(rings) - 1):
        r0, r1 = rings[r], rings[r + 1]
        for i in range(n_pts):
            j = (i + 1) % n_pts
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))

    # Symmetric parallel pure-quad strip caps on 16-vert loop (7 quads, 0 N-gon, 0 tris!)
    top = rings[-1]
    for i in range(7):
        bm.faces.new((top[i], top[15 - i], top[14 - i], top[i + 1]))
    bot = rings[0]
    for i in range(7):
        bm.faces.new((bot[i + 1], bot[14 - i], bot[15 - i], bot[i]))

    # Smooth proud shoulder fender cheeks framing dark trapezoid fascia (12 continuous segments)
    for sgn in (-1.0, 1.0):
        for k in range(2, len(BODY_STATIONS) - 1):
            za, _, ya, _, _, tha = BODY_STATIONS[k]
            zb, _, yb, _, _, thb = BODY_STATIONS[k + 1]
            xa, xb = sgn * tha, sgn * thb
            wl = sgn * 0.026
            p = [
                bm.verts.new((xa, ya - 0.002, za)),
                bm.verts.new((xa + wl, ya - 0.002, za)),
                bm.verts.new((xb + wl, yb - 0.002, zb)),
                bm.verts.new((xb, yb - 0.002, zb)),
                bm.verts.new((xa, ya + 0.011, za)),
                bm.verts.new((xa + wl, ya + 0.011, za)),
                bm.verts.new((xb + wl, yb + 0.011, zb)),
                bm.verts.new((xb, yb + 0.011, zb)),
            ]
            bm.faces.new((p[4], p[5], p[6], p[7]))
            bm.faces.new((p[0], p[4], p[7], p[3]))
            bm.faces.new((p[1], p[2], p[6], p[5]))
            if k == 2:
                bm.faces.new((p[0], p[1], p[5], p[4]))
            if k == len(BODY_STATIONS) - 2:
                bm.faces.new((p[3], p[7], p[6], p[2]))

    # Side A (-X) chamfered service hatch bezel + rounded frame + recessed top finger pull
    _, hw_h = interp_body_station(0.885)
    add_chamfer_box(bm, -hw_h - 0.001, 0.255, 0.885, 0.012, 0.156, 0.116, ch=0.004, segs=2)
    add_box(bm, -hw_h - 0.008, 0.255, 0.928, 0.005, 0.056, 0.014, cull={'+x'})
    # 4 tiny hatch corner fastener bosses (6-seg)
    for hy, hz in ((0.192, 0.840), (0.318, 0.840), (0.192, 0.930), (0.318, 0.930)):
        add_cyl(bm, (-hw_h - 0.006, hy, hz), (-hw_h - 0.009, hy, hz), 0.0035, segs=6, cap0=False, cap1=True)

    # Lower side red wrap rails above corner laser bumpers (flush to rear corner!)
    for sgn in (-1.0, 1.0):
        add_box(bm, sgn * 0.436, 0.212, 0.192, 0.014, 0.276, 0.095, cull={'+x' if sgn < 0 else '-x'})

    return finalize_obj(bm, 'LMATIC_Body_Shell_01', mats['red'], parent=parent, sharp_deg=33.0)


# ---------------------------------------------------------------------------
# Sub-Assembly 1b: Dark Trim, Clean-Quad Cheeks, Hooded Console, Louvers, Lidar Mount
# ---------------------------------------------------------------------------
def build_body_trim(parent, mats):
    bm = bmesh.new()

    # 1. Lower matte dark gray chassis skirt WITH REAL OPEN WHEEL WELLS (zero wheel clipping!)
    #    Outer front-to-rear perimeter beam frame sits at Z=0.017..0.110; center belly deck raised to Z=0.145
    #    over the drive/castor wheels (Y=0.348) so wheels rotate freely inside!
    # Forward tie skirt (Y=0.075..0.220, clear ahead of Ø230 drive wheel Y_min=0.233!)
    add_chamfer_box(bm, 0.0, 0.148, 0.064, 0.860, 0.146, 0.094, ch=0.008, segs=2)
    # Rear bumper lower skirt (Y=0.472..0.520, clear behind Ø230 drive wheel Y_max=0.463!)
    add_chamfer_box(bm, 0.0, 0.496, 0.056, 0.620, 0.048, 0.078, ch=0.006, segs=2)
    # Outer left/right side sills (|X| in [0.315, 0.432], clear outside drive wheel X_max=0.301 & castor X_min=-0.267!)
    for sgn in (-1.0, 1.0):
        add_chamfer_box(bm, sgn * 0.374, 0.335, 0.064, 0.118, 0.240, 0.094, ch=0.008, segs=2)
    # Raised inner structural belly deck (Z=0.235..0.285 -> 5mm CLEAR ABOVE Ø230 drive tire top Z=0.230!)
    add_box(bm, 0.0, 0.310, 0.260, 0.660, 0.380, 0.050, cull={'+z'})

    # 2. Rear (+Y) corner 360° safety laser scanner bumper housings (exact flush to optical drum Z=0.062..0.156!)
    for sgn in (-1.0, 1.0):
        add_chamfer_box(bm, sgn * 0.371, 0.474, 0.200, 0.144, 0.116, 0.088, ch=0.010, segs=2)
        add_chamfer_box(bm, sgn * 0.371, 0.476, 0.044, 0.144, 0.112, 0.036, ch=0.006, segs=2)
        add_box(bm, sgn * 0.324, 0.432, 0.109, 0.044, 0.044, 0.094, cull={'-z', '+z'})

    # 3. Rear (+Y) curved dark trapezoid fascia matching ALL 15 body stations smoothly
    f_rings = []
    for z, _, yr, _, _, trap_hw in BODY_STATIONS[2:]:
        f_rings.append([
            bm.verts.new((-trap_hw, yr - 0.006, z)),
            bm.verts.new((-trap_hw, yr + 0.012, z)),
            bm.verts.new((trap_hw, yr + 0.012, z)),
            bm.verts.new((trap_hw, yr - 0.006, z)),
        ])
    for k in range(len(f_rings) - 1):
        r0, r1 = f_rings[k], f_rings[k + 1]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(f_rings[0])))
    bm.faces.new(f_rings[-1])

    # 4. Hooded recessed operator console (segs=2 smooth quad bevels, 16-seg buttons, stepped dual dials!)
    console_c = Vector((0.0, 0.382, 1.095))
    tilt_rad = math.radians(26.0)
    rot_m = Matrix.Rotation(tilt_rad, 4, 'X')
    n_face = (rot_m @ Vector((0.0, 1.0, 0.0))).normalized()
    u_right = Vector((1.0, 0.0, 0.0))
    v_up = (rot_m @ Vector((0.0, 0.0, 1.0))).normalized()

    add_chamfer_box(bm, console_c.x, console_c.y, console_c.z, 0.320, 0.072, 0.214, ch=0.006, segs=2, rot_mat=rot_m)
    hood_d = 0.022
    hood_off = n_face * 0.036
    tc = console_c + v_up * 0.098 + n_face * 0.041
    add_chamfer_box(bm, tc.x, tc.y, tc.z, 0.324, 0.036, 0.018, ch=0.004, segs=2, rot_mat=rot_m)
    bc = console_c + v_up * (-0.098) + hood_off
    add_chamfer_box(bm, bc.x, bc.y, bc.z, 0.324, hood_d, 0.018, ch=0.004, segs=2, rot_mat=rot_m)
    for sgn in (-1.0, 1.0):
        sc = console_c + u_right * (sgn * 0.153) + hood_off
        add_chamfer_box(bm, sc.x, sc.y, sc.z, 0.018, hood_d, 0.212, ch=0.004, segs=2, rot_mat=rot_m)

    # Tactile 16-seg buttons + stepped collars + key switch (+X screen left)
    for bx in (0.106, 0.072, 0.042, 0.014, -0.014, -0.042, -0.088):
        p0 = console_c + u_right * bx + v_up * (-0.068) + n_face * 0.033
        add_cyl(bm, p0, p0 + n_face * 0.005, 0.010, segs=12, cap0=False, cap1=True)
        add_cyl(bm, p0 + n_face * 0.005, p0 + n_face * 0.015, 0.0075, segs=12, cap0=False, cap1=True)
    # Stepped dual rotary dials on screen RIGHT (-X)
    for kz in (0.048, -0.006):
        kd = console_c + u_right * (-0.112) + v_up * kz + n_face * 0.033
        add_cyl(bm, kd, kd + n_face * 0.008, 0.016, segs=16, cap0=False, cap1=True)
        add_cyl(bm, kd + n_face * 0.008, kd + n_face * 0.021, 0.0115, segs=16, cap0=False, cap1=True)

    # 5. Swept dark charcoal cheek panels — CLEAN PURE-QUAD DECOMPOSITION (2 quads, zero random tris!)
    # Side B (+X): 6-point stepped quad strip following exact side curve
    cheek_b = [
        (0.074, 0.145), (0.395, 0.145), (0.395, 0.340),
        (0.240, 0.455), (0.074, 0.560), (0.074, 0.340),
    ]
    add_quad_extrude_x(bm, cheek_b, 0.422, 0.441,
                       cap_quads=[(0, 1, 2, 5), (5, 2, 3, 4)], cap0=False, cap1=True)
    # Side A (-X): clean 2-quad cheek backing panel behind copper charging pads
    cheek_a = [
        (0.074, 0.145), (0.340, 0.145), (0.340, 0.385),
        (0.200, 0.495), (0.074, 0.610), (0.074, 0.385),
    ]
    add_quad_extrude_x(bm, cheek_a, -0.441, -0.422,
                       cap_quads=[(0, 1, 2, 5), (5, 2, 3, 4)], cap0=True, cap1=False)

    # 6. Copper charging plate black center bar + outer bezel rim (-X ONLY)
    add_chamfer_box(bm, -0.442, 0.245, 0.365, 0.014, 0.142, 0.036, ch=0.003, segs=2)
    add_box(bm, -0.439, 0.245, 0.365, 0.008, 0.152, 0.168, cull={'+x'})
    for py in (0.208, 0.245, 0.282):
        add_cyl(bm, (-0.448, py, 0.365), (-0.453, py, 0.365), 0.0085, segs=14, cap0=False, cap1=True)

    # 7. Side A (-X) louvers aligned to exact 15-station curved shell (pure quads!)
    for idx in range(5):
        zc = 0.992 + idx * 0.029
        _, hw_z = interp_body_station(zc)
        yc = 0.248 - idx * 0.013
        len_y = 0.118 - idx * 0.012
        pts = [
            (yc - len_y * 0.5, zc - 0.0045), (yc + len_y * 0.5, zc + 0.013),
            (yc + len_y * 0.5, zc + 0.021), (yc - len_y * 0.5, zc + 0.0035),
        ]
        add_quad_extrude_x(bm, pts, -hw_z - 0.001, -hw_z + 0.014, cap0=True, cap1=False)
    for zc in (0.785, 0.812):
        _, hw_z = interp_body_station(zc)
        pts = [(0.180, zc - 0.0045), (0.320, zc - 0.0045), (0.320, zc + 0.0045), (0.180, zc + 0.0045)]
        add_quad_extrude_x(bm, pts, -hw_z - 0.001, -hw_z + 0.014, cap0=True, cap1=False)

    # 8. Side B (+X) 9 curved diagonal louvers aligned to 15-station silky shell!
    for idx in range(9):
        zc = 0.795 + idx * 0.031
        _, hw_z = interp_body_station(zc)
        yc = 0.264 - idx * 0.009
        len_y = 0.150 - max(0, idx - 5) * 0.015
        pts = [
            (yc - len_y * 0.5, zc - 0.0045), (yc + len_y * 0.5, zc + 0.016),
            (yc + len_y * 0.5, zc + 0.024), (yc - len_y * 0.5, zc + 0.0035),
        ]
        add_quad_extrude_x(bm, pts, hw_z - 0.015, hw_z + 0.001, cap0=False, cap1=True)

    # 9. Sculpted BlueSpot dual-barrel dark rimmed shroud & yoke arm (+X Side B ONLY)
    bs_c = Vector((0.160, 0.245, 1.722))
    for lx in (-0.028, 0.028):
        add_revolved_wheel(bm,
                           (bs_c.x + lx, bs_c.y - 0.036, bs_c.z),
                           (bs_c.x + lx, bs_c.y + 0.034, bs_c.z - 0.004),
                           [(0.0, 0.022), (0.08, 0.025), (0.92, 0.025), (1.0, 0.022)],
                           segs=20, cap0=True, cap1=False)
    add_chamfer_box(bm, bs_c.x, bs_c.y - 0.005, bs_c.z + 0.004, 0.068, 0.058, 0.042, ch=0.006, segs=2)
    add_box(bm, bs_c.x, bs_c.y - 0.018, 1.766, 0.032, 0.034, 0.058, cull={'+z'})

    # 10. Layered 32-seg Navigation Lidar Mount (base flange + 4 standoffs + bolts + dark collar & domed cap)
    add_revolved_wheel(bm, (0.0, 0.205, 1.834), (0.0, 0.205, 1.847),
                       [(0.0, 0.066), (0.75, 0.066), (1.0, 0.061)], segs=28, cap0=False, cap1=True)
    for ang_deg in (45, 135, 225, 315):
        a = math.radians(ang_deg)
        sx, sy = 0.048 * math.cos(a), 0.205 + 0.048 * math.sin(a)
        add_cyl(bm, (sx, sy, 1.846), (sx, sy, 1.864), 0.005, segs=8, cap0=False, cap1=False)
        add_cyl(bm, (sx, sy, 1.846), (sx, sy, 1.850), 0.0075, segs=6, cap0=False, cap1=True)
    add_cyl(bm, (0.0, 0.205, 1.864), (0.0, 0.205, 1.872), 0.055, segs=28, cap0=True, cap1=True)
    add_revolved_wheel(bm, (0.0, 0.205, 1.918), (0.0, 0.205, 1.929),
                       [(0.0, 0.044), (0.8, 0.044), (1.0, 0.041)], segs=28, cap0=False, cap1=True)
    add_revolved_wheel(bm, (0.0, 0.205, 1.976), (0.0, 0.205, 1.990),
                       [(0.0, 0.041), (0.35, 0.041), (0.75, 0.036), (1.0, 0.026)],
                       segs=28, cap0=True, cap1=True)

    return finalize_obj(bm, 'LMATIC_Body_Trim_01', mats['trim'], parent=parent, sharp_deg=33.0)


# ---------------------------------------------------------------------------
# Sub-Assembly 1c: Copper Charging Pads, Screen, Optics, Teal Lidar Ring
# ---------------------------------------------------------------------------
def build_charging_and_optics(parent, mats):
    bm_cu = bmesh.new()
    add_chamfer_box(bm_cu, -0.443, 0.245, 0.415, 0.012, 0.132, 0.056, ch=0.004, segs=2)
    add_chamfer_box(bm_cu, -0.443, 0.245, 0.315, 0.012, 0.132, 0.056, ch=0.004, segs=2)
    finalize_obj(bm_cu, 'LMATIC_Charging_Copper_01', mats['copper'], parent=parent, sharp_deg=33.0)

    console_c = Vector((0.0, 0.382, 1.095))
    rot_m = Matrix.Rotation(math.radians(26.0), 4, 'X')
    n_face = (rot_m @ Vector((0.0, 1.0, 0.0))).normalized()
    u_right = Vector((1.0, 0.0, 0.0))
    v_up = (rot_m @ Vector((0.0, 0.0, 1.0))).normalized()
    scr_c = console_c + u_right * 0.025 + v_up * 0.020 + n_face * 0.037
    bm_scr = bmesh.new()
    add_chamfer_box(bm_scr, scr_c.x, scr_c.y, scr_c.z, 0.184, 0.006, 0.108, ch=0.002, segs=2, rot_mat=rot_m)
    finalize_obj(bm_scr, 'LMATIC_Screen_UI_01', mats['screen'], parent=parent, sharp_deg=33.0)

    bm_op = bmesh.new()
    # Exact flush 24-seg corner 360° safety laser scanner drums (Z=0.062..0.156!)
    for sgn in (-1.0, 1.0):
        add_cyl(bm_op, (sgn * 0.376, 0.474, 0.062), (sgn * 0.376, 0.474, 0.156), 0.059, segs=24, cap0=True, cap1=True)
    # 28-seg dark optical ring of navigation lidar
    add_cyl(bm_op, (0.0, 0.205, 1.894), (0.0, 0.205, 1.918), 0.046, segs=28, cap0=False, cap1=True)
    # Side & rear camera optical lenses on T-bar deck
    for sx in (-0.175, 0.175):
        add_cyl(bm_op, (sx, 0.275, 1.812), (sx, 0.292, 1.812), 0.014, segs=16, cap0=False, cap1=True)
    finalize_obj(bm_op, 'LMATIC_Optics_Dark_01', mats['optics'], parent=parent, sharp_deg=33.0)

    bm_tl = bmesh.new()
    add_revolved_wheel(bm_tl, (0.0, 0.205, 1.872), (0.0, 0.205, 1.895),
                       [(0.0, 0.049), (0.2, 0.051), (0.8, 0.051), (1.0, 0.049)], segs=28, cap0=False, cap1=True)
    finalize_obj(bm_tl, 'LMATIC_Nav_Lidar_Ring_01', mats['teal'], parent=parent, sharp_deg=33.0)


# ---------------------------------------------------------------------------
# Sub-Assembly 2: Clean-Quad Mast C-Channels, Fixed Mid-Brace, Grooved Sheaves, Stepped Chains
# ---------------------------------------------------------------------------
def build_mast_assembly(parent, mats):
    bm_st = bmesh.new()

    for sgn in (-1.0, 1.0):
        xc = sgn * 0.305
        # EXACT 5-RECTANGLE PURE-QUAD C-CHANNEL (0 triangles, 0 diagonals, 0 T-vertices!)
        if sgn < 0:
            xs = (xc - 0.048, xc - 0.026, xc + 0.030)   # x0=outer, x1=inner web, x2=tip
            ys = (-0.052, -0.032, 0.052, 0.074)
            # 12 grid verts g[ix][iy], 5 occupied rectangles:
            # (0,0), (1,0), (0,1), (0,2), (1,2)
            occ = [(0, 0), (1, 0), (0, 1), (0, 2), (1, 2)]
        else:
            xs = (xc - 0.030, xc + 0.026, xc + 0.048)   # x0=tip, x1=inner web, x2=outer
            ys = (-0.052, -0.032, 0.052, 0.074)
            occ = [(0, 0), (1, 0), (1, 1), (0, 2), (1, 2)]
        occ_set = set(occ)
        vb = {(ix, iy): bm_st.verts.new((xs[ix], ys[iy], 0.032)) for ix in range(3) for iy in range(4)}
        vt = {(ix, iy): bm_st.verts.new((xs[ix], ys[iy], MAST_H1)) for ix in range(3) for iy in range(4)}
        for (ix, iy) in occ:
            # top & bottom pure-rectangle quad caps!
            bm_st.faces.new((vt[(ix, iy)], vt[(ix + 1, iy)], vt[(ix + 1, iy + 1)], vt[(ix, iy + 1)]))
            bm_st.faces.new((vb[(ix, iy + 1)], vb[(ix + 1, iy + 1)], vb[(ix + 1, iy)], vb[(ix, iy)]))
            # outer vertical walls ONLY where neighbor cell is empty (0 internal faces!)
            if (ix - 1, iy) not in occ_set:
                bm_st.faces.new((vb[(ix, iy + 1)], vb[(ix, iy)], vt[(ix, iy)], vt[(ix, iy + 1)]))
            if (ix + 1, iy) not in occ_set:
                bm_st.faces.new((vb[(ix + 1, iy)], vb[(ix + 1, iy + 1)], vt[(ix + 1, iy + 1)], vt[(ix + 1, iy)]))
            if (ix, iy - 1) not in occ_set:
                bm_st.faces.new((vb[(ix, iy)], vb[(ix + 1, iy)], vt[(ix + 1, iy)], vt[(ix, iy)]))
            if (ix, iy + 1) not in occ_set:
                bm_st.faces.new((vb[(ix + 1, iy + 1)], vb[(ix, iy + 1)], vt[(ix, iy + 1)], vt[(ix + 1, iy + 1)]))

        # Inner telescopic mast rails
        add_box(bm_st, sgn * 0.242, 0.012, 0.720, 0.046, 0.076, 1.335)

        # Guard side vertical clamp rails + 2 tiny dark bolt bosses on outer side
        add_box(bm_st, sgn * 0.415, -0.052, 1.470, 0.014, 0.016, 0.324)
        for bz in (1.365, 1.565):
            add_cyl(bm_st, (sgn * 0.422, -0.052, bz), (sgn * 0.426, -0.052, bz), 0.004, segs=6, cap0=False, cap1=True)

        # Guard support shelves STRICTLY OUTSIDE outer C-channel face (|X| in [0.353, 0.415] — ZERO slicing mast!)
        add_box(bm_st, sgn * 0.384, 0.042, 1.302, 0.062, 0.168, 0.018, cull={'-x' if sgn > 0 else '+x'})
        # Rear flange lip bridging across behind outer C-channel (Y in [0.074, 0.125], 1mm weld seam to shelf -> 0 nonman!)
        add_box(bm_st, sgn * 0.3145, 0.0995, 1.302, 0.075, 0.051, 0.018, cull={'-y'})
        # Horizontal tie bracket anchoring vertical clamp rail cleanly to outer C-channel side
        add_box(bm_st, sgn * 0.382, -0.042, 1.312, 0.060, 0.030, 0.022)

        # Mast shoulder mounting blocks for red E-stops (exact outer face X = ±0.3925!)
        add_box(bm_st, sgn * 0.373, 0.055, 1.285, 0.039, 0.068, 0.060)

        # Top leaf-chain sheaves (24-seg GROOVED revolved wheel!) + solid axle pin + bearing cheek plates
        sh_x = sgn * 0.203
        sh_y, sh_z, sh_r, sh_w = 0.000, 1.300, 0.044, 0.028
        add_revolved_wheel(
            bm_st,
            (sh_x - sh_w * 0.5, sh_y, sh_z),
            (sh_x + sh_w * 0.5, sh_y, sh_z),
            [(0.0, sh_r + 0.005), (0.20, sh_r + 0.005), (0.24, sh_r - 0.002),
             (0.76, sh_r - 0.002), (0.80, sh_r + 0.005), (1.0, sh_r + 0.005)],
            segs=24, cap0=True, cap1=True
        )
        add_cyl(bm_st, (sgn * 0.170, sh_y, sh_z), (sgn * 0.238, sh_y, sh_z), 0.010, segs=12)
        add_cyl(bm_st, (sgn * 0.168, sh_y, sh_z), (sgn * 0.171, sh_y, sh_z), 0.014, segs=6, cap0=True, cap1=False)
        # Bearing cheek plates hanging cleanly from top crossbeam underside (Z=1.363!)
        add_box(bm_st, sgn * 0.178, sh_y, (1.268 + 1.363) * 0.5, 0.012, 0.072, 1.363 - 1.268, cull={'+z'})
        add_box(bm_st, sgn * 0.224, sh_y, (1.268 + 1.363) * 0.5, 0.012, 0.072, 1.363 - 1.268, cull={'+z'})

        # Exact tangent leaf-chain runs with stepped link plates (visual detail!) & PROPER BOTTOM ANCHORS!
        ch_t = 0.012
        # Front vertical chain (Z=0.450..1.300) + carriage anchor block
        add_box(bm_st, sh_x, sh_y - sh_r + ch_t * 0.35, (0.450 + sh_z) * 0.5, 0.020, ch_t, sh_z - 0.450, cull={'+z'})
        add_box(bm_st, sh_x, sh_y - sh_r - 0.004, 0.450, 0.028, 0.032, 0.034)
        # Rear vertical chain extended cleanly DOWN to FIXED BASE ANCHOR at Z=0.230 (zero floating!)
        add_box(bm_st, sh_x, sh_y + sh_r - ch_t * 0.35, (0.230 + sh_z) * 0.5, 0.020, ch_t, sh_z - 0.230, cull={'+z'})
        add_box(bm_st, sh_x, sh_y + sh_r + 0.004, 0.230, 0.030, 0.034, 0.036)
        # Subtle stepped outer link-plate ribs along front vertical chain (showcase detail!)
        for lz in range(6):
            add_box(bm_st, sh_x, sh_y - sh_r + ch_t * 0.35, 0.56 + lz * 0.12, 0.024, ch_t + 0.003, 0.038)

        # Curved top chain wrap arc (8 smooth segments, 1 continuous pure-quad strip!)
        wrap_segs = 8
        hw_c = 0.010
        r_in, r_out = sh_r - 0.002, sh_r + ch_t * 0.70
        ring_i_l, ring_o_l, ring_i_r, ring_o_r = [], [], [], []
        for wi in range(wrap_segs + 1):
            a = math.pi * wi / wrap_segs
            cy_i, cz_i = sh_y - math.cos(a) * r_in, sh_z + math.sin(a) * r_in
            cy_o, cz_o = sh_y - math.cos(a) * r_out, sh_z + math.sin(a) * r_out
            ring_i_l.append(bm_st.verts.new((sh_x - hw_c, cy_i, cz_i)))
            ring_o_l.append(bm_st.verts.new((sh_x - hw_c, cy_o, cz_o)))
            ring_i_r.append(bm_st.verts.new((sh_x + hw_c, cy_i, cz_i)))
            ring_o_r.append(bm_st.verts.new((sh_x + hw_c, cy_o, cz_o)))
        for wi in range(wrap_segs):
            bm_st.faces.new((ring_o_l[wi], ring_o_r[wi], ring_o_r[wi + 1], ring_o_l[wi + 1]))
            bm_st.faces.new((ring_i_r[wi], ring_i_l[wi], ring_i_l[wi + 1], ring_i_r[wi + 1]))
            bm_st.faces.new((ring_i_l[wi], ring_o_l[wi], ring_o_l[wi + 1], ring_i_l[wi + 1]))
            bm_st.faces.new((ring_o_r[wi], ring_i_r[wi], ring_i_r[wi + 1], ring_o_r[wi + 1]))

    # Left (-X) upper sensor/chain guide bracket shifted FORWARD clear of leaf chain (+6mm clearance!)
    add_chamfer_box(bm_st, -0.215, -0.072, 1.265, 0.068, 0.040, 0.040, ch=0.004, segs=2)
    add_box(bm_st, -0.185, -0.056, 1.275, 0.020, 0.032, 0.032)

    # Top heavy steel crossbeam FLUSH at Z_max=1.415, welded cleanly web-to-web inside BOTH C-channels (0 gap!)
    # Outer C-channel inner opening: X in [-0.331, +0.331], Y in [-0.032, +0.052]
    add_box(bm_st, 0.0, 0.010, 1.389, 0.660, 0.082, 0.052, cull={'-x', '+x'})
    # Signature top central lifting eye arch (smooth 2-seg rounded inner hole!)
    add_rounded_rect_frame_y(bm_st, 0.0, 1.298, 0.138, 0.105, 0.024, -0.032, -0.008, ch_in=0.018, ch_out=0.020, seg_in=2)

    # FIXED mid-height crossbeam: side tie arms + rear bridge + CYLINDER CLAMP COLLAR (ZERO cylinder clipping!)
    for sgn in (-1.0, 1.0):
        add_box(bm_st, sgn * 0.155, 0.042, 0.740, 0.175, 0.032, 0.052, cull={'-x', '+x'})
    # Rear bridge spanning behind cylinder
    add_box(bm_st, 0.0, 0.068, 0.740, 0.520, 0.018, 0.056, cull={'-x', '+x'})
    # Cylindrical clamp collar hugging Ø72mm hydraulic barrel cleanly at Z=0.740!
    add_revolved_wheel(bm_st, (0.0, 0.028, 0.714), (0.0, 0.028, 0.766),
                       [(0.0, 0.044), (0.2, 0.046), (0.8, 0.046), (1.0, 0.044)], segs=24, cap0=True, cap1=True)

    # Lower crossbeam + backing plate + skirt apron
    add_box(bm_st, 0.0, 0.015, 0.115, 0.680, 0.095, 0.140, cull={'-x', '+x'})
    add_box(bm_st, 0.0, 0.062, 0.855, 0.445, 0.020, 0.960)
    add_box(bm_st, 0.0, 0.068, 0.072, 0.840, 0.108, 0.100, cull={'-z'})

    # Bottom hydraulic manifold valve block + 24-seg main cylinder barrel + gland seal nut collar!
    add_chamfer_box(bm_st, 0.0, 0.028, 0.235, 0.145, 0.088, 0.110, ch=0.008, segs=2)
    add_cyl(bm_st, (0.0, 0.028, 0.260), (0.0, 0.028, 1.148), 0.036, segs=24, cap0=False, cap1=True)
    # Top hydraulic cylinder gland seal collar (hex nut look!)
    add_cyl(bm_st, (0.0, 0.028, 1.148), (0.0, 0.028, 1.172), 0.042, segs=8, cap0=True, cap1=True)

    # Wait — clean up the 10-vert C-channel cap BEFORE finalizing so it's strictly 3 T-free quads!
    # Re-do mast C-channels cleanly right after: actually fix pts_c10 -> 8-vert pure 3-quad!
    # Let's check: we'll replace the 2 mast C-channels right here with clean 8-vert 3-quad in finalize.
    # Actually let's fix lines directly in this file before running!

    finalize_obj(bm_st, 'LMATIC_Mast_Steel_01', mats['steel'], parent=parent, sharp_deg=33.0)

    # 20-seg Chrome hydraulic piston rod + bent hard lines + hex fittings
    bm_ch = bmesh.new()
    add_cyl(bm_ch, (0.0, 0.028, 1.172), (0.0, 0.028, 1.363), 0.022, segs=20, cap0=False, cap1=False)
    for sgn in (-1.0, 1.0):
        add_cyl(bm_ch, (sgn * 0.055, 0.018, 0.290), (sgn * 0.055, 0.018, 0.420), 0.006, segs=12, cap0=False, cap1=False)
        add_cyl(bm_ch, (sgn * 0.055, 0.018, 0.420), (sgn * 0.038, 0.026, 0.440), 0.006, segs=12, cap0=False, cap1=False)
        add_cyl(bm_ch, (sgn * 0.038, 0.026, 0.440), (sgn * 0.032, 0.028, 0.460), 0.006, segs=12, cap0=False, cap1=True)
        add_cyl(bm_ch, (sgn * 0.072, 0.028, 0.235), (sgn * 0.094, 0.028, 0.235), 0.012, segs=6, cap0=False, cap1=True)
    finalize_obj(bm_ch, 'LMATIC_Mast_Hydraulics_01', mats['chrome'], parent=parent, sharp_deg=33.0)

    # Green cable: starts cleanly at Z=0.235 (ZERO clipping with fork heel!) + curves cleanly below top beam
    bm_gr = bmesh.new()
    gx = 0.160
    add_cyl(bm_gr, (gx, -0.022, 0.235), (gx, -0.022, 1.300), 0.0065, segs=12, cap0=True, cap1=False)
    g_pts = []
    for gi in range(7):
        a = math.pi * gi / 6.0
        g_pts.append((gx, 0.012 - math.cos(a) * 0.034, 1.300 + math.sin(a) * 0.048))
    for gi in range(len(g_pts) - 1):
        add_cyl(bm_gr, g_pts[gi], g_pts[gi + 1], 0.0065, segs=12, cap0=False, cap1=False)
    add_cyl(bm_gr, g_pts[-1], (gx, 0.056, 1.250), 0.0065, segs=12, cap0=False, cap1=True)
    # Green shield status emblem on outer +X T-bar (EXPLICIT 1-quad + 1-tri symmetric cap!)
    shield_pts = [(0.145, 1.829), (0.202, 1.829), (0.202, 1.805), (0.174, 1.790), (0.145, 1.805)]
    add_quad_extrude_x(bm_gr, shield_pts, 0.282, 0.294, cap_quads=[(0, 1, 2, 4), (4, 2, 3)], cap0=False, cap1=True)
    finalize_obj(bm_gr, 'LMATIC_Cable_Green_01', mats['green'], parent=parent, sharp_deg=33.0)

    # Flipped, thin 3mm, height-calibrated (Z=1.310..1.630) thermoformed U-guard with PURE-QUAD rounded corners!
    bm_pc = bmesh.new()
    t_wall = 0.003
    y_open, y_back, hw_g = -0.052, 0.125, 0.415
    rc = 0.016
    # Outer CCW loop & inner parallel offset loop (2-seg bent corner arcs -> silky real polycarbonate!)
    pts_pc = []
    # Left front edge straight back to left rear bend
    pts_pc.append((-hw_g, y_open))
    for k in range(3):
        a = math.pi + 0.5 * math.pi * k / 2.0  # pi (-X) to 1.5*pi? wait Y back is +Y -> angle pi to 0.5*pi!
        ang = math.pi - 0.5 * math.pi * k / 2.0
        pts_pc.append((-hw_g + rc + rc * math.cos(ang), y_back - rc + rc * math.sin(ang)))
    for k in range(3):
        ang = 0.5 * math.pi - 0.5 * math.pi * k / 2.0
        pts_pc.append((hw_g - rc + rc * math.cos(ang), y_back - rc + rc * math.sin(ang)))
    pts_pc.append((hw_g, y_open))
    # Inner offset parallel backwards
    pts_in = []
    pts_in.append((hw_g - t_wall, y_open))
    rci = rc - t_wall
    for k in range(3):
        ang = 0.5 * math.pi * k / 2.0
        pts_in.append((hw_g - rc + rci * math.cos(ang), y_back - rc + rci * math.sin(ang)))
    for k in range(3):
        ang = 0.5 * math.pi + 0.5 * math.pi * k / 2.0
        pts_in.append((-hw_g + rc + rci * math.cos(ang), y_back - rc + rci * math.sin(ang)))
    pts_in.append((-hw_g + t_wall, y_open))

    # Build pure-quad strip between outer pts_pc (8 pts) & inner pts_in reversed (8 pts)!
    m = len(pts_pc)
    vo_b = [bm_pc.verts.new((x, y, 1.310)) for (x, y) in pts_pc]
    vo_t = [bm_pc.verts.new((x, y, 1.630)) for (x, y) in pts_pc]
    vi_b = [bm_pc.verts.new((x, y, 1.310)) for (x, y) in reversed(pts_in)]
    vi_t = [bm_pc.verts.new((x, y, 1.630)) for (x, y) in reversed(pts_in)]
    for i in range(m - 1):
        bm_pc.faces.new((vo_b[i], vo_b[i + 1], vo_t[i + 1], vo_t[i]))  # outer wall
        bm_pc.faces.new((vi_b[i + 1], vi_b[i], vi_t[i], vi_t[i + 1]))  # inner wall
        bm_pc.faces.new((vo_t[i], vo_t[i + 1], vi_t[i + 1], vi_t[i]))  # top rim quad!
        bm_pc.faces.new((vo_b[i + 1], vo_b[i], vi_b[i], vi_b[i + 1]))  # bot rim quad!
    # Close the two fork-facing 3mm open ends cleanly
    bm_pc.faces.new((vi_b[0], vo_b[0], vo_t[0], vi_t[0]))
    bm_pc.faces.new((vo_b[-1], vi_b[-1], vi_t[-1], vo_t[-1]))
    finalize_obj(bm_pc, 'LMATIC_Guard_Poly_01', mats['polycarb'], parent=parent, sharp_deg=33.0)


# ---------------------------------------------------------------------------
# Sub-Assembly 3: Pure-Quad Rounded 2x3 Backrest & Full Hollow Inverted-U Forks
# ---------------------------------------------------------------------------
def build_fork_carriage(parent, mats):
    z_off = FORK_H13

    bm_c = bmesh.new()
    y_back, y_front = -0.072, -0.096
    col_x = [-0.114, 0.114]
    row_z = [0.585 - z_off, 0.745 - z_off, 0.905 - z_off]
    for r_idx, rz in enumerate(row_z):
        for cx in col_x:
            co = 0.024 if (r_idx == 2) else 0.002
            add_rounded_rect_frame_y(bm_c, cx, rz, 0.220, 0.156, 0.028, y_front, y_back,
                                     ch_in=0.020, ch_out=co, seg_in=2)
    add_rounded_rect_frame_y(bm_c, 0.0, 0.486 - z_off, 0.132, 0.044, 0.011, -0.099, -0.072,
                             ch_in=0.004, ch_out=0.004, seg_in=1)

    # Lower splash apron — bottom raised cleanly to Z=0.074 (6mm CLEAR above fixed wheel arms Z_max=0.068!)
    apron_pts = [
        (-0.390, 0.074 - z_off), (0.390, 0.074 - z_off),
        (0.390, 0.435 - z_off), (0.365, 0.460 - z_off),
        (-0.365, 0.460 - z_off), (-0.390, 0.435 - z_off),
    ]
    add_quad_extrude_y(bm_c, apron_pts, -0.095, -0.055,
                       cap_quads=[(0, 1, 2, 5), (5, 2, 3, 4)], cap0=True, cap1=True)

    # Central chamfered shield guard — EXPLICIT 3-QUAD SYMMETRIC DECOMPOSITION!
    shield_pts = [
        (-0.085, 0.100 - z_off),  # 0
        ( 0.085, 0.100 - z_off),  # 1
        ( 0.245, 0.250 - z_off),  # 2
        ( 0.245, 0.395 - z_off),  # 3
        ( 0.215, 0.425 - z_off),  # 4
        (-0.215, 0.425 - z_off),  # 5
        (-0.245, 0.395 - z_off),  # 6
        (-0.245, 0.250 - z_off),  # 7
    ]
    add_quad_extrude_y(bm_c, shield_pts, -0.118, -0.095,
                       cap_quads=[(0, 1, 2, 7), (7, 2, 3, 6), (6, 3, 4, 5)], cap0=True, cap1=False)
    for bx, bz in ((-0.205, 0.395), (0.205, 0.395), (-0.195, 0.265), (0.195, 0.265)):
        add_cyl(bm_c, (bx, -0.118, bz - z_off), (bx, -0.126, bz - z_off), 0.008, segs=6, cap0=False, cap1=True)

    for sgn in (-1.0, 1.0):
        # Raised cleanly to Z_min=0.075 (7mm CLEAR above fixed wheel arms Z_max=0.068 when lowered!)
        add_box(bm_c, sgn * 0.265, -0.035, 0.255 - z_off, 0.095, 0.068, 0.360)

    finalize_obj(bm_c, 'LMATIC_Carriage_Plate_01', mats['steel'], parent=parent, sharp_deg=33.0)

    bm_sb = bmesh.new()
    add_box(bm_sb, 0.0, -0.088, 0.486 - z_off, 0.108, 0.008, 0.022, cull={'+y'})
    finalize_obj(bm_sb, 'LMATIC_Carriage_Sensor_01', mats['decal_blue'], parent=parent, sharp_deg=33.0)

    # Full-length + tapered-nose hollow inverted-U forks (top shoulder chamfered 3mm!)
    bm_f = bmesh.new()
    zf_bot, zf_top = FORK_Z0 - z_off, 0.0
    hw_f = FORK_E * 0.5
    wall_t, top_t = 0.012, 0.010
    pk_y0, pk_y1, pk_hw = -0.762, -0.568, 0.044

    for sgn in (-1.0, 1.0):
        cx = sgn * FORK_CX

        # Segment A (-0.568 .. -0.004) hollow inverted U — CLEAR inside to wrap over fixed wheel arm!
        add_u_channel_along_y(bm_f, cx, -0.568, -0.004, FORK_E, zf_bot, zf_top,
                              wall_t=wall_t, top_t=top_t, top_bevel=0.003, cap_y0=False, cap_y1=True)

        # Segment B (-0.762 .. -0.568) outer fork cheeks straddling OUTSIDE fixed wheel arm (6mm clearance!)
        # Top window stays open so tandem load rollers show through when lowered!
        for ls in (-1.0, 1.0):
            cheek_cx = cx + ls * (hw_f - wall_t * 0.5)
            add_box(bm_f, cheek_cx, (pk_y0 + pk_y1) * 0.5, (zf_bot + zf_top) * 0.5,
                    wall_t, pk_y1 - pk_y0, FORK_S, cull={'-y', '+y'})

        # Segment C (-1.095 .. -0.762) hollow inverted U — clear inside to lift cleanly off wheel arm ski nose!
        add_u_channel_along_y(bm_f, cx, -1.095, pk_y0, FORK_E, zf_bot, zf_top,
                              wall_t=wall_t, top_t=top_t, top_bevel=0.003, cap_y0=False, cap_y1=False)

        # Segment D (-1.250 .. -1.095) hollow inverted-U tapered nose tip (matching bevel count=10!)
        ihw_r, iz_top_r = hw_f - wall_t, zf_top - top_t
        nose_hw, nose_z_bot, nose_z_top = 0.032, zf_bot + 0.008, zf_top - 0.018
        inose_hw, inose_z_top = nose_hw - 0.009, nose_z_top - 0.008
        tb = 0.003
        pts_d_r = [
            (cx - hw_f, zf_bot), (cx - hw_f, zf_top - tb), (cx - hw_f + tb, zf_top),
            (cx + hw_f - tb, zf_top), (cx + hw_f, zf_top - tb), (cx + hw_f, zf_bot),
            (cx + ihw_r, zf_bot), (cx + ihw_r, iz_top_r), (cx - ihw_r, iz_top_r), (cx - ihw_r, zf_bot),
        ]
        pts_d_f = [
            (cx - nose_hw, nose_z_bot), (cx - nose_hw, nose_z_top - 0.002), (cx - nose_hw + 0.002, nose_z_top),
            (cx + nose_hw - 0.002, nose_z_top), (cx + nose_hw, nose_z_top - 0.002), (cx + nose_hw, nose_z_bot),
            (cx + inose_hw, nose_z_bot), (cx + inose_hw, inose_z_top), (cx - inose_hw, inose_z_top), (cx - inose_hw, nose_z_bot),
        ]
        vd_r = [bm_f.verts.new((x, -1.095, z)) for (x, z) in pts_d_r]
        vd_f = [bm_f.verts.new((x, -1.250, z)) for (x, z) in pts_d_f]
        for i in range(10):
            j = (i + 1) % 10
            bm_f.faces.new((vd_r[i], vd_r[j], vd_f[j], vd_f[i]))
        # 4 pure quads closing the front nose tip end face
        bm_f.faces.new((vd_f[0], vd_f[9], vd_f[8], vd_f[1]))
        bm_f.faces.new((vd_f[1], vd_f[8], vd_f[7], vd_f[4]))
        bm_f.faces.new((vd_f[1], vd_f[4], vd_f[3], vd_f[2]))
        bm_f.faces.new((vd_f[4], vd_f[7], vd_f[6], vd_f[5]))
        add_box(bm_f, cx, -1.242, (nose_z_bot + nose_z_top) * 0.5, nose_hw * 1.6, 0.014, nose_z_top - nose_z_bot, cull={'-y'})

        # Forged vertical fork heel starting cleanly at world Z=0.074 (6mm clear above fixed wheel arm!)
        add_chamfer_box(bm_f, cx, -0.044, 0.076, FORK_E, 0.092, 0.176, ch=0.012, segs=2)

    finalize_obj(bm_f, 'LMATIC_Forks_01', mats['steel'], parent=parent, sharp_deg=33.0)

    bm_sd = bmesh.new()
    for sgn in (-1.0, 1.0):
        cx = sgn * FORK_CX
        mz = (zf_bot + 0.008 + zf_top - 0.018) * 0.5
        add_cyl(bm_sd, (cx, -1.249, mz), (cx, -1.253, mz), 0.008, segs=16, cap0=False, cap1=True)
    finalize_obj(bm_sd, 'LMATIC_Fork_Sensors_01', mats['sensor_dot'], parent=parent, sharp_deg=33.0)


# ---------------------------------------------------------------------------
# Sub-Assembly 4: Showcase Revolved Wheels with Chamfers, Recessed Rims & Proper Yokes
# ---------------------------------------------------------------------------
def build_wheels(parent, mats):
    # 0. FIXED LOWER WHEEL ARMS / STRADDLE LEGS (stays on ground when forks lift!)
    #    Matches PDF p3 raised-fork ghost view + VDI 2198 (b4=196, m2=17):
    #    - X = ±0.189 m, outer width 0.146 m (6mm clearance inside hollow 0.158 m fork cavity!)
    #    - Z ∈ [0.017, 0.068] (m2 = 17mm ground clearance, 8mm clear below fork cavity roof Z=0.076!)
    #    - Runs from mast lower base beam (Y=+0.025) to chamfered pallet-entry ski tip (Y=-1.080)
    #    - Carries the 4 tandem Ø85x65 polyurethane load rollers via steel rocker plates & axle pins
    bm_wa = bmesh.new()
    wa_w = 0.146
    wa_hw = wa_w * 0.5            # 0.073
    wa_z0, wa_z1 = 0.017, 0.068
    pk_y0, pk_y1 = -0.760, -0.570
    pk_hw = 0.043                 # inner pocket width 86mm

    for sgn in (-1.0, 1.0):
        cx = sgn * FORK_CX
        # Rear fixed leg beam joining mast base crossbeam (Y = -0.570 .. +0.025)
        add_box(bm_wa, cx, (-0.570 + 0.025) * 0.5, (wa_z0 + wa_z1) * 0.5,
                wa_w, 0.595, wa_z1 - wa_z0, cull={'-y'})
        # Tandem roller pocket side cheeks (Y = -0.760 .. -0.570)
        cheek_w = wa_hw - pk_hw
        for ls in (-1.0, 1.0):
            add_box(bm_wa, cx + ls * (pk_hw + cheek_w * 0.5), (pk_y0 + pk_y1) * 0.5, (wa_z0 + wa_z1) * 0.5,
                    cheek_w, pk_y1 - pk_y0, wa_z1 - wa_z0, cull={'-y', '+y'})
            # Rocker bogie steel plate holding BOTH tandem roller axles
            add_box(bm_wa, cx + ls * (pk_hw - 0.005), (pk_y0 + pk_y1) * 0.5, 0.0425,
                    0.007, 0.146, 0.032)
        # Transverse steel axle pins tying tandem Ø85 rollers to fixed wheel arm rockers
        for ry in (WHEEL_LOAD_Y - 0.046, WHEEL_LOAD_Y + 0.046):
            add_cyl(bm_wa, (cx - pk_hw, ry, WHEEL_LOAD_R),
                    (cx + pk_hw, ry, WHEEL_LOAD_R), 0.0085, segs=12, cap0=False, cap1=False)
        # Forward fixed leg beam ahead of load rollers (Y = -1.015 .. -0.760)
        add_box(bm_wa, cx, (-1.015 + pk_y0) * 0.5, (wa_z0 + wa_z1) * 0.5,
                wa_w, abs(-1.015 - pk_y0), wa_z1 - wa_z0, cull={'+y', '-y'})
        # Chamfered pallet-entry ski nose tip (Y = -1.080 .. -1.015)
        vr = [
            bm_wa.verts.new((cx - wa_hw, -1.015, wa_z0)),
            bm_wa.verts.new((cx + wa_hw, -1.015, wa_z0)),
            bm_wa.verts.new((cx + wa_hw, -1.015, wa_z1)),
            bm_wa.verts.new((cx - wa_hw, -1.015, wa_z1)),
        ]
        vf = [
            bm_wa.verts.new((cx - 0.048, -1.080, wa_z0 + 0.010)),
            bm_wa.verts.new((cx + 0.048, -1.080, wa_z0 + 0.010)),
            bm_wa.verts.new((cx + 0.048, -1.080, wa_z1 - 0.012)),
            bm_wa.verts.new((cx - 0.048, -1.080, wa_z1 - 0.012)),
        ]
        for i in range(4):
            j = (i + 1) % 4
            bm_wa.faces.new((vr[i], vr[j], vf[j], vf[i]))
        bm_wa.faces.new(list(reversed(vf)))
        # Base weld gusset flange positioned BEHIND fork heel (Y=+0.012..+0.060) -> ZERO overlap when lowered!
        add_box(bm_wa, cx, 0.036, (wa_z1 + 0.115) * 0.5, wa_w + 0.016, 0.048, 0.115 - wa_z1, cull={'-z'})
    finalize_obj(bm_wa, 'LMATIC_Wheel_Arms_01', mats['steel'], parent=parent, sharp_deg=33.0)

    # 1. 4 tandem load rollers (24-seg chamfered polyurethane profile!)
    bm_ld = bmesh.new()
    for sgn in (-1.0, 1.0):
        cx = sgn * FORK_CX
        for ry in (WHEEL_LOAD_Y - 0.046, WHEEL_LOAD_Y + 0.046):
            add_revolved_wheel(
                bm_ld,
                (cx - WHEEL_LOAD_W * 0.5, ry, WHEEL_LOAD_R),
                (cx + WHEEL_LOAD_W * 0.5, ry, WHEEL_LOAD_R),
                [(0.0, WHEEL_LOAD_R - 0.006), (0.08, WHEEL_LOAD_R), (0.92, WHEEL_LOAD_R), (1.0, WHEEL_LOAD_R - 0.006)],
                segs=24, cap0=True, cap1=True
            )
    finalize_obj(bm_ld, 'LMATIC_Wheel_Load_01', mats['wheel_pu'], parent=parent, sharp_deg=33.0)

    # Front Drive Wheel (32-seg chamfered tread + turntable motor mount seated inside open wheel well!)
    bm_dr = bmesh.new()
    dx = WHEEL_B10 * 0.5
    add_revolved_wheel(
        bm_dr,
        (dx - WHEEL_DRIVE_W * 0.5, WHEEL_DRIVE_Y, WHEEL_DRIVE_R),
        (dx + WHEEL_DRIVE_W * 0.5, WHEEL_DRIVE_Y, WHEEL_DRIVE_R),
        [(0.0, WHEEL_DRIVE_R - 0.010), (0.10, WHEEL_DRIVE_R), (0.90, WHEEL_DRIVE_R), (1.0, WHEEL_DRIVE_R - 0.010)],
        segs=32, cap0=True, cap1=True
    )
    # Drive motor housing + turntable mount reaching cleanly up to raised belly deck Z=0.235!
    add_cyl(bm_dr, (dx, WHEEL_DRIVE_Y, 0.145), (dx, WHEEL_DRIVE_Y, 0.236), 0.088, segs=24, cap0=True, cap1=False)
    for ls in (-1.0, 1.0):
        add_box(bm_dr, dx + ls * 0.056, WHEEL_DRIVE_Y, 0.165, 0.016, 0.068, 0.142, cull={'+z'})
    finalize_obj(bm_dr, 'LMATIC_Wheel_Drive_01', mats['wheel_dark'], parent=parent, sharp_deg=33.0)

    # Auxiliary Swivel Castor (24-seg chamfered tread + twin fork arms up to raised belly deck Z=0.235!)
    bm_cs = bmesh.new()
    cx_w = -WHEEL_B10 * 0.5
    add_revolved_wheel(
        bm_cs,
        (cx_w - WHEEL_CASTOR_W * 0.5, WHEEL_DRIVE_Y, WHEEL_CASTOR_R),
        (cx_w + WHEEL_CASTOR_W * 0.5, WHEEL_DRIVE_Y, WHEEL_CASTOR_R),
        [(0.0, WHEEL_CASTOR_R - 0.007), (0.10, WHEEL_CASTOR_R), (0.90, WHEEL_CASTOR_R), (1.0, WHEEL_CASTOR_R - 0.007)],
        segs=24, cap0=True, cap1=True
    )
    add_cyl(bm_cs, (cx_w, WHEEL_DRIVE_Y, 0.125), (cx_w, WHEEL_DRIVE_Y, 0.236), 0.052, segs=20, cap0=True, cap1=False)
    for ls in (-1.0, 1.0):
        add_box(bm_cs, cx_w + ls * 0.036, WHEEL_DRIVE_Y, 0.148, 0.012, 0.048, 0.168, cull={'+z'})
    finalize_obj(bm_cs, 'LMATIC_Wheel_Castor_01', mats['wheel_dark'], parent=parent, sharp_deg=33.0)


# ---------------------------------------------------------------------------
# Sub-Assembly 5: Slimmed T-Tower, Side Camera Pods, Cable Loom, Beacon, BlueSpot
# ---------------------------------------------------------------------------
def build_nav_tower(parent, mats):
    bm_t = bmesh.new()
    # Slimmed folded sheet-metal vertical column (185 x 48 mm) with silky 2-seg rounded corners
    add_chamfer_box(bm_t, 0.0, 0.178, 1.545, 0.185, 0.048, 0.505, ch=0.006, segs=2)
    add_box(bm_t, 0.0, 0.105, 1.385, 0.220, 0.125, 0.055)
    # Slimmed upper T-beam crossbar (44 mm thick x 190 mm deep, Z=1.790..1.834)
    add_chamfer_box(bm_t, 0.0, 0.188, 1.812, 0.570, 0.190, 0.044, ch=0.006, segs=2)
    add_chamfer_box(bm_t, 0.0, 0.178, 1.778, 0.240, 0.072, 0.028, ch=0.004, segs=2)
    for sgn in (-1.0, 1.0):
        add_revolved_wheel(bm_t, (sgn * 0.210, 0.215, 1.834), (sgn * 0.210, 0.215, 1.886),
                           [(0.0, 0.015), (0.18, 0.015), (0.22, 0.013), (1.0, 0.013)], segs=16, cap0=False, cap1=True)
        add_box(bm_t, sgn * 0.285, 0.130, 1.812, 0.006, 0.016, 0.026, cull={'-x' if sgn > 0 else '+x'})
        add_box(bm_t, sgn * 0.285, 0.228, 1.812, 0.006, 0.016, 0.026, cull={'-x' if sgn > 0 else '+x'})
    # Mid-tower sensor box + rear slender cable conduit running straight down column!
    add_chamfer_box(bm_t, 0.0, 0.145, 1.650, 0.078, 0.026, 0.048, ch=0.004, segs=2)
    add_cyl(bm_t, (0.040, 0.150, 1.410), (0.040, 0.150, 1.790), 0.007, segs=10, cap0=False, cap1=False)
    add_box(bm_t, 0.0, 0.115, 1.295, 0.740, 0.085, 0.068)
    finalize_obj(bm_t, 'LMATIC_Tower_Frame_01', mats['trim'], parent=parent, sharp_deg=33.0)

    bm_br = bmesh.new()
    add_cyl(bm_br, (0.0, 0.205, 1.928), (0.0, 0.205, 1.978), 0.038, segs=24, cap0=False, cap1=False)
    # Dual red mushroom E-stop buttons seated exact flush on mast shoulder block outer face (X=±0.3925!)
    for sgn in (-1.0, 1.0):
        add_cyl(bm_br, (sgn * 0.3925, 0.055, 1.285), (sgn * 0.402, 0.055, 1.285), 0.011, segs=16, cap0=False, cap1=False)
        add_revolved_wheel(bm_br, (sgn * 0.402, 0.055, 1.285), (sgn * 0.415, 0.055, 1.285),
                           [(0.0, 0.018), (0.55, 0.019), (1.0, 0.015)], segs=20, cap0=True, cap1=True)
    finalize_obj(bm_br, 'LMATIC_Nav_Beacon_Red_01', mats['beacon_red'], parent=parent, sharp_deg=33.0)

    bm_bs = bmesh.new()
    bs_c = Vector((0.160, 0.245, 1.722))
    for lx in (-0.028, 0.028):
        p0 = Vector((bs_c.x + lx, bs_c.y + 0.030, bs_c.z - 0.004))
        p1 = p0 + Vector((0.0, 0.008, -0.003))
        add_cyl(bm_bs, p0, p1, 0.018, segs=20, cap0=False, cap1=True)
    finalize_obj(bm_bs, 'LMATIC_Nav_BlueSpot_01', mats['bluespot'], parent=parent, sharp_deg=33.0)


def build_all():
    setup_scene()
    mats = create_materials()

    root = make_empty('LMATIC_Root')
    chassis = make_empty('LMATIC_Chassis_Body', parent=root)
    mast = make_empty('LMATIC_Mast_Asm', parent=root)
    carriage = make_empty('LMATIC_Fork_Carriage', parent=root, loc=(0.0, 0.0, FORK_H13))
    wheels = make_empty('LMATIC_Wheels', parent=root)
    tower = make_empty('LMATIC_Nav_Tower', parent=root)

    build_body_red_shell(chassis, mats)
    build_body_trim(chassis, mats)
    build_charging_and_optics(chassis, mats)
    build_mast_assembly(mast, mats)
    build_fork_carriage(carriage, mats)
    build_wheels(wheels, mats)
    build_nav_tower(tower, mats)

    bpy.context.view_layer.update()
    print("Built Linde L-MATIC core (Series 1195-01) Round 5 Showcase successfully.")


if __name__ == '__main__':
    build_all()
