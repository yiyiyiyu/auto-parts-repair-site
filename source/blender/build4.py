# -*- coding: utf-8 -*-
"""更换雨刮片教学动画 (build4)"""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
sys.path.insert(0, "E:/auto/blender")
from lib_base import reset, M, MEM, K, vis, box, cyl, BL
from lib_geo import loft, spin_profile, bm_to_obj, lerp

PI = math.pi
sc = reset()

FPS = 24
P1, P2, P3, P4, P5 = (1, 72), (73, 192), (193, 312), (313, 432), (433, 504)
FRAME_END = P5[1]

# ============================================================ 材质
PAINT  = M('paint',  (0.020, 0.052, 0.070), rough=0.15, metal=0.55, coat=1.0)
GLASS  = M('glass',  (0.010, 0.013, 0.018), rough=0.06, metal=0.20)
DARK   = M('dark',   (0.006, 0.007, 0.009), rough=0.60)
PLAST  = M('plast',  (0.020, 0.022, 0.026), rough=0.34)
RUBBER = M('rubber', (0.009, 0.009, 0.011), rough=0.85)
STEEL  = M('steel',  (0.330, 0.335, 0.345), rough=0.30, metal=1.0)
CHROME = M('chrome', (0.780, 0.790, 0.805), rough=0.10, metal=1.0)
FLOOR  = M('floor',  (0.575, 0.565, 0.548), rough=0.46)
ACCENT = M('accent', (0.820, 0.100, 0.015), rough=0.26, metal=0.25)

# ============================================================ 玻璃曲面
GW = 1.85          # 半宽
GH = 0.92          # 高度
LEAN = 0.40        # 上沿后仰

def gy(x, z):
    return -0.165 * (x / 0.925) ** 2 + LEAN * (z / GH)

def glass_surface(name, mat, u0=-0.925, u1=0.925, z0=0.0, z1=GH, nu=26, nv=16, thick=0.007):
    bm = bmesh.new()
    grid = []
    for i in range(nu):
        x = lerp(u0, u1, i / (nu - 1.0))
        row = []
        for j in range(nv):
            z = lerp(z0, z1, j / (nv - 1.0))
            row.append(bm.verts.new((x, gy(x, z), z)))
        grid.append(row)
    for i in range(nu - 1):
        for j in range(nv - 1):
            try:
                bm.faces.new((grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]))
            except ValueError:
                pass
    bm.faces.ensure_lookup_table()
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=thick)
    return bm_to_obj(name, bm, mat, None, 60)

glass_surface('windshield', GLASS, -0.925, 0.925, 0.0, GH)

# 玻璃四周的黑色包边（风挡黑边）+ A 柱 + 车顶沿
def edge_beam(name, p1, p2, w, th, mat):
    d = Vector(p2) - Vector(p1)
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = name
    o.scale = (w, th, d.length)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(scale=True)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.location = (Vector(p1) + Vector(p2)) / 2
    o.data.materials.append(mat)
    return o

for xx in (-0.905, 0.905):
    edge_beam(f'frit_x{xx}', (xx, gy(xx, 0.0), 0.02), (xx, gy(xx, GH), GH - 0.02), 0.045, 0.012, PLAST)
edge_beam('frit_top', (-0.90, gy(0, GH) - 0.08, GH - 0.01), (0.90, gy(0, GH) - 0.08, GH - 0.01), 0.055, 0.012, PLAST)
edge_beam('pillar_a', (-0.955, gy(-0.90, 0.30) + 0.03, -0.02), (-0.92, gy(-0.88, GH) - 0.02, GH + 0.02),
          0.075, 0.05, PAINT)
edge_beam('roof_edge', (-0.92, gy(0, GH) - 0.10, GH), (0.92, gy(0, GH) - 0.10, GH), 0.075, 0.06, PAINT)

# 风挡下沿的黑色导水槽
cowl = box('cowl', (1.94, 0.135, 0.055), (0, -0.035, 0.012), bv=0.012, mat=PLAST)
# 引擎盖（车身色，提供上下文）
hood = box('hood', (2.10, 0.95, 0.045), (0, -0.52, -0.008), bv=0.05, mat=PAINT, sm=40)
# 地面
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.60))
fl = bpy.context.object
fl.name = 'floor'
fl.data.materials.append(FLOOR)

