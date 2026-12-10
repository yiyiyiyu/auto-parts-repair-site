# -*- coding: utf-8 -*-
"""换轮胎教学动画 —— 真实车辆模型版 (build3)"""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
sys.path.insert(0, "E:/auto/blender")
from lib_base import reset, M, MEM, K, vis, BL, FPS, FRAME_END, LIFT, \
    JACK_UP0, JACK_UP1, LOWER0, LOWER1, P1, P2, P3, P4, P5, P6, P7, box, cyl
from lib_geo import loft, spin_profile, bm_to_obj, lerp
import lib_geo

PI = math.pi
sc = reset()

# ============================================================ 导入车辆
bpy.ops.import_scene.gltf(filepath=f"{BL}/models/ferrari.glb")

CAR = bpy.data.objects.new('CAR_ROOT', None)
CAR.empty_display_size = 0.3
bpy.context.collection.objects.link(CAR)
bpy.data.objects['RootNode'].parent = CAR

FL = bpy.data.objects['wheel_fl']
W = FL.matrix_world.translation.copy()
R_W = 0.358
JX, JY = -0.66, 0.92
dg = bpy.context.evaluated_depsgraph_get()
_z = []
for _x in (-0.95, -0.85, -0.72, -0.60):
    for _y in (JY - 0.15, JY, JY + 0.15):
        _h, _l, _n, _i, _o, _m = sc.ray_cast(dg, Vector((_x, _y, 0.02)), Vector((0, 0, 1)))
        if _h:
            _z.append(_l.z)
UNDER_Z = 0.262
print("WHEEL", tuple(round(v, 3) for v in W), "UNDER_Z", UNDER_Z)

# ============================================================ 材质补充
FLOOR   = M('floor',   (0.560, 0.550, 0.532), rough=0.46)
DARK    = M('dark',    (0.005, 0.006, 0.008), rough=0.62)
RUBBER  = M('rubber',  (0.010, 0.010, 0.012), rough=0.88)
STEEL   = M('steel',   (0.300, 0.305, 0.318), rough=0.34, metal=1.0)
CHROME  = M('chrome',  (0.830, 0.840, 0.855), rough=0.065, metal=1.0)
CHROME2 = M('chrome2', (0.700, 0.710, 0.725), rough=0.14, metal=1.0)
JACKM   = M('jack',    (0.640, 0.060, 0.014), rough=0.28, metal=0.35)
BAR     = M('bar',     (0.075, 0.078, 0.085), rough=0.32, metal=0.85)
ACCENT  = M('accent',  (0.820, 0.100, 0.015), rough=0.26, metal=0.25)
DISC    = M('brakedisc', (0.300, 0.308, 0.320), rough=0.44, metal=0.85)
GLOW    = M('glow',    (0.900, 0.180, 0.040), rough=0.4, emis=(1.0, 0.28, 0.03), estr=4.0)

bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -0.002))
floor = bpy.context.object
floor.name = 'floor'
floor.data.materials.append(FLOOR)

# ============================================================ 拆分螺母
nm = bpy.data.objects['nuts.002']
bpy.ops.object.select_all(action='DESELECT')
nm.select_set(True)
bpy.context.view_layer.objects.active = nm
bpy.ops.mesh.separate(type='LOOSE')
nut_objs = [o for o in bpy.context.selected_objects]
print("NUT PARTS", len(nut_objs))

# 把碎片按角度聚成 5 颗螺母
frags = []
for o in nut_objs:
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    frags.append(o)

