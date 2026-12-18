"""DrLi3d short: build a self-balancing robot. Blender (bpy) scene + animation.
Run: venv/bin/python -I scene.py [--test FRAME] [--save]"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
ASSETS = os.environ.get("ASSETS", os.path.join(os.path.dirname(HERE), "assets"))
FPS = int(os.environ.get("FPS", 30))
TIMING = json.load(open(os.environ["TIMING"])) if os.environ.get("TIMING") else None
END_T = (TIMING.get("END_T") or TIMING.get("end")) if TIMING else 47.0  # TIMING may be a spec.json
QUALITY = os.environ.get("QUALITY", "std")  # std 540x960/14spp ~7 s/f | plus 810x1440/20spp | hq 1080x1920/32spp+motion blur ~70 s/f
# DOF_MULT multiplies every shot's f-stop: higher = more of the robot in focus (V1 used 1.0 and looked soft)
DOF_MULT = float(os.environ.get("DOF_MULT", "1.0" if QUALITY == "std" else "2.0"))
RX, RY = {"hq": (1080, 1920), "plus": (810, 1440)}.get(QUALITY, (540, 960))

def F(t):  # seconds -> frame
    return int(round(t * FPS)) + 1

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start = 1
sc.frame_end = F(END_T)
rnd = random.Random(7)

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.5, metal=0.0, emit=None, estr=0.0, img=None, coat=0.0, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if img:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(TEX, img))
        t.extension = "EXTEND"
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if emit == "img":
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = estr
    elif emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    return m

def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

M = {
    "pcb_green": mat("perf", (1, 1, 1), 0.45, img="perf.png"),
    "esp_pcb": mat("esp_pcb", srgb("#1a3a8c"), 0.4, coat=0.3),
    "shield": mat("shield", (0.9, 0.9, 0.92), 0.5, 0.25, img="esp_label.png"),
    "driver": mat("driver", (1, 1, 1), 0.4, img="driver.png"),
    "mpu": mat("mpu", (1, 1, 1), 0.4, img="mpu.png"),
    "black": mat("blackplastic", (0.02, 0.02, 0.022), 0.45),
    "rubber": mat("rubber", (0.015, 0.015, 0.015), 0.85),
    "rim": mat("rim", srgb("#ff6a1a"), 0.35),
    "gold": mat("gold", (0.9, 0.65, 0.3), 0.25, 1.0),
    "steel": mat("steel", (0.75, 0.75, 0.77), 0.2, 1.0),
    "motor_can": mat("motorcan", (0.7, 0.71, 0.72), 0.3, 1.0),
    "chip": mat("chip", (0.03, 0.03, 0.035), 0.3),
    "battery": mat("battery", (1, 1, 1), 0.3, img="battery.png", coat=0.6),
    "wire_red": mat("wire_red", srgb("#d61f1f"), 0.35),
    "wire_blk": mat("wire_blk", (0.02, 0.02, 0.02), 0.35),
    "wire_yel": mat("wire_yel", srgb("#f2c418"), 0.35),
    "stick": mat("stick", srgb("#e3c79a"), 0.6),
    "led": mat("led", (0.2, 0.5, 1.0), 0.3, emit=(0.2, 0.5, 1.0), estr=8),
    "ble": mat("ble", (0.2, 0.55, 1.0), 0.3, emit=(0.25, 0.6, 1.0), estr=6),
    "wall": mat("wall", srgb("#3b4350"), 0.9),
    "floor": mat("floor", (0.05, 0.05, 0.06), 0.9),
    "monitor_body": mat("monitor_body", (0.02, 0.02, 0.025), 0.35),
    "screen_mon": mat("screen_mon", (0, 0, 0), 0.2, emit="img", estr=1.6, img="monitor.png"),
    "screen_lap": mat("screen_lap", (0, 0, 0), 0.2, emit="img", estr=1.4, img="laptop.png"),
    "mat": mat("cutmat", (1, 1, 1), 0.65, img="mat.png"),
    "solder": mat("solder", (0.78, 0.78, 0.8), 0.3, 1.0),
    "spool": mat("spool", srgb("#1d1d22"), 0.5),
    "cable": mat("cable", (0.015, 0.015, 0.018), 0.4),
    "redlbl": mat("redlbl", srgb("#e23b2e"), 0.5),
}

# procedural light pine/maple desk wood
def wood_mat():
    m = bpy.data.materials.new("wood")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 28.0, 1.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8
    nz.inputs["Distortion"].default_value = 2.5
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"; wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 2.0
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 4
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*srgb("#d9b98a"), 1)
    ramp.color_ramp.elements[1].color = (*srgb("#efd9b4"), 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "ADD"
    nt.links.new(wv.outputs["Fac"], mix.inputs[0])
    nt.links.new(nz.outputs["Fac"], mix.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.6
    nt.links.new(mix.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.15
    return m
M["wood"] = wood_mat()

# ---------------------------------------------------------------- geometry helpers
def link(o):
    if o.name not in sc.collection.objects:
        sc.collection.objects.link(o)
    return o

def box(name, size, loc, m, parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 3
    o.data.materials.append(m)
    if parent: o.parent = parent
    for p in o.data.polygons: p.use_smooth = False
    return o

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), parent=None, verts=32, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 3
        md.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    link(o); o.location = loc
    if parent: o.parent = parent
    return o

def uv_box_project(o):
    """Planar UV from front (-y) so image textures map on the face."""
    me = o.data
    if not me.uv_layers: me.uv_layers.new()
    uv = me.uv_layers.active.data
    xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = ((v.x - x0) / (x1 - x0 + 1e-9), (v.z - z0) / (z1 - z0 + 1e-9))

def uv_top_project(o):
    me = o.data
    if not me.uv_layers: me.uv_layers.new()
    uv = me.uv_layers.active.data
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = ((v.x - x0) / (x1 - x0 + 1e-9), (v.y - y0) / (y1 - y0 + 1e-9))

def wire(name, pts, m, parent=None, r=0.0011):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.bevel_depth = r; cu.bevel_resolution = 4
    cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); link(o)
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o

STYLE = os.environ.get('STYLE', 'teal')
def import_glb(path, target_width, loc, rotz, axis_w="y"):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    w = (mx - mn)["xyz".index(axis_w)]
    s = target_width / w
    root = empty(os.path.basename(os.path.dirname(path)) + "_root")
    c = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    for o in new:
        if o.parent is None:
            o.parent = root
            o.location -= c
    root.scale = (s, s, s)
    root.rotation_euler = (0, 0, rotz)
    root.location = loc
    return root, meshes


if STYLE == 'teal':
    # ---------------------------------------------------------------- environment
    box("desk", (1.8, 1.1, 0.04), (0, 0.15, -0.02), M["wood"], bevel=0.004)
    mat_o = box("cutmat", (0.6, 0.45, 0.002), (0, 0.0, 0.001), M["mat"])
    uv_top_project(mat_o)
    box("wall", (4, 0.05, 2.5), (0, 0.72, 0.6), M["wall"])
    box("floor", (6, 6, 0.01), (0, 0, -0.75), M["floor"])

    # monitor
    mon = empty("monitor", (0.02, 0.48, 0))
    box("mon_base", (0.22, 0.16, 0.012), (0, 0, 0.006), M["monitor_body"], mon, bevel=0.004)
    box("mon_neck", (0.04, 0.025, 0.16), (0, 0.03, 0.09), M["monitor_body"], mon, bevel=0.004)
    box("mon_body", (0.62, 0.03, 0.37), (0, 0.0, 0.32), M["monitor_body"], mon, bevel=0.006)
    scr = box("mon_screen", (0.6, 0.002, 0.338), (0, -0.0162, 0.325), M["screen_mon"], mon)
    uv_box_project(scr)

    # laptop from Sketchfab (CC-BY, godspeedx14) -> 34 cm wide, screen facing camera
    lap_root, lap_meshes = import_glb(os.path.join(ASSETS, "4e80289a455f403fabe181211b10b98e", "model.glb"),
                                      0.34, (0.40, 0.20, 0.0), math.radians(-90 - 22))
    for o in lap_meshes:
        for i, m in enumerate(o.data.materials):
            if m and m.name.startswith("material_13"):
                o.data.materials[i] = M["screen_lap"]
    lamp_root, _ = import_glb(os.path.join(ASSETS, "7377ec591df04445a1aae370017aaa13", "model.glb"),
                              0.40, (-0.52, 0.42, 0.0), math.radians(-150), axis_w="z")
    iron_root, _ = import_glb(os.path.join(ASSETS, "a3f97e628e6f49678bc44158767ee31a", "model.glb"),
                              0.19, (-0.36, -0.10, 0.012), 0, axis_w="z")
    iron_root.rotation_euler = (math.radians(90), 0, math.radians(35))

    # small props
    spool = cyl("spool", 0.03, 0.03, (-0.40, 0.12, 0.015), M["spool"], bevel=0.003)
    cyl("solder_wind", 0.022, 0.024, (-0.40, 0.12, 0.015), M["solder"])
    cab = wire("usb_cable", [(-0.85, 0.55, 0.004), (-0.55, 0.30, 0.004), (-0.42, 0.28, 0.004), (-0.30, 0.38, 0.004), (-0.18, 0.62, 0.004)], M["cable"], r=0.0025)
    for i, (x, y) in enumerate([(0.24, -0.16), (0.26, -0.13), (0.22, -0.12)]):
        b = cyl(f"res{i}", 0.0012, 0.007, (x, y, 0.0035), M["stick"], rot=(0, math.radians(90), math.radians(30 * i)))
        wire(f"resleg{i}a", [(x - 0.004, y, 0.0035), (x - 0.012, y + 0.002 * i, 0.0008)], M["steel"], r=0.0003)
        wire(f"resleg{i}b", [(x + 0.004, y, 0.0035), (x + 0.012, y - 0.002 * i, 0.0008)], M["steel"], r=0.0003)

else:
    BP_MAT = globals().get('BP_MAT_OVERRIDE', 'bp_robot.png')
    exec(open(os.path.join(HERE, 'env_b.py')).read())

# ---------------------------------------------------------------- the robot
AX = 0.022  # axle height
root = empty("Bot", (0, 0, AX))
body = empty("Body", (0, 0, 0), root)
WR = 0.022

def wheel(name, x):
    w = empty(name, (x, 0, 0), root)
    s = 1 if x > 0 else -1
    tire = cyl(name + "_tire", WR, 0.011, (0, 0, 0), M["rubber"], rot=(0, math.radians(90), 0), parent=w, verts=48, bevel=0.003)
    # tread bumps so spin is visible
    for k in range(18):
        a = 2 * math.pi * k / 18
        bb = box(f"{name}_tr{k}", (0.0105, 0.0022, 0.0016), (0, math.cos(a) * WR, math.sin(a) * WR), M["rubber"], w)
        bb.rotation_euler = (a, 0, 0)
    rim = cyl(name + "_rim", WR * 0.72, 0.0125, (0, 0, 0), M["rim"], rot=(0, math.radians(90), 0), parent=w, verts=40)
    for k in range(5):
        a = 2 * math.pi * k / 5
        h = box(f"{name}_hole{k}", (0.0135, 0.0035, 0.0035), (0, math.cos(a) * 0.0095, math.sin(a) * 0.0095), M["black"], w)
    cyl(name + "_hub", 0.004, 0.014, (0, 0, 0), M["black"], rot=(0, math.radians(90), 0), parent=w)
    return w

wheelL = wheel("WheelL", -0.047)
wheelR = wheel("WheelR", 0.047)

# chassis (inside Body). Body local origin = axle.
stick = box("deck_stick", (0.082, 0.02, 0.0025), (0, 0, 0.009), M["stick"], body, bevel=0.0009)
perf = box("perfboard", (0.062, 0.0016, 0.092), (0, 0.0, 0.0105 + 0.046), M["pcb_green"], body)
uv_box_project(perf)
box("perf_foot", (0.062, 0.012, 0.004), (0, 0, 0.012), M["stick"], body)

motors = empty("Motors", (0, 0, 0), body)
for s in (-1, 1):
    cyl(f"motor_can{s}", 0.0062, 0.016, (s * 0.017, 0, 0), M["motor_can"], rot=(0, math.radians(90), 0), parent=motors)
    box(f"gearbox{s}", (0.0095, 0.012, 0.010), (s * 0.0295, 0, 0), M["gold"], motors, bevel=0.0006)
    cyl(f"shaft{s}", 0.0015, 0.012, (s * 0.038, 0, 0), M["steel"], rot=(0, math.radians(90), 0), parent=motors)
    box(f"clamp{s}", (0.006, 0.015, 0.0025), (s * 0.017, 0, 0.0068), M["black"], motors)

esp = empty("ESP", (0, -0.0035, 0.085), body)
ep = box("esp_pcb", (0.028, 0.0016, 0.052), (0, 0, 0), M["esp_pcb"], esp)
sh = box("esp_shield", (0.018, 0.0022, 0.02), (0, -0.0019, 0.012), M["shield"], esp)
uv_box_project(sh)
box("esp_antenna", (0.018, 0.0012, 0.006), (0, -0.0012, 0.0245), M["esp_pcb"], esp)
box("esp_usb", (0.009, 0.0035, 0.004), (0, -0.0022, -0.024), M["steel"], esp, bevel=0.0008)
for s in (-1, 1):
    box(f"esp_hdr{s}", (0.0026, 0.0025, 0.046), (s * 0.0125, 0.0018, 0), M["black"], esp)
box("esp_chip", (0.006, 0.0012, 0.006), (0.004, -0.0012, -0.009), M["chip"], esp)
box("esp_btn", (0.004, 0.0018, 0.003), (-0.008, -0.0014, -0.02), M["steel"], esp)
cyl("esp_led", 0.0009, 0.0012, (0.008, -0.0012, -0.017), M["led"], rot=(math.radians(90), 0, 0), parent=esp)

drv = empty("Driver", (0, -0.0035, 0.033), body)
d1 = box("drv_pcb", (0.022, 0.0016, 0.020), (0, 0, 0), M["driver"], drv)
uv_box_project(d1)
box("drv_chip", (0.007, 0.0014, 0.005), (0, -0.0014, 0.0), M["chip"], drv)
for s in (-1, 1):
    box(f"drv_hdr{s}", (0.0025, 0.0025, 0.019), (s * 0.0095, 0.0018, 0), M["black"], drv)

bat = empty("Battery", (0, 0.0115, 0.064), body)
box("bat_holder", (0.044, 0.016, 0.068), (0, 0.0, 0), M["black"], bat, bevel=0.0015)
for s in (-1, 1):
    c = cyl(f"cell{s}", 0.0092, 0.064, (s * 0.0105, 0.0055, 0), M["battery"], parent=bat, verts=32)
    # UV wrap for cylinder label
    me = c.data
    if not me.uv_layers: me.uv_layers.new()
    uvl = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            a = (math.atan2(v.y, v.x) / (2 * math.pi)) % 1.0
            uvl[li].uv = (((v.z + 0.032) / 0.064), a)
    cyl(f"cap{s}", 0.004, 0.0015, (s * 0.0105, 0.0055, 0.0325), M["steel"], parent=bat)

mpu = empty("MPU", (0, 0.0, 0.114), body)  # sits above the ESP32 top edge so its name is not cut
m1 = box("mpu_pcb", (0.021, 0.016, 0.0016), (0, 0, 0.0), M["mpu"], mpu)
uv_top_project(m1)
box("mpu_chip", (0.004, 0.004, 0.0012), (0, 0.0048, 0.0014), M["chip"], mpu)  # at the back, clear of the printed name
box("mpu_hdr", (0.018, 0.0025, 0.006), (0, -0.0065, -0.004), M["black"], mpu)

# wires (in Body space) - grow in during "wire it up"
WIRES = [
    ("w_pwr", M["wire_red"], [(-0.012, 0.012, 0.031), (-0.03, -0.006, 0.03), (-0.008, -0.006, 0.044)], 0),
    ("w_gnd", M["wire_blk"], [(0.012, 0.012, 0.031), (0.03, -0.006, 0.03), (0.008, -0.006, 0.044)], 1),
    ("w_sig1", M["wire_yel"], [(-0.012, -0.006, 0.062), (-0.02, -0.008, 0.052), (-0.006, -0.006, 0.043)], 2),
    ("w_sig2", M["wire_yel"], [(0.012, -0.006, 0.062), (0.02, -0.008, 0.052), (0.006, -0.006, 0.043)], 2),
    ("w_mL", M["wire_red"], [(-0.011, -0.005, 0.026), (-0.02, -0.006, 0.012), (-0.017, -0.004, 0.005)], 3),
    ("w_mR", M["wire_blk"], [(0.011, -0.005, 0.026), (0.02, -0.006, 0.012), (0.017, -0.004, 0.005)], 3),
    ("w_mpu", M["wire_yel"], [(0.006, -0.005, 0.108), (0.016, -0.008, 0.112), (0.006, -0.006, 0.098)], 4),
]
wire_objs = {}
for n, m, pts, grp in WIRES:
    wire_objs[n] = (wire(n, pts, m, body, r=0.0009), grp)

# bluetooth rings
ble = []
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.01, minor_radius=0.0006, location=(0, -0.008, 0.112), rotation=(math.radians(90), 0, 0))
    t = bpy.context.object; t.name = f"ble{i}"; t.data.materials.append(M["ble"]); t.parent = body
    ble.append(t)

# ---------------------------------------------------------------- animation helpers
def kf(o, t, loc=None, rot=None, scale=None, interp=None):
    fr = F(t)
    if loc is not None:
        o.location = loc; o.keyframe_insert("location", frame=fr)
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=fr)
    if scale is not None:
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        o.keyframe_insert("scale", frame=fr)

VIS = {}
def vis(o, t_on=None, t_off=None):
    """Record visibility changes; applied at the end with constant keys."""
    for ob in [o] + list(o.children_recursive):
        if t_on is not None: VIS.setdefault(ob.name, []).append((t_on, False))
        if t_off is not None: VIS.setdefault(ob.name, []).append((t_off, True))

def apply_vis():
    for name, ev in VIS.items():
        ob = bpy.data.objects[name]
        ev.sort()
        start_hidden = not ev[0][1]  # first event is "show" -> hidden before it
        ob.hide_render = start_hidden; ob.keyframe_insert("hide_render", frame=0)
        for t, hidden in ev:
            ob.hide_render = hidden; ob.keyframe_insert("hide_render", frame=F(t))

def drop_in(o, t, final, height=0.08, dur=0.45):
    """Part falls from above, lands with a tiny bounce."""
    fx, fy, fz = final
    kf(o, t - 0.01, loc=(fx, fy, fz + height))
    kf(o, t + dur * 0.75, loc=(fx, fy, fz))
    kf(o, t + dur * 0.88, loc=(fx, fy, fz + height * 0.06))
    kf(o, t + dur, loc=(fx, fy, fz))

def explode_out(o, t, home, vec, dur=0.5):
    hx, hy, hz = home
    kf(o, t, loc=home)
    kf(o, t + dur, loc=(hx + vec[0], hy + vec[1], hz + vec[2]))

# ---------------------------------------------------------------- timeline (seconds from voice word timings)
T = dict(build=4.08, esp=6.16, brain=8.28, ble=9.92, motors=11.84, side=12.4, driver=15.36, speed=18.32,
         power=19.04, volt=20.24, wire=22.28, p=23.28, g=23.88, s=24.48, letgo=25.44, tips=26.8, crash=27.76,
         rewind=28.92, mpu=30.88, tilt=34.72, lean=36.84, drive=37.92, catch=39.0, watch=40.03,
         letgo2=40.88, wobble=41.44, stands=43.6, end=44.3)
if TIMING: T = TIMING["T"]

home = {o: tuple(o.location) for o in (esp, drv, bat, mpu, motors, wheelL, wheelR)}
BODY_DOWN = -0.0115  # body resting on mat while wheels are off (stick bottom on mat)

# Hook 0-4: fully built, balancing with micro-wobble and tiny drive.
HK = T["build"] / 4.08
for t, a, y in [(0, 2.0, 0), (0.6, -2.5, -0.004), (1.3, 1.8, 0.002), (2.0, -1.2, -0.002), (2.8, 0.8, 0.001), (3.6, -0.6, 0), (4.08, 0, 0)]:
    t = t * HK
    kf(body, t, rot=(math.radians(a), 0, 0))
    kf(root, t, loc=(0, y, AX))
for w in (wheelL, wheelR):
    for t, a in [(0, 0), (0.6, -0.3), (1.3, 0.15), (2.0, -0.15), (2.8, 0.05), (4.08, 0)]:
        kf(w, t * HK, rot=(a, 0, 0))

# "Let's build it": everything flies apart and the bare chassis drops to the mat.
tb = T["build"] + 0.15
explode_out(esp, tb, home[esp], (0, -0.05, 0.25))
explode_out(drv, tb, home[drv], (0.05, -0.08, 0.22))
explode_out(bat, tb, home[bat], (0, 0.15, 0.22))
explode_out(mpu, tb, home[mpu], (0, 0, 0.3))
explode_out(motors, tb, home[motors], (0, 0, 0))
explode_out(wheelL, tb, home[wheelL], (-0.22, 0, 0.08))
explode_out(wheelR, tb, home[wheelR], (0.22, 0, 0.08))
for o in (esp, drv, bat, mpu, wheelL, wheelR):
    vis(o, t_off=tb + 0.5)
vis(motors, t_off=tb + 0.35)
for n, (wo, g) in wire_objs.items():
    vis(wo, t_off=tb + 0.05)
kf(body, tb, loc=(0, 0, 0)); kf(body, tb + 0.45, loc=(0, 0, BODY_DOWN))

# ESP32 drops in
for o in (esp,):
    vis(o, t_on=T["esp"] - 0.2)
    kf(o, T["esp"] - 0.21, loc=(home[esp][0], home[esp][1], home[esp][2] + 0.12))
    drop_in(o, T["esp"] - 0.2, home[esp], height=0.12, dur=0.5)

# Bluetooth rings pulse 9.9 - 10.9
for i, r in enumerate(ble):
    t0 = T["ble"] - 0.3 + i * 0.28
    vis(r, t_on=t0, t_off=t0 + 0.75)
    kf(r, t0, scale=0.3); kf(r, t0 + 0.7, scale=3.2)

# Motors + wheels arrive from both sides, chassis rises onto wheels
tm = T["motors"] - 0.1
vis(motors, t_on=tm)
kf(motors, tm, loc=(0, 0, 0.0)); kf(motors, tm, scale=0.01); kf(motors, tm + 0.35, scale=1.0)
for w, s in ((wheelL, -1), (wheelR, 1)):
    vis(w, t_on=T["side"] - 0.1)
    kf(w, T["side"] - 0.1, loc=(s * 0.25, 0, 0.0), rot=(0, 0, 0))
    kf(w, T["side"] + 0.45, loc=home[w], rot=(-12.0, 0, 0))
kf(body, T["side"] + 0.3, loc=(0, 0, BODY_DOWN)); kf(body, T["side"] + 0.6, loc=(0, 0, 0))

# Driver drops in
vis(drv, t_on=T["driver"] - 0.25)
kf(drv, T["driver"] - 0.26, loc=(home[drv][0], home[drv][1], home[drv][2] + 0.1))
drop_in(drv, T["driver"] - 0.25, home[drv], height=0.1)

# wheels spin up on "speed" (body held so it doesn't drive away: robot on its stick)
for w in (wheelL, wheelR):
    kf(w, T["speed"] - 0.2, rot=(-12.0, 0, 0))
    kf(w, T["power"] + 0.2, rot=(-12.0 - 9 * math.pi, 0, 0))

# Battery pack slides in from behind
vis(bat, t_on=T["power"] + 0.2)
kf(bat, T["power"] + 0.2, loc=(0, 0.14, home[bat][2] + 0.05))
kf(bat, T["power"] + 0.75, loc=home[bat])

# Wires grow: group 0=power,1=ground,2=signal,3=motor leads,4=mpu
grp_t = {0: T["p"] - 0.15, 1: T["g"] - 0.15, 2: T["s"] - 0.15, 3: T["wire"], 4: T["mpu"] + 0.6}
for n, (wo, g) in wire_objs.items():
    t0 = grp_t[g]
    vis(wo, t_on=t0)
    cu = wo.data
    cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=F(t0))
    cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=F(t0 + 0.45))

# Let go -> tips over and crashes (forward, toward camera), rewind
kf(body, T["letgo"], rot=(0, 0, 0)); kf(root, T["letgo"], loc=(0, 0, AX))
kf(body, T["tips"] - 0.3, rot=(math.radians(6), 0, 0))
kf(body, T["crash"] - 0.05, rot=(math.radians(99), 0, 0))
kf(body, T["crash"] + 0.12, rot=(math.radians(88), 0, 0))
kf(body, T["crash"] + 0.3, rot=(math.radians(99), 0, 0))
kf(body, T["rewind"], rot=(math.radians(99), 0, 0))
kf(root, T["crash"] - 0.05, loc=(0, 0.018, AX)); kf(root, T["rewind"], loc=(0, 0.018, AX))
for w in (wheelL, wheelR):
    kf(w, T["letgo"], rot=(-12.0 - 9 * math.pi, 0, 0))
    kf(w, T["crash"], rot=(-12.0 - 9 * math.pi + 0.8, 0, 0))
    kf(w, T["rewind"], rot=(-12.0 - 9 * math.pi + 0.8, 0, 0))
    kf(w, T["rewind"] + 0.9, rot=(-12.0 - 9 * math.pi, 0, 0))
kf(body, T["rewind"] + 0.9, rot=(0, 0, 0)); kf(root, T["rewind"] + 0.9, loc=(0, 0, AX))

# MPU6050 drops on top
vis(mpu, t_on=T["mpu"] - 0.2)
kf(mpu, T["mpu"] - 0.21, loc=(home[mpu][0], home[mpu][1], home[mpu][2] + 0.1))
drop_in(mpu, T["mpu"] - 0.2, home[mpu], height=0.1)

# Feels every tilt: small balanced rocking
TR = T["tilt"] - 1.12
for t, a in [(0, 0), (0.6, 4), (1.2, -4), (1.8, 3), (2.4, -2.5), (3.0, 0)]:
    kf(body, TR + t, rot=(math.radians(a), 0, 0))
wbase = -12.0 - 9 * math.pi
for w in (wheelL, wheelR):
    for t, a in [(0, 0), (0.6, 0.12), (1.2, -0.12), (1.8, 0.08), (2.4, -0.06), (3.0, 0)]:
        kf(w, TR + t, rot=(wbase + a, 0, 0))

# Leaning forward -> drive wheels forward to catch it
kf(root, T["lean"] - 0.1, loc=(0, 0, AX))
kf(body, T["lean"] + 0.9, rot=(math.radians(14), 0, 0))
kf(root, T["drive"], loc=(0, 0, AX))
kf(body, T["drive"] + 0.2, rot=(math.radians(15), 0, 0))
kf(root, T["catch"] + 0.4, loc=(0, -0.045, AX))
kf(body, T["catch"] + 0.4, rot=(math.radians(-3), 0, 0))
kf(body, T["catch"] + 0.8, rot=(0, 0, 0)); kf(root, T["catch"] + 0.8, loc=(0, -0.045, AX))
for w in (wheelL, wheelR):
    kf(w, T["drive"], rot=(wbase, 0, 0))
    kf(w, T["catch"] + 0.4, rot=(wbase + 0.045 / WR, 0, 0))
    kf(w, T["catch"] + 0.8, rot=(wbase + 0.045 / WR, 0, 0))
wb2 = wbase + 0.045 / WR

# Watch: let go, wobble, stand
kf(root, T["watch"], loc=(0, -0.045, AX))
kf(body, T["watch"], rot=(0, 0, 0))
kf(body, T["letgo2"], rot=(math.radians(16), 0, 0))
L2 = T["letgo2"]
seq = [(L2 + 0.37, -10, -0.060), (L2 + 0.77, 7, -0.040), (L2 + 1.17, -4.5, -0.055), (L2 + 1.57, 2.5, -0.045), (L2 + 1.97, -1.2, -0.050), (L2 + 2.42, 0.4, -0.047), (L2 + 2.82, 0, -0.048)]
kf(root, T["letgo2"], loc=(0, -0.045, AX))
for w in (wheelL, wheelR):
    kf(w, T["letgo2"], rot=(wb2, 0, 0))
for t, a, y in seq:
    kf(body, t, rot=(math.radians(a), 0, 0))
    kf(root, t, loc=(0, y, AX))
    for w in (wheelL, wheelR):
        kf(w, t, rot=(wb2 + (-0.045 - y) / WR, 0, 0))

apply_vis()

# ---------------------------------------------------------------- camera
cam_d = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_d); link(cam)
sc.camera = cam
tgt = empty("CamTarget")
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
cam_d.sensor_width = 36
cam_d.dof.use_dof = True
cam_d.dof.focus_object = tgt
cam_d.dof.aperture_fstop = 4.0
cam_d.clip_start = 0.005

SHOTS = [  # (t_start, t_end, cam_from, cam_to, tgt_from, tgt_to, lens_from, lens_to, fstop)
    (0.0, T["build"] - 0.08, (0.10, -0.66, 0.36), (0.07, -0.44, 0.22), (0.0, 0.08, 0.12), (0.0, 0.0, 0.07), 32, 36, 5.6),
    (T["build"] - 0.08, T["esp"] - 0.86, (0.07, -0.44, 0.22), (0.16, -0.30, 0.20), (0.0, 0.0, 0.07), (0.0, 0.0, 0.05), 36, 36, 5.6),
    (T["esp"] - 0.86, T["motors"] - 0.99, (0.09, -0.24, 0.17), (0.05, -0.18, 0.14), (0.0, 0.0, 0.065), (0.0, 0.0, 0.07), 50, 50, 4.5),
    (T["motors"] - 0.99, T["driver"] - 1.51, (-0.22, -0.26, 0.13), (-0.14, -0.28, 0.11), (0.0, 0.0, 0.04), (0.0, 0.0, 0.05), 40, 40, 4.5),
    (T["driver"] - 1.51, T["power"] - 0.04, (0.11, -0.19, 0.08), (0.07, -0.17, 0.07), (0.0, 0.0, 0.04), (0.0, 0.0, 0.045), 50, 50, 4.0),
    (T["power"] - 0.04, T["wire"] - 0.03, (0.20, 0.26, 0.17), (0.13, 0.27, 0.15), (0.0, 0.0, 0.065), (0.0, 0.0, 0.07), 40, 40, 4.5),
    (T["wire"] - 0.03, T["letgo"] - 0.39, (-0.13, -0.25, 0.21), (-0.09, -0.22, 0.18), (0.0, 0.0, 0.065), (0.0, 0.0, 0.06), 40, 40, 4.5),
    (T["letgo"] - 0.39, T["rewind"] + 1.03, (0.44, -0.34, 0.17), (0.38, -0.30, 0.15), (0.0, -0.02, 0.05), (0.0, -0.02, 0.05), 38, 40, 5.6),
    (T["rewind"] + 1.03, T["tilt"] - 1.07, (0.08, -0.14, 0.23), (0.06, -0.12, 0.20), (0.0, 0.0, 0.11), (0.0, 0.0, 0.11), 45, 45, 4.0),
    (T["tilt"] - 1.07, T["lean"] + 0.01, (0.0, -0.31, 0.11), (0.03, -0.27, 0.10), (0.0, 0.0, 0.07), (0.0, 0.0, 0.07), 45, 45, 4.5),
    (T["lean"] + 0.01, T["watch"] - 0.03, (0.33, -0.08, 0.09), (0.31, -0.15, 0.08), (0.0, -0.01, 0.05), (0.0, -0.045, 0.05), 38, 38, 5.0),
    (T["watch"] - 0.03, T["end"], (0.13, -0.58, 0.27), (0.08, -0.46, 0.20), (0.0, -0.03, 0.09), (0.0, -0.045, 0.07), 34, 36, 5.6),
    (T["end"], END_T, (0.08, -0.46, 0.20), (0.22, -1.05, 0.78), (0.0, -0.045, 0.07), (0.0, 0.15, 0.10), 36, 30, 8.0),
]
for i, (t0, t1, c0, c1, g0, g1, l0, l1, fs) in enumerate(SHOTS):
    f0, f1 = F(t0), F(t1) - 1
    for fr, c, g, l in ((f0, c0, g0, l0), (f1, c1, g1, l1)):
        cam.location = c; cam.keyframe_insert("location", frame=fr)
        tgt.location = g; tgt.keyframe_insert("location", frame=fr)
        cam_d.lens = l; cam_d.keyframe_insert("lens", frame=fr)
        cam_d.dof.aperture_fstop = fs * DOF_MULT; cam_d.dof.keyframe_insert("aperture_fstop", frame=fr)

# smooth ease within shots; cuts are 1 frame apart so they read as hard cuts
for idb in (cam, tgt, cam_d):
    ad = idb.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves if hasattr(ad.action, "fcurves") else []:
            for k in fc.keyframe_points: k.interpolation = "BEZIER"

# handheld micro shake + crash shake via noise modifier on the camera rotation is awkward with track-to,
# so shake the target instead.
def add_noise(obj, path, strength, scale, start=None, end=None):
    ad = obj.animation_data
    fcs = []
    try:
        fcs = [fc for fc in ad.action.fcurves if fc.data_path == path]
    except Exception:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        fcs = [fc for fc in cb.fcurves if fc.data_path == path]
    for fc in fcs:
        n = fc.modifiers.new("NOISE"); n.strength = strength; n.scale = scale; n.phase = rnd.random() * 100
        if start is not None:
            n.use_restricted_range = True; n.frame_start = start; n.frame_end = end
            n.blend_in = 2; n.blend_out = 6
    return fcs
add_noise(tgt, "location", 0.0016, 40)
add_noise(tgt, "location", 0.012, 2.5, F(T["crash"] - 0.05), F(T["crash"] + 0.45))

if STYLE == 'teal':
    # ---------------------------------------------------------------- lights & world
    def area(name, loc, rot, size, energy, color=(1, 1, 1)):
        l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = energy; l.color = color
        o = bpy.data.objects.new(name, l); link(o); o.location = loc; o.rotation_euler = rot
        return o
    area("key", (-0.5, -0.6, 0.9), (math.radians(45), 0, math.radians(-38)), 0.9, 40, (1.0, 0.95, 0.88))
    area("fill", (0.7, -0.4, 0.5), (math.radians(60), 0, math.radians(55)), 1.0, 45, (0.85, 0.9, 1.0))
    area("rim", (0.1, 0.6, 0.6), (math.radians(-55), 0, math.radians(180)), 0.8, 25, (1.0, 0.9, 0.8))
    area("top", (0, 0, 1.2), (0, 0, 0), 1.2, 15)
    w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.36, 0.42, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.25


# ---------------------------------------------------------------- render settings
r = sc.render
r.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = {"hq": 32, "plus": 20}.get(QUALITY, 14)
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = {"hq": 0.015, "plus": 0.02}.get(QUALITY, 0.03)
r0 = sc.render
r0.use_motion_blur = QUALITY in ("hq", "plus"); r0.motion_blur_shutter = 0.35
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 5
sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.cycles.use_auto_tile = False
r.resolution_x, r.resolution_y = RX, RY
r.resolution_percentage = 100
r.film_transparent = False
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = 0.0
r.image_settings.file_format = "JPEG"
r.image_settings.quality = 94
r.use_persistent_data = True
r.filepath = os.path.join(os.environ.get("OUTDIR", os.path.join(HERE, "frames")), "f_")

# export timing for the 2D overlay/audio stage
json.dump({"T": T, "fps": FPS, "end": END_T, "shots": [s[:2] for s in SHOTS]}, open(os.path.join(HERE, "timeline.json"), "w"))

args = sys.argv
if "--test" in args:
    for a in args[args.index("--test") + 1].split(","):
        sc.frame_set(F(float(a)))
        r.filepath = os.path.join(HERE, os.environ.get("TESTDIR", "test"), f"t_{a}.jpg")
        bpy.ops.render.render(write_still=True)
if "--anchors" in args:
    # Screen position (0..1, y down) of each part for every frame -> anchors.json; compose.py pins callout labels to them.
    from bpy_extras.object_utils import world_to_camera_view
    def center(name):
        o = bpy.data.objects[name]
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        return sum(cs, Vector()) / 8
    parts = {"esp": "esp_shield", "driver": "drv_pcb", "battery": "bat_holder", "mpu": "mpu_pcb", "wheel": "WheelR"}
    parts = {k: v for k, v in parts.items() if v in bpy.data.objects}
    out = {"fps": FPS, "frames": {}}
    for fr in range(sc.frame_start, F(END_T) + 1):
        sc.frame_set(fr)
        row = {}
        for k, n in parts.items():
            p = world_to_camera_view(sc, cam, center(n))
            row[k] = [round(p.x, 4), round(1 - p.y, 4), int(p.z > 0)]
        out["frames"][fr] = row
    json.dump(out, open(os.environ.get("ANCHORS", os.path.join(HERE, "anchors.json")), "w"))
    print("anchors", len(out["frames"]))
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene.blend"))
if "--render" in args:
    s, e = [int(x) for x in args[args.index("--render") + 1].split("-")]
    sc.frame_start, sc.frame_end = s, e
    bpy.ops.render.render(animation=True)
