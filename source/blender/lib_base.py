# -*- coding: utf-8 -*-
"""
换轮胎三维教学动画 —— Blender 5.3 程序化建模 + 动画
输出: E:/auto/blender/tire_change.blend  以及预览静帧
"""
import bpy, math, os, sys
from mathutils import Vector

PI = math.pi
BL = "E:/auto/blender"
FPS = 24

# ------------------------------------------------------------------ 时间线
P1 = (1, 72)       # 开场全景
P2 = (73, 192)     # ① 松动螺母
P3 = (193, 300)    # ② 顶起车身
P4 = (301, 408)    # ③ 拆下轮胎
P5 = (409, 516)    # ④ 装回备胎
P6 = (517, 624)    # ⑤ 对角拧紧 + 落车
P7 = (625, 672)    # 收尾
FRAME_END = P7[1]

LIFT = 0.13                       # 顶起高度
JACK_IN, JACK_UP0, JACK_UP1 = 213, 213, 265
LOWER0, LOWER1 = 580, 608

def car_z(f):
    if f <= JACK_UP0: return 0.0
    if f <= JACK_UP1:
        t = (f - JACK_UP0) / (JACK_UP1 - JACK_UP0)
        t = t * t * (3 - 2 * t)
        return LIFT * t
    if f <= LOWER0: return LIFT
    if f <= LOWER1:
        t = (f - LOWER0) / (LOWER1 - LOWER0)
        t = t * t * (3 - 2 * t)
        return LIFT * (1 - t)
    return 0.0

# ------------------------------------------------------------------ 基础工具
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = FRAME_END
    sc.eevee.taa_render_samples = 32
    sc.eevee.use_raytracing = True
    sc.eevee.use_shadows = True
    try: sc.eevee.ray_tracing_method = 'SCREEN'
    except Exception: pass
    sc.render.use_motion_blur = False
    sc.render.filter_size = 1.3
    try:
        sc.view_settings.view_transform = 'AgX'
    except Exception: pass
    for lk in ('AgX - Medium High Contrast', 'Medium High Contrast', 'AgX - Punchy'):
        try:
            sc.view_settings.look = lk
            break
        except Exception:
            continue
    return sc

def sel(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o

def apply_tf(o, loc=False, rot=True, scale=True):
    sel(o)
    bpy.ops.object.transform_apply(location=loc, rotation=rot, scale=scale)

def smooth(o, angle=35.0):
    sel(o)
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    except Exception:
        bpy.ops.object.shade_smooth()

def bevel(o, width, seg=3, angle=40.0, harden=True):
    m = o.modifiers.new('bev', 'BEVEL')
    m.width = width
    m.segments = seg
    m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(angle)
    m.harden_normals = harden
    sel(o)
    bpy.ops.object.modifier_apply(modifier=m.name)

def setmat(o, m):
    if m is None: return
    o.data.materials.clear()
    o.data.materials.append(m)

def box(name, dim, loc=(0, 0, 0), rot=(0, 0, 0), bv=0.0, seg=3, mat=None,
        parent=None, sm=35.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.scale = dim
    apply_tf(o)
    if bv > 0: bevel(o, bv, seg)
    o.location = loc
    o.rotation_euler = rot
    setmat(o, mat)
    if sm: smooth(o, sm)
    if parent: o.parent = parent
    return o

def cyl(name, r, depth, loc=(0, 0, 0), axis='Z', verts=48, bv=0.0, mat=None,
        parent=None, base_origin=False, sm=35.0):
    rot = (0, 0, 0) if axis == 'Z' else ((PI / 2, 0, 0) if axis == 'Y' else (0, PI / 2, 0))
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth,
                                        location=(0, 0, 0), rotation=rot)
    o = bpy.context.object
    o.name = name
    apply_tf(o)
    if base_origin:
        for v in o.data.vertices:
            v.co.z += depth / 2.0
    if bv > 0: bevel(o, bv, 2)
    o.location = loc
    setmat(o, mat)
    if sm: smooth(o, sm)
    if parent: o.parent = parent
    return o

def torus(name, R, r, loc=(0, 0, 0), axis='Z', seg=48, mat=None, parent=None):
    rot = (0, 0, 0) if axis == 'Z' else (PI / 2, 0, 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r,
                                     major_segments=seg, minor_segments=8,
                                     location=(0, 0, 0), rotation=rot)
    o = bpy.context.object
    o.name = name
    apply_tf(o)
    o.location = loc
    setmat(o, mat)
    smooth(o, 60)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.1
    bpy.context.collection.objects.link(o)
    o.location = loc
    return o

def prism(name, xb, yb, zb, xt, yt, zt, bv=0.06, mat=None, parent=None):
    """上下两个矩形组成的梯形柱体"""
    verts = [(xb[0], yb[0], zb), (xb[1], yb[0], zb), (xb[1], yb[1], zb), (xb[0], yb[1], zb),
             (xt[0], yt[0], zt), (xt[1], yt[0], zt), (xt[1], yt[1], zt), (xt[0], yt[1], zt)]
    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if bv > 0: bevel(o, bv, 3)
    setmat(o, mat)
    smooth(o, 30)
    if parent: o.parent = parent
    return o

# ------------------------------------------------------------------ 材质
def M(name, color, rough=0.45, metal=0.0, emis=None, estr=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat
    if emis is not None:
        b.inputs['Emission Color'].default_value = (*emis, 1)
        b.inputs['Emission Strength'].default_value = estr
    return m

def MEM(name, color, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (*color, 1)
    em.inputs[1].default_value = strength
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m

# ------------------------------------------------------------------ 关键帧
def K(o, path, f, v, mode='BEZIER', idx=-1):
    if f < 1: return
    bpy.context.preferences.edit.keyframe_new_interpolation_type = mode
    if idx >= 0:
        getattr(o, path)[idx] = v
        o.keyframe_insert(path, index=idx, frame=f)
    else:
        setattr(o, path, v)
        o.keyframe_insert(path, frame=f)

def vis(o, f, visible, hide='render'):
    K(o, 'hide_render', f, not visible, 'CONSTANT')
    K(o, 'hide_viewport', f, not visible, 'CONSTANT')