pts = [(o.matrix_world.translation.y, o.matrix_world.translation.z) for o in frags]
# 2D k-means (k=5)
k = 5
seeds = sorted(range(len(pts)), key=lambda i: math.atan2(pts[i][0], pts[i][1]))
cent = [(pts[seeds[int(j * len(pts) / k)]]) for j in range(k)]
lab = [0] * len(pts)
for _ in range(24):
    for i, (yy, zz) in enumerate(pts):
        best, bd = 0, 1e9
        for j, (cy, cz) in enumerate(cent):
            d = (yy - cy) ** 2 + (zz - cz) ** 2
            if d < bd:
                bd, best = d, j
        lab[i] = best
    for j in range(k):
        m = [i for i in range(len(pts)) if lab[i] == j]
        if m:
            cent[j] = (sum(pts[i][0] for i in m) / len(m), sum(pts[i][1] for i in m) / len(m))
groups = [[i for i in range(len(pts)) if lab[i] == j] for j in range(k)]
groups = [g for g in groups if g]
print("NUT GROUPS", [len(g) for g in groups])

NUTS = []
for g in groups:
    bpy.ops.object.select_all(action='DESELECT')
    for i in g:
        frags[i].select_set(True)
    bpy.context.view_layer.objects.active = frags[g[0]]
    bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    mw = o.matrix_world.copy()
    o.parent = CAR
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.matrix_world = mw
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.name = f'NUT_{len(NUTS)}'
    o.data.materials.clear()
    o.data.materials.append(CHROME)
    NUTS.append(o)

def nut_center(n):
    return n.matrix_world.translation

ysum = sum(nut_center(n).y for n in NUTS) / len(NUTS)
zsum = sum(nut_center(n).z for n in NUTS) / len(NUTS)
NUT_C = Vector((W.x - 0.093, ysum, zsum))
NUT_R = sum((Vector((0, nut_center(n).y - ysum, nut_center(n).z - zsum))).length
            for n in NUTS) / len(NUTS)
print("NUT_C", tuple(round(v, 3) for v in NUT_C), "R", round(NUT_R, 4))

# 按角度排序
def ang(n):
    d = nut_center(n) - NUT_C
    return math.atan2(d.y, d.z) % (2 * PI)
NUTS.sort(key=ang)

# 刹车盘从车轮里取出（拆下轮子时留在车上）
br = bpy.data.objects.get('brake.002')
if br:
    mw = br.matrix_world.copy()
    br.parent = CAR
    br.matrix_parent_inverse = Matrix.Identity(4)
    br.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    br.select_set(True)
    bpy.context.view_layer.objects.active = br
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    br.data.materials.clear()
    br.data.materials.append(DISC)

# 车轮旋转模式改欧拉，便于绕 X 轴滚动
FL.rotation_mode = 'XYZ'
FL.rotation_euler = (FL.rotation_euler.x, 0, 0)

# ============================================================ 备胎（复制）
bpy.ops.object.select_all(action='DESELECT')
FL.select_set(True)
for c in FL.children:
    c.select_set(True)
bpy.context.view_layer.objects.active = FL
bpy.ops.object.duplicate()
dup = bpy.context.selected_objects
SPARE = [o for o in dup if o.type == 'EMPTY'][0]
SPARE.name = 'SPARE'
for o in dup:
    if o == SPARE:
        continue
    o.parent = SPARE
SPARE.parent = CAR
SPARE.location = (-1.38, 3.62, 0.358)
SPARE.rotation_mode = 'XYZ'
SPARE.rotation_euler = (SPARE.rotation_euler.x, 0, 0)

# ============================================================ 剪式千斤顶
JACK = bpy.data.objects.new('JACK', None)
JACK.empty_display_size = 0.08
bpy.context.collection.objects.link(JACK)
JACK.location = (JX, JY, 0)

base = box('j_base', (0.135, 0.30, 0.016), (0, 0, 0.008), bv=0.004, mat=STEEL, parent=JACK)
for sy in (-0.055, 0.055):
    box(f'j_slot{sy}', (0.11, 0.05, 0.008), (0, sy, 0.020), mat=DARK, parent=JACK)

AL = 0.192          # 臂半长
TH0, TH1 = math.radians(27), math.radians(66)
def saddle_z(th):
    return 0.016 + 2 * AL * math.sin(th)
