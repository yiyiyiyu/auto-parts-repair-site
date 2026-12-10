# -*- coding: utf-8 -*-
"""高精度几何构建：参数化车身曲面 / 真实轮胎剖面 / 轮毂 / 液压工具"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

PI = math.pi


# ---------------------------------------------------------------- 通用
def new_obj(name, me, mat=None, parent=None, angle=36.0):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if mat is not None:
        o.data.materials.append(mat)
    if parent is not None:
        o.parent = parent
    if angle:
        bpy.context.view_layer.objects.active = o
        for x in bpy.context.selected_objects:
            x.select_set(False)
        o.select_set(True)
        try:
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
        except Exception:
            pass
    return o


def bm_to_obj(name, bm, mat=None, parent=None, angle=36.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.update()
    return new_obj(name, me, mat, parent, angle)


def loft(name, rings, mat=None, parent=None, cap=True, angle=40.0):
    """rings: list of point-lists (same length, closed loop)"""
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for a, b in zip(vr[:-1], vr[1:]):
        for i in range(n):
            j = (i + 1) % n
            try:
                bm.faces.new((a[i], b[i], b[j], a[j]))
            except ValueError:
                pass
    if cap:
        try:
            bm.faces.new(tuple(vr[0]))
        except ValueError:
            pass
        try:
            bm.faces.new(tuple(vr[-1][::-1]))
        except ValueError:
            pass
    return bm_to_obj(name, bm, mat, parent, angle)


def spin_profile(name, prof, segs=64, mat=None, parent=None, angle=38.0):
    """profile: list of (r, y) in the wheel plane; spun around Y axis"""
    bm = bmesh.new()
    rings = []
    for s in range(segs):
        a = 2 * PI * s / segs
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((r * ca, y, r * sa)) for r, y in prof])
    m = len(prof)
    for s in range(segs):
        a, b = rings[s], rings[(s + 1) % segs]
        for i in range(m - 1):
            try:
                bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
            except ValueError:
                pass
    return bm_to_obj(name, bm, mat, parent, angle)


def lerp(a, b, t):
    return a + (b - a) * t


def sample_table(table, x):
    """table rows: (x, *params) sorted by x; linear interpolation"""
    if x <= table[0][0]:
        return table[0][1:]
    if x >= table[-1][0]:
        return table[-1][1:]
    for i in range(len(table) - 1):
        x0, x1 = table[i][0], table[i + 1][0]
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0)
            return tuple(lerp(a, b, t) for a, b in zip(table[i][1:], table[i + 1][1:]))
    return table[-1][1:]


# ---------------------------------------------------------------- 断面
def sec_ring(x, z0, z1, wb, wt, p=3.0, n=44):
    """superellipse cross-section in the YZ plane at position x"""
    zc, h = (z0 + z1) / 2.0, (z1 - z0) / 2.0
    out = []
    for i in range(n):
        t = 2 * PI * i / n
        c = math.sin(t)
        z = zc + h * c
        k = (z - z0) / (z1 - z0) if z1 > z0 else 0.0
        w = wb + (wt - wb) * max(0.0, min(1.0, k))
        s = math.cos(t)
        shape = max(0.0, 1.0 - abs(c) ** p) ** (1.0 / p)
        y = math.copysign(w * shape, s) if s != 0 else 0.0
        out.append((x, y, z))
    return out


def body_loft(name, table, mat, parent, xs):
    rings = []
    for x in xs:
        z0, z1, wb, wt, p = sample_table(table, x)
        rings.append(sec_ring(x, z0, z1, wb, wt, p))
    return loft(name, rings, mat, parent)


# ---------------------------------------------------------------- 车身
BODY_SEC = [
    (-2.05, 0.452, 0.782, 0.585, 0.560, 2.4),
    (-2.02, 0.438, 0.806, 0.672, 0.640, 2.6),
    (-1.92, 0.428, 0.832, 0.730, 0.698, 2.8),
    (-1.70, 0.422, 0.856, 0.756, 0.722, 3.0),
    (-1.30, 0.418, 0.880, 0.770, 0.738, 3.2),
    (-0.90, 0.416, 0.896, 0.778, 0.746, 3.4),
    (-0.30, 0.414, 0.904, 0.780, 0.748, 3.6),
    (0.40, 0.414, 0.906, 0.780, 0.748, 3.6),
    (1.00, 0.416, 0.900, 0.776, 0.742, 3.4),
    (1.45, 0.422, 0.890, 0.762, 0.726, 3.2),
    (1.82, 0.434, 0.872, 0.730, 0.692, 2.9),
    (2.05, 0.450, 0.846, 0.655, 0.612, 2.5),
]

CAB_SEC = [
    (-1.04, 0.780, 0.845, 0.655, 0.638, 4.0),
    (-0.92, 0.780, 1.000, 0.700, 0.664, 4.0),
    (-0.78, 0.780, 1.190, 0.714, 0.652, 4.2),
    (-0.58, 0.780, 1.340, 0.718, 0.634, 4.4),
    (-0.30, 0.780, 1.404, 0.719, 0.620, 4.6),
    (0.20, 0.780, 1.414, 0.719, 0.622, 4.6),
    (0.70, 0.780, 1.400, 0.716, 0.626, 4.6),
    (0.96, 0.780, 1.330, 0.708, 0.640, 4.4),
    (1.12, 0.780, 1.090, 0.694, 0.660, 4.2),
    (1.24, 0.780, 0.900, 0.668, 0.648, 4.0),
]

XS_BODY = [-2.05 + 4.10 * i / 46.0 for i in range(47)]
XS_CAB = [-1.04 + 2.28 * i / 26.0 for i in range(27)]


def arch_cut(body_obj, sx, sy, r=0.468, depth=0.54):
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=r, depth=depth,
                                        location=(sx, sy, 0.336),
                                        rotation=(PI / 2, 0, 0))
    cut = bpy.context.object
    m = body_obj.modifiers.new('cut', 'BOOLEAN')
    m.object = cut
    m.operation = 'DIFFERENCE'
    try:
        m.solver = 'EXACT'
    except Exception:
        pass
    bpy.context.view_layer.objects.active = body_obj
    for o in bpy.context.selected_objects:
        o.select_set(False)
    body_obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cut, do_unlink=True)


def quad_plate(name, pts, thick, mat, parent, angle=40):
    """pts: 4 corners in order; extruded along its normal by thick"""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    bm.faces.ensure_lookup_table()
    n = f.normal.copy()
    bmesh.ops.solidify(bm, geom=[f], thickness=thick)
    return bm_to_obj(name, bm, mat, parent, angle)


def strut(name, p1, p2, size, mat, parent, angle=40):
    """box beam from p1 to p2, size=(w,d) cross-section"""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    L = d.length
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0], size[1], L)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.location = (p1 + p2) / 2
    o.data.materials.append(mat)
    o.parent = parent
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    except Exception:
        pass
    return o


def ellipsoid(name, r, loc, mat, parent, sy=1.0, sz=1.0, segs=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=segs, ring_count=segs // 2,
                                         location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.scale = (1, sy, sz)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = loc
    o.data.materials.append(mat)
    o.parent = parent
    bpy.ops.object.shade_smooth()
    return o