# ============================================================ 雨刮臂
PIV = Vector((-0.62, 0.0, 0.040))
PIV.y = gy(PIV.x, PIV.z) + 0.020
TIPX, TIPZ = 0.115, 0.205
TIP = Vector((TIPX, gy(TIPX, TIPZ), TIPZ))

ARM = bpy.data.objects.new('ARM', None)
ARM.empty_display_size = 0.05
bpy.context.collection.objects.link(ARM)
ARM.location = PIV

# 固定底座
cyl('arm_base', 0.026, 0.030, (0, 0, 0), axis='Z', verts=28, bv=0.006, mat=PLAST, parent=ARM)
cyl('arm_nut', 0.012, 0.016, (0, 0, 0.022), axis='Z', verts=16, mat=STEEL, parent=ARM)

SWING = bpy.data.objects.new('SWING', None)
SWING.empty_display_size = 0.03
bpy.context.collection.objects.link(SWING)
SWING.parent = ARM
SWING.location = (0, 0, 0.028)

local_tip = Vector((TIP.x - PIV.x, TIP.y - PIV.y, TIP.z - PIV.z - 0.028))
mid = local_tip * 0.55

def beam(name, p1, p2, w1, w2, th, mat, parent):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    verts = []
    for p, w in ((p1, w1), (p2, w2)):
        for sy in (-1, 1):
            for sz in (-1, 1):
                verts.append(bm.verts.new((p.x, p.y + sy * w / 2, p.z + sz * th / 2)))
    v = verts
    try:
        bm.faces.new((v[0], v[1], v[5], v[4]))
        bm.faces.new((v[2], v[3], v[7], v[6]))
        bm.faces.new((v[0], v[4], v[6], v[2]))
        bm.faces.new((v[1], v[3], v[7], v[5]))
        bm.faces.new((v[0], v[2], v[3], v[1]))
        bm.faces.new((v[4], v[5], v[7], v[6]))
    except ValueError:
        pass
    return bm_to_obj(name, bm, mat, parent, 32)

beam('arm_lo', (0, 0, 0.006), (mid.x, mid.y, mid.z), 0.030, 0.020, 0.014, PLAST, SWING)
beam('arm_hi', (mid.x, mid.y, mid.z), (local_tip.x - 0.030, local_tip.y, local_tip.z),
     0.020, 0.013, 0.011, PLAST, SWING)
# 铰接盖
cyl('arm_hinge', 0.011, 0.020, (mid.x, mid.y, mid.z), axis='X', verts=16, mat=PLAST, parent=SWING)

# J 形挂钩（臂末端）
HOOK = bpy.data.objects.new('HOOK', None)
HOOK.empty_display_size = 0.02
bpy.context.collection.objects.link(HOOK)
HOOK.parent = SWING
HOOK.location = (local_tip.x, local_tip.y, local_tip.z)

hook_r = 0.0095
pts = []
for i in range(13):
    a = math.radians(-20 + i * (200 / 12.0))
    pts.append((0.0, -0.016 + hook_r * math.cos(a), hook_r * math.sin(a)))
prev = None
for i in range(len(pts) - 1):
    p1, p2 = Vector(pts[i]), Vector(pts[i + 1])
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.0042, depth=d.length)
    o = bpy.context.object
    o.name = f'hook_seg{i}'
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.location = (p1 + p2) / 2
    o.data.materials.append(STEEL)
    o.parent = HOOK
# 钩末端的小卡舌
box('hook_tab', (0.006, 0.020, 0.004), (0, -0.030, -0.004), mat=STEEL, parent=HOOK)

# ============================================================ 雨刮片
BLADE_LEN = 0.60
BLADE = bpy.data.objects.new('BLADE', None)
BLADE.empty_display_size = 0.03
bpy.context.collection.objects.link(BLADE)
BLADE.parent = SWING
BLADE.location = (local_tip.x, local_tip.y, local_tip.z)