def pivot_z(th):
    return 0.016 + AL * math.sin(th)

ARMS = []
for sx in (-0.038, 0.038):
    for s in (1, -1):
        bpy.ops.mesh.primitive_cube_add(size=1)
        a = bpy.context.object
        a.name = f'j_arm{sx}_{s}'
        a.scale = (0.020, 0.030, 2 * AL)
        bpy.context.view_layer.objects.active = a
        bpy.ops.object.transform_apply(scale=True)
        a.data.materials.append(JACKM)
        a.parent = JACK
        a.modifiers.new('b', 'BEVEL').width = 0.006
        a.modifiers['b'].segments = 2
        bpy.ops.object.modifier_apply(modifier='b')
        a.location = (sx, 0, pivot_z(TH0))
        a.rotation_mode = 'XYZ'
        a.rotation_euler = (s * (PI / 2 - TH0), 0, 0)
        ARMS.append((a, s))

SADD = box('j_saddle', (0.095, 0.145, 0.018), (0, 0, saddle_z(TH0)), bv=0.006,
           mat=JACKM, parent=JACK)
box('j_saddle_groove', (0.030, 0.145, 0.014), (0, 0, saddle_z(TH0) + 0.012), mat=DARK, parent=JACK)

ROD = spin_profile('j_rod', [(0.0, -0.155), (0.008, -0.155), (0.008, 0.155), (0.0, 0.155)],
                   20, CHROME2, JACK, 40)
ROD.rotation_euler = (PI / 2, 0, 0)
ROD.location = (0, 0, 0.052)
HANDLE = []
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.165, 0.052))
h1 = bpy.context.object
h1.name = 'j_handle1'
h1.scale = (0.014, 0.014, 0.145)
bpy.context.view_layer.objects.active = h1
bpy.ops.object.transform_apply(scale=True)
h1.data.materials.append(DARK)
h1.parent = JACK
h1.rotation_euler = (0, PI / 2, 0)
HANDLE.append(h1)
h2 = box('j_handle2', (0.02, 0.02, 0.09), (0, 0.215, 0.052), mat=DARK, parent=JACK, rot=(0, PI / 2, 0))
HANDLE.append(h2)

# ============================================================ 十字扳手
WR = bpy.data.objects.new('WRENCH', None)
WR.empty_display_size = 0.05
bpy.context.collection.objects.link(WR)
WR.location = (NUT_C.x - 0.02, NUT_C.y, NUT_C.z)
ORI = bpy.data.objects.new('WR_ORI', None)
ORI.empty_display_size = 0.03
bpy.context.collection.objects.link(ORI)
ORI.parent = WR
ORI.rotation_euler = (0, 0, PI / 2)     # 让套筒朝 X 轴、扳手平面落在 YZ
WR_PARTS = []
WL = 0.215

def wr_tube(name, p1, p2, r, mat=STEEL):
    dd = Vector(p2) - Vector(p1)
    ln = dd.length
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=r, depth=ln)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = dd.to_track_quat('Z', 'Y')
    o.location = (Vector(p1) + Vector(p2)) / 2
    o.data.materials.append(mat)
    o.parent = ORI
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    WR_PARTS.append(o)

def wr_socket(name, pos, scl=1.0):
    o = spin_profile(name, [(0.0, -0.038), (0.019, -0.040), (0.024, -0.032),
                            (0.024, 0.032), (0.019, 0.040), (0.0, 0.040)],
                     26, CHROME, ORI, 40)
    o.location = pos
    o.scale = (scl, scl, scl)
    WR_PARTS.append(o)

# 套筒 + 加长杆 + 长杆（伸出翼子板外，否则会被车身挡住）
o0 = spin_profile('w_socket', [(0.0, -0.042), (0.020, -0.044), (0.026, -0.032),
                               (0.026, 0.036), (0.020, 0.044), (0.0, 0.044)],
                  28, CHROME, ORI, 40)