def blade_piece(name, xs, mat, dy, dz, zoff, parent, off_y=0.0):
    bm = bmesh.new()
    rings = []
    for x in xs:
        y = (gy(TIPX + x, TIPZ) - TIP.y) + off_y
        rings.append([(x, y - dy / 2, zoff - dz / 2), (x, y + dy / 2, zoff - dz / 2),
                      (x, y + dy / 2, zoff + dz / 2), (x, y - dy / 2, zoff + dz / 2)])
    return loft(name, rings, mat, parent, cap=True, angle=30)

xs = [-BLADE_LEN / 2 + BLADE_LEN * i / 16.0 for i in range(17)]
blade_piece('blade_rubber', xs, RUBBER, 0.011, 0.026, -0.014, BLADE)
blade_piece('blade_spine', xs, STEEL, 0.019, 0.008, 0.002, BLADE)
for i in range(5):
    x = -0.22 + i * 0.11
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    cl = bpy.context.object
    cl.name = f'claw{i}'
    cl.scale = (0.022, 0.026, 0.020)
    bpy.context.view_layer.objects.active = cl
    bpy.ops.object.transform_apply(scale=True)
    cl.location = (x, gy(TIPX + x, TIPZ) - TIP.y, -0.004)
    cl.data.materials.append(PLAST)
    cl.parent = BLADE

# 连接卡扣（卡在 J 钩上）
box('conn_body', (0.078, 0.026, 0.024), (0, 0.004, 0.010), bv=0.005, mat=PLAST, parent=BLADE)
box('conn_slot', (0.018, 0.030, 0.009), (-0.010, -0.002, 0.014), mat=DARK, parent=BLADE)
box('conn_tab', (0.014, 0.008, 0.006), (0.028, -0.010, 0.021), bv=0.002, mat=ACCENT, parent=BLADE)

BLADE_KIDS = [o for o in BLADE.children]

# ============================================================ 新雨刮片（右侧待装）
NEW = bpy.data.objects.new('NEWBLADE', None)
NEW.empty_display_size = 0.03
bpy.context.collection.objects.link(NEW)
NEW.parent = SWING
NEW.location = (local_tip.x + 0.40, local_tip.y, local_tip.z)

for o in BLADE_KIDS:
    n = o.copy()
    n.data = o.data.copy()
    bpy.context.collection.objects.link(n)
    n.parent = NEW
    n.location = o.location
    n.name = o.name + '_n'

# ============================================================ 灯光
def area(name, loc, target, size, energy, color=(1, 1, 1)):
    dl = bpy.data.lights.new(name, 'AREA')
    dl.shape = 'RECTANGLE'
    dl.size = size
    dl.energy = energy
    dl.color = color
    o = bpy.data.objects.new(name, dl)
    bpy.context.collection.objects.link(o)
    o.location = loc
    v = Vector(target) - Vector(loc)
    o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()
    return o

area('key',  (-2.6, -3.2, 3.4), (0, 0, 0.4), 3.4, 480, (1.0, 0.97, 0.93))
area('fill', (3.2, -2.4, 1.6), (0, 0, 0.4), 4.0, 180, (0.88, 0.94, 1.0))
area('rim',  (0.6, 3.2, 2.6), (0, 0, 0.4), 2.6, 420, (1.0, 0.99, 0.96))
area('strip', (-3.6, 0.6, 1.2), (0, -0.1, 0.35), 2.4, 260, (0.94, 0.96, 1.0))
area('glass_ref', (-0.4, -4.2, 2.6), (0, 0.2, 0.45), 3.6, 700, (0.96, 0.98, 1.0))

w = bpy.data.worlds.new('W')
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes['Background']
geo = nt.nodes.new('ShaderNodeNewGeometry')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.35
ramp.color_ramp.elements[0].color = (0.22, 0.24, 0.27, 1)
ramp.color_ramp.elements[1].position = 0.62
ramp.color_ramp.elements[1].color = (0.92, 0.95, 1.0, 1)
nt.links.new(geo.outputs['Incoming'], sep.inputs[0])
nt.links.new(sep.outputs['Z'], ramp.inputs[0])
nt.links.new(ramp.outputs['Color'], bg.inputs[0])
bg.inputs[1].default_value = 0.85
sc.world = w

# ============================================================ 相机
cam_d = bpy.data.cameras.new('CAM')
cam_d.lens = 50
cam_d.sensor_width = 36
cam_d.clip_start = 0.02
CAM = bpy.data.objects.new('CAM', cam_d)
bpy.context.collection.objects.link(CAM)
sc.camera = CAM