WR_PARTS.append(o0)
o1 = cyl('w_ext', 0.014, 0.095, (0, 0.048, 0), axis='Y', verts=18, bv=0.004,
         mat=CHROME2, parent=ORI)
WR_PARTS.append(o1)
o2 = box('w_head', (0.044, 0.050, 0.058), (0, 0.094, 0.024), bv=0.012, mat=CHROME2, parent=ORI)
WR_PARTS.append(o2)
o3 = box('w_bar', (0.036, 0.022, 0.285), (0, 0.112, 0.190), bv=0.008, mat=BAR, parent=ORI)
WR_PARTS.append(o3)
o4 = cyl('w_grip', 0.020, 0.110, (0, 0.112, 0.335), axis='Z', verts=20, bv=0.006,
         mat=ACCENT, parent=ORI)
WR_PARTS.append(o4)

# ============================================================ 工具盘
TRAY = bpy.data.objects.new('TRAY', None)
TRAY.empty_display_size = 0.1
bpy.context.collection.objects.link(TRAY)
TRAY.location = (-1.95, 2.42, 0)
spin_profile('tray_out', [(0.150, 0.0), (0.178, 0.005), (0.182, 0.040), (0.174, 0.042),
                          (0.170, 0.011), (0.150, 0.007)], 56, STEEL, TRAY, 45)
spin_profile('tray_in', [(0.0, 0.007), (0.152, 0.007), (0.152, 0.012), (0.0, 0.012)],
             56, DARK, TRAY, 45)

# ============================================================ 指示环
RINGS = []
for i, n in enumerate(NUTS):
    p = nut_center(n)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.031, minor_radius=0.0032,
                                     major_segments=28, minor_segments=8,
                                     location=(p.x - 0.022, p.y, p.z),
                                     rotation=(0, PI / 2, 0))
    r = bpy.context.object
    r.name = f'ring_{i}'
    r.data.materials.append(GLOW)
    r.parent = CAR
    bpy.ops.object.select_all(action='DESELECT')
    r.select_set(True)
    bpy.context.view_layer.objects.active = r
    bpy.ops.object.shade_smooth()
    RINGS.append(r)

# 轮毂法兰 + 螺栓（拆下轮胎后可见）
cyl('hub_flange', 0.074, 0.024, (NUT_C.x + 0.050, NUT_C.y, NUT_C.z), axis='X',
    verts=44, bv=0.004, mat=DISC, parent=CAR)
for _n in NUTS:
    _p = nut_center(_n)
    cyl(f'stud_{_n.name}', 0.0068, 0.060, (_p.x + 0.010, _p.y, _p.z), axis='X',
        verts=12, mat=CHROME2, parent=CAR)

box('caliper_fl', (0.075, 0.085, 0.130), (NUT_C.x + 0.030, NUT_C.y - 0.020, NUT_C.z + 0.135),
    bv=0.016, mat=ACCENT, parent=CAR)

# ============================================================ 灯光
def area(name, loc, target, size, energy, color=(1, 1, 1)):
    dl = bpy.data.lights.new(name, 'AREA')
    dl.size = size
    dl.energy = energy
    dl.color = color
    o = bpy.data.objects.new(name, dl)
    bpy.context.collection.objects.link(o)
    o.location = loc
    v = Vector(target) - Vector(loc)
    o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()
    return o

area('key',  (-4.2, 4.6, 4.6), (-0.6, 0.4, 0.5), 4.0, 340, (1.0, 0.97, 0.93))
area('fill', (4.4, 3.6, 2.6), (0.2, 0.2, 0.5), 5.5, 120, (0.86, 0.93, 1.0))
area('rim',  (-0.6, -5.4, 3.0), (0, 0, 0.6), 3.2, 300, (1.0, 0.99, 0.96))
area('top',  (0.2, 0.4, 6.2), (-0.2, 0.2, 0), 5.0, 130, (1, 1, 1))
area('strip', (-6.4, 3.2, 1.9), (-1.4, 1.6, 1.0), 2.6, 180, (0.93, 0.96, 1.0))