def pose(loc, target):
    CAM.location = loc
    v = Vector(target) - Vector(loc)
    CAM.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()

TIPW = (TIPX, TIP.y, TIPZ)
SHOTS = [
    (1,   72,  (-1.30, -1.85, 0.55), (0.00, 0.10, 0.24), (-1.20, -1.75, 0.52), (0.00, 0.10, 0.24)),
    (73,  192, (-1.02, -1.55, 0.50), (0.03, 0.05, 0.24), (-0.95, -1.48, 0.48), (0.03, 0.05, 0.24)),
    (193, 312, (-0.34, -0.72, 0.37), (0.12, -0.01, 0.25), (-0.33, -0.70, 0.36), (0.12, -0.01, 0.25)),
    (313, 432, (-0.35, -0.73, 0.365), (0.13, -0.01, 0.25), (-0.34, -0.71, 0.355), (0.13, -0.01, 0.25)),
    (433, 504, (-1.05, -1.58, 0.50), (0.02, 0.10, 0.23), (-0.98, -1.50, 0.48), (0.02, 0.10, 0.23)),
]

_pl, _pt = SHOTS[0][2], SHOTS[0][3]
for i, (f0, f1, l0, t0, l1, t1) in enumerate(SHOTS):
    if i > 0:
        pose(_pl, _pt)
        K(CAM, 'location', f0 - 1, _pl)
        K(CAM, 'rotation_euler', f0 - 1, CAM.rotation_euler.copy())
    pose(l0, t0)
    K(CAM, 'location', f0, l0)
    K(CAM, 'rotation_euler', f0, CAM.rotation_euler.copy())
    pose(l1, t1)
    K(CAM, 'location', f1, l1)
    K(CAM, 'rotation_euler', f1, CAM.rotation_euler.copy())
    _pl, _pt = l1, t1

# ============================================================ 动画
SWING.rotation_mode = 'XYZ'
BLADE.rotation_mode = 'XYZ'
NEW.rotation_mode = 'XYZ'

# 抬臂
K(SWING, 'rotation_euler', 1, 0.0, idx=0)
K(SWING, 'rotation_euler', 73, 0.0, idx=0)
K(SWING, 'rotation_euler', 110, 0.62, idx=0)
K(SWING, 'rotation_euler', 400, 0.62, idx=0)
K(SWING, 'rotation_euler', 440, 0.0, idx=0)
K(SWING, 'rotation_euler', 504, 0.0, idx=0)

# 旧片：按住卡扣后横向抽出
K(BLADE, 'location', 1, BLADE.location.copy())
K(BLADE, 'location', 300, BLADE.location.copy())
K(BLADE, 'location', 318, (BLADE.location.x + 0.014, BLADE.location.y, BLADE.location.z), 'BEZIER')
K(BLADE, 'location', 336, (BLADE.location.x + 0.135, BLADE.location.y + 0.01, BLADE.location.z - 0.01))
K(BLADE, 'location', 352, (BLADE.location.x + 0.20, BLADE.location.y + 0.09, BLADE.location.z - 0.16))
NEW_KIDS = [o for o in NEW.children]
for _o in BLADE_KIDS:
    vis(_o, 1, True)
    vis(_o, 356, False)

# 新片：从右侧推入并卡紧
TX, TY, TZ = local_tip.x, local_tip.y, local_tip.z
K(NEW, 'location', 1, (TX + 0.40, TY, TZ))
K(NEW, 'location', 330, (TX + 0.40, TY, TZ))
K(NEW, 'location', 352, (TX + 0.40, TY, TZ))
for _o in NEW_KIDS:
    vis(_o, 1, False)
    vis(_o, 356, True)
K(NEW, 'location', 396, (TX + 0.022, TY, TZ))
K(NEW, 'location', 404, (TX - 0.006, TY, TZ), 'BEZIER')
K(NEW, 'location', 410, (TX, TY, TZ))

# 试刮（放下后轻摆一下）
K(SWING, 'rotation_euler', 452, 0.0, idx=0)
K(SWING, 'rotation_euler', 470, 0.10, idx=0)
K(SWING, 'rotation_euler', 488, 0.0, idx=0)