w = bpy.data.worlds.new('W')
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.66, 0.70, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.38
sc.world = w

# ============================================================ 相机
cam_d = bpy.data.cameras.new('CAM')
cam_d.lens = 50
cam_d.sensor_width = 36
cam_d.clip_start = 0.04
CAM = bpy.data.objects.new('CAM', cam_d)
bpy.context.collection.objects.link(CAM)
sc.camera = CAM

def pose(loc, target):
    CAM.location = loc
    v = Vector(target) - Vector(loc)
    CAM.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()

C = (NUT_C.x, NUT_C.y, NUT_C.z)
SHOTS = [
    (1,   72, (-8.20, 9.30, 3.00), (-0.10, 0.35, 0.56), (-7.62, 8.72, 2.86), (-0.10, 0.35, 0.56)),
    (73,  192, (-4.55, 3.55, 1.30), (-0.90, 1.14, 0.40), (-4.38, 3.42, 1.27), (-0.90, 1.14, 0.40)),
    (193, 300, (-6.85, 5.25, 1.48), (-1.05, 0.98, 0.40), (-6.45, 5.65, 1.68), (-1.05, 0.98, 0.48)),
    (301, 408, (-5.45, 4.55, 1.62), (-0.95, 1.30, 0.36), (-5.10, 4.25, 1.56), (-0.95, 1.30, 0.36)),
    (409, 516, (-5.75, 5.25, 1.68), (-1.00, 1.55, 0.34), (-5.35, 5.55, 1.62), (-1.00, 1.55, 0.34)),
    (517, 624, (-4.55, 3.55, 1.29), (-0.90, 1.14, 0.40), (-4.38, 3.42, 1.26), (-0.90, 1.14, 0.40)),
    (625, 672, (-8.20, 9.30, 2.96), (-0.10, 0.35, 0.56), (-7.66, 8.76, 2.84), (-0.10, 0.35, 0.56)),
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
JKEY_UP0 = 231
def carz(f):
    if f <= JKEY_UP0: return 0.0
    if f <= JACK_UP1:
        t = (f - JKEY_UP0) / (JACK_UP1 - JKEY_UP0)
        t = t * t * (3 - 2 * t)
        return LIFT * t
    if f <= LOWER0: return LIFT
    if f <= LOWER1:
        t = (f - LOWER0) / (LOWER1 - LOWER0)
        t = t * t * (3 - 2 * t)
        return LIFT * (1 - t)
    return 0.0

K(CAR, 'location', 1, (0, 0, 0))
for f in (JKEY_UP0, JACK_UP1, LOWER0, LOWER1):
    K(CAR, 'location', f, (0, 0, carz(f)))

def th_of(z):
    return math.asin(max(-1.0, min(1.0, (z - 0.016) / (2 * AL))))

def jkey(f, top):
    th = th_of(top)
    K(SADD, 'location', f, (0, 0, saddle_z(th)))
    for (a, s) in ARMS:
        K(a, 'location', f, (0, 0, pivot_z(th)))
        K(a, 'rotation_euler', f, s * (PI / 2 - th), idx=0)
    return th

jkey(1, saddle_z(TH0))
K(JACK, 'location', 1, (JX, JY + 0.66, 0))
K(JACK, 'location', 193, (JX, JY + 0.66, 0))
K(JACK, 'location', 213, (JX, JY, 0))
jkey(213, saddle_z(TH0))
jkey(JKEY_UP0, UNDER_Z)
jkey(JACK_UP1, UNDER_Z + LIFT)
jkey(LOWER0, UNDER_Z + LIFT)
jkey(LOWER1, UNDER_Z)
K(JACK, 'location', 612, (JX, JY, 0))
K(JACK, 'location', 624, (JX, JY + 0.66, 0))

# 手柄转动
for f, ang in ((213, 0.0), (JACK_UP1, -12.0), (LOWER0, -12.0), (LOWER1, -16.0)):
    K(h1, 'rotation_euler', f, ang, idx=1)

ORDER1 = [0, 2, 4, 1, 3]
ORDER2 = [1, 3, 0, 2, 4]
RING_WIN = {k: [] for k in range(5)}

for i, k in enumerate(ORDER1):
    b0 = P2[0] + i * 21
    p = nut_center(NUTS[k])
    K(WR, 'location', b0,      (p.x - 0.085, p.y, p.z))
    K(WR, 'location', b0 + 5,  (p.x - 0.010, p.y, p.z))
    K(WR, 'rotation_euler', b0 + 5, -0.55, idx=0)
    K(WR, 'rotation_euler', b0 + 16, 0.55, idx=0)
    K(WR, 'location', b0 + 19, (p.x - 0.085, p.y, p.z))
    K(NUTS[k], 'rotation_euler', b0 + 5, NUTS[k].rotation_euler.x, idx=0)
    K(NUTS[k], 'rotation_euler', b0 + 16, NUTS[k].rotation_euler.x + 1.10, idx=0)
    RING_WIN[k].append((b0 + 3, b0 + 19))

pl = nut_center(NUTS[ORDER1[-1]])
K(WR, 'location', 178, (pl.x - 0.085, pl.y, pl.z))
K(WR, 'location', 188, (NUT_C.x - 0.30, NUT_C.y + 0.10, NUT_C.z - 0.05))
for o in WR_PARTS:
    vis(o, 1, False)
    vis(o, 73, True)
    vis(o, 189, False)
    vis(o, 517, True)
    vis(o, 573, False)

for i, k in enumerate(ORDER1):
    s = 301 + i * 9
    n = NUTS[k]
    p = nut_center(n)
    r0 = n.rotation_euler.x
    K(n, 'location', s, (p.x, p.y, p.z))
    K(n, 'rotation_euler', s, r0, idx=0)
    K(n, 'location', s + 7, (p.x - 0.062, p.y, p.z))
    K(n, 'rotation_euler', s + 7, r0 + 12.0, idx=0)
    tp = (TRAY.location.x + 0.055 * math.sin(k * 1.7),
          TRAY.location.y + 0.055 * math.cos(k * 1.7), 0.070)
    K(n, 'location', s + 14, (p.x - 0.11, p.y + 0.10, p.z + 0.05), 'BEZIER')
    K(n, 'location', s + 27, (tp[0], tp[1], tp[2] - carz(s + 27)), 'BEZIER')

# 车轮拆下
K(FL, 'location', 353, FL.location.copy())
K(FL, 'location', 372, (W.x - 0.16, W.y, W.z))
K(FL, 'location', 386, (W.x - 0.30, W.y, W.z - LIFT + 0.0))
K(FL, 'rotation_euler', 353, FL.rotation_euler.x, idx=0)
K(FL, 'rotation_euler', 386, FL.rotation_euler.x, idx=0)
K(FL, 'location', 401, (W.x - 0.34, W.y - 0.85, 0.358 - LIFT))
K(FL, 'rotation_euler', 401, FL.rotation_euler.x + 0.85 / R_W, idx=0)
K(FL, 'location', 408, (W.x - 0.36, W.y - 1.34, 0.358 - LIFT))
K(FL, 'rotation_euler', 408, FL.rotation_euler.x + 1.34 / R_W, idx=0)

# 备胎推入
K(SPARE, 'location', 1, (-1.38, 3.62, 0.358))
K(SPARE, 'rotation_euler', 1, SPARE.rotation_euler.x, idx=0)
K(SPARE, 'location', 409, (-1.38, 3.62, 0.358 - LIFT))
K(SPARE, 'rotation_euler', 409, SPARE.rotation_euler.x, idx=0)
K(SPARE, 'location', 464, (-0.90, 1.30, 0.358 - LIFT))
K(SPARE, 'rotation_euler', 464, SPARE.rotation_euler.x - 1.65 / R_W, idx=0)
K(SPARE, 'location', 478, (W.x, W.y, 0.358))
K(SPARE, 'rotation_euler', 478, SPARE.rotation_euler.x - 1.65 / R_W - 0.4, idx=0)

for i, k in enumerate(ORDER1):
    s = 496 + i * 4
    n = NUTS[k]
    p = nut_center(n)
    K(n, 'location', s, (TRAY.location.x, TRAY.location.y, 0.070 - carz(s - 1)))
    K(n, 'location', s + 7, (p.x, p.y, p.z))
    K(n, 'rotation_euler', s + 7, n.rotation_euler.x, idx=0)
    K(n, 'rotation_euler', s + 14, n.rotation_euler.x - 9.0, idx=0)

for i, k in enumerate(ORDER2):
    b0 = 517 + i * 13
    p = nut_center(NUTS[k])
    K(WR, 'location', b0,      (p.x - 0.085, p.y, p.z))
    K(WR, 'location', b0 + 4,  (p.x - 0.010, p.y, p.z))
    K(WR, 'rotation_euler', b0 + 4, 0.55, idx=0)
    K(WR, 'rotation_euler', b0 + 11, -0.45, idx=0)
    K(NUTS[k], 'rotation_euler', b0 + 4, 1.10 + 12.0 - 9.0 - 9.0, idx=0)
    K(NUTS[k], 'rotation_euler', b0 + 11, 1.10 + 12.0 - 9.0 - 9.0 - 0.90, idx=0)
    K(WR, 'location', b0 + 12, (p.x - 0.085, p.y, p.z))
    RING_WIN[k].append((b0 + 3, b0 + 12))
K(WR, 'location', 572, (NUT_C.x - 0.35, NUT_C.y, NUT_C.z - 0.10))

for k in range(5):
    vis(RINGS[k], 1, False)
    for (a, b) in RING_WIN[k]:
        vis(RINGS[k], a, True)
        vis(RINGS[k], b, False)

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

def ui_obj(o):
    for c in o.users_collection:
        c.objects.unlink(o)
    UIC.objects.link(o)
    o.parent = CAM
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
    (P1, "更换轮胎", "停稳 · 拉手刹 · 挂挡 · 取出备胎与工具", "准备", True),
    (P2, "① 先松螺母", "轮子离地会空转、螺母就拧不动：先落地松半圈", "01 / 05", False),
    (P3, "② 顶起车身", "剪式千斤顶卡在底盘支点，轮胎离地约 3 cm", "02 / 05", False),
    (P4, "③ 拆下轮胎", "对角旋出螺母，双手扶住轮胎向外取下", "03 / 05", False),
    (P5, "④ 装回备胎", "轮毂孔对准螺栓，螺母先用手拧到底", "04 / 05", False),
    (P6, "⑤ 对角拧紧", "按星形顺序拧紧，降下千斤顶后再复检", "05 / 05", False),
    (P7, "更换完成", "备胎限速 80 km/h，行驶 50 km 后复检扭矩", "完成", True),
]

for idx, (rg, title, cap, counter, big) in enumerate(PHASES):
    t = txt(f'ui_t{idx}', title, 0.060 if big else 0.050, (-0.618, 0.240, D), C_TITLE)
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
sc.render.filepath = f'{BL}/frames3/f_'
sc.frame_start = 1
sc.frame_end = FRAME_END
sc.eevee.taa_render_samples = 48

bpy.ops.wm.save_as_mainfile(filepath=f'{BL}/tire_v3.blend')
print("BUILD3 OK objects:", len(bpy.data.objects))