# ============================================================ UI
def load_font(paths):
    for p in paths:
        try:
            return bpy.data.fonts.load(p)
        except Exception:
            continue
    return None

FCN = load_font(["C:/Windows/Fonts/simhei.ttf", "C:/Windows/Fonts/msyh.ttc"])
FEN = load_font(["C:/Windows/Fonts/bahnschrift.ttf", "C:/Windows/Fonts/seguisb.ttf"]) or FCN

UIC = bpy.data.collections.new('UI')
sc.collection.children.link(UIC)

UIROOT = bpy.data.objects.new('UIROOT', None)
UIROOT.empty_display_size = 0.02
sc.collection.objects.link(UIROOT)
UIROOT.parent = CAM
UIROOT.scale = (0.062, 0.062, 0.062)

def ui_obj(o):
    for c in o.users_collection:
        c.objects.unlink(o)
    UIC.objects.link(o)
    o.parent = UIROOT
    o.visible_shadow = False
    return o

def txt(name, body, size, loc, mat, align='LEFT', font=None, spacing=1.0):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.font = font or FCN
    cu.space_character = spacing
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    ui_obj(o)
    o.location = loc
    return o

D = -2.0
C_TITLE = MEM('ui_dark', (0.018, 0.020, 0.024), 1.0)
C_CAP   = MEM('ui_white', (1.0, 1.0, 1.0), 1.7)
C_MUTED = MEM('ui_muted', (0.38, 0.40, 0.43), 1.0)
C_ACC   = MEM('ui_acc', (0.96, 0.20, 0.05), 1.1)
C_BAND  = MEM('ui_band', (0.028, 0.031, 0.036), 1.0)
C_TOP   = MEM('ui_top', (0.955, 0.962, 0.968), 1.12)

ui_obj(box('ui_band', (1.62, 0.126, 0.004), loc=(0, -0.302, D - 0.010), mat=C_BAND, sm=0))
ui_obj(box('ui_top', (1.62, 0.114, 0.004), loc=(0, 0.258, D - 0.008), mat=C_TOP, sm=0))
ui_obj(box('ui_accent', (0.0070, 0.046, 0.004), loc=(-0.642, 0.258, D - 0.005), mat=C_ACC, sm=0))
txt('ui_brand', "AUTOLAB  汽配课堂", 0.024, (0.630, 0.248, D), C_MUTED, align='RIGHT')

PHASES = [
    (P1, "更换雨刮片", "熄火 · 抬起雨刮臂前先确认不会自动回位", "准备", True),
    (P2, "① 抬起雨刮臂", "垂直立起，让刮片离开玻璃，才能拆卡扣", "01 / 04", False),
    (P3, "② 拆下旧刮片", "按住卡扣上的释放舌片，沿臂横向抽出", "02 / 04", False),
    (P4, "③ 装上新刮片", "对准 J 形挂钩推入，听到「咔」一声才算到位", "03 / 04", False),
    (P5, "④ 放下试刮", "托着臂慢慢放回，别让它弹回砸裂玻璃", "04 / 04", False),
]

for idx, (rg, title, cap, counter, big) in enumerate(PHASES):
    t = txt(f'ui_t{idx}', title, 0.058 if big else 0.050, (-0.596, 0.240, D), C_TITLE)
    c = txt(f'ui_c{idx}', cap, 0.029 if big else 0.0265, (-0.606, -0.314, D), C_CAP)
    n = txt(f'ui_n{idx}', counter, 0.025, (0.630, -0.311, D), C_ACC, align='RIGHT',
            font=FEN if counter[0].isdigit() else FCN, spacing=1.15)
    for o in (t, c, n):
        vis(o, 1, False)
        vis(o, rg[0], True)
        if rg[1] < FRAME_END:
            vis(o, rg[1] + 1, False)

# ============================================================ 输出
sc.render.image_settings.media_type = 'IMAGE'
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.filepath = f'{BL}/frames4/f_'
sc.frame_start = 1
sc.frame_end = FRAME_END
sc.eevee.taa_render_samples = 40

bpy.ops.wm.save_as_mainfile(filepath=f'{BL}/wiper.blend')
print("BUILD4 OK frames", FRAME_END, "objects", len(bpy.data.objects))
