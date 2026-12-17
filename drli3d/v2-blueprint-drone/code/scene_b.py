"""DrLi3d short, Blueprint style: build a 5-inch FPV drone from scratch.
Reuses the material/geometry helpers and workshop env from scene.py.
Run: STYLE=blueprint venv/bin/python -I scene_b.py --still N[,N...]"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["STYLE"] = "blueprint"
BP_MAT_OVERRIDE = "bp_drone.png"
src = open(os.path.join(HERE, "scene.py")).read()
src = src[:src.index("# ---------------------------------------------------------------- the robot")]
__file__ = os.path.join(HERE, "scene.py")
exec(src)
from mathutils import Vector

M["carbon"] = mat("carbon", (1, 1, 1), 0.3, img="carbon.png", coat=0.6)
M["esc"] = mat("esc", (1, 1, 1), 0.35, img="esc.png", coat=0.3)
M["fc"] = mat("fc", (1, 1, 1), 0.35, img="fc.png", coat=0.3)
M["lipo"] = mat("lipo", (1, 1, 1), 0.4, img="lipo.png", coat=0.2)
M["capm"] = mat("capm", (1, 1, 1), 0.3, img="cap.png")
M["alu"] = mat("alu", srgb("#b8c4d6"), 0.25, 1.0)
M["xt60"] = mat("xt60", srgb("#e8b54a"), 0.45)
M["prop"] = mat("prop", srgb("#8fb8e8"), 0.3)
M["copper"] = mat("copper", (0.85, 0.42, 0.18), 0.3, 1.0)
M["arrow"] = mat("arrow", (1, 1, 1), 0.5, emit=(1, 1, 1), estr=3)
for i in range(4): pass

def uv_tile(o, scale=1.0):
    me = o.data
    if not me.uv_layers: me.uv_layers.new()
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        n = poly.normal
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if abs(n.z) > 0.5: uv[li].uv = (v.x * 40 * scale, v.y * 40 * scale)
            elif abs(n.x) > 0.5: uv[li].uv = (v.y * 40 * scale, v.z * 40 * scale)
            else: uv[li].uv = (v.x * 40 * scale, v.z * 40 * scale)

def set_repeat(m):
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE": n.extension = "REPEAT"
set_repeat(M["carbon"])

def dup_tree(src, new_parent):
    """Copy every descendant of src under new_parent, keeping local transforms."""
    def rec(o, par):
        c = o.copy(); sc.collection.objects.link(c)
        c.parent = par; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for ch in o.children: rec(ch, c)
    for ch in src.children: rec(ch, new_parent)

D = empty("Drone", (0, 0, 0.0))
P = {}  # part groups for staging
def grp(name):
    P[name] = empty(name, (0, 0, 0), D); return P[name]

# ---- frame
fr = grp("frame")
bot = box("bottom_plate", (0.05, 0.115, 0.005), (0, 0, 0.0055), M["carbon"], fr, bevel=0.0012); uv_tile(bot)
MP = [(0.08, 0.08), (-0.08, 0.08), (0.08, -0.08), (-0.08, -0.08)]
for i, (x, y) in enumerate(MP):
    L = math.hypot(x, y)
    a = box(f"arm{i}", (L, 0.018, 0.0046), (x / 2, y / 2, 0.0054 + 0.0003 * (i % 2)), M["carbon"], fr, bevel=0.0012)
    a.rotation_euler = (0, 0, math.atan2(y, x)); uv_tile(a)
    m = cyl(f"mount{i}", 0.0165, 0.005, (x, y, 0.0055), M["carbon"], parent=fr, bevel=0.001)
    uv_tile(m)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(f"standoff{sx}{sy}", 0.0026, 0.03, (sx * 0.017, sy * 0.042, 0.023), M["alu"], parent=fr, verts=6)
top = box("top_plate", (0.042, 0.105, 0.003), (0, 0, 0.0395), M["carbon"], grp("top"), bevel=0.001); uv_tile(top)
for i, (x, y) in enumerate(MP):
    cyl(f"foot{i}", 0.003, 0.003, (x * 0.55, y * 0.55, 0.0015), M["rubber"], parent=fr)

# ---- motors (Sketchfab brushless motor, CC-BY vslite) on each arm
mot = grp("motors")
mroot, mmesh = import_glb(os.path.join(ASSETS, "cb95d1e8425947e8a03be665de6e6e2c", "model.glb"), 0.028, (0, 0, 0), 0, axis_w="x")
mroot.parent = mot
MOTOR_MATS = {"Coil": M["copper"], "Shaft": M["steel"], "Magnet": mat("magnet", srgb("#3a3d44"), 0.4, 0.6),
              "Rotor": mat("bell", srgb("#c9ced6"), 0.22, 1.0), "Hull": mat("hull", srgb("#9aa3b0"), 0.3, 1.0)}
def recolor_motor(meshes):
    for o in meshes:
        for k, mm in MOTOR_MATS.items():
            if o.name.startswith(k):
                o.data.materials.clear(); o.data.materials.append(mm)
recolor_motor(mmesh)
mroot.location = MP[0] + (0.008,)
motor_roots = [mroot]
for i, (x, y) in enumerate(MP[1:], 1):
    r2 = empty(f"motor_root{i}", (x, y, 0.008), mot)
    r2.scale = mroot.scale
    dup_tree(mroot, r2)
    motor_roots.append(r2)
for i, (x, y) in enumerate(MP):  # screws under the mount
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        cyl(f"screw{i}{k}", 0.0016, 0.0025, (x + 0.0085 * math.cos(a), y + 0.0085 * math.sin(a), 0.0018), M["steel"], parent=mot, verts=12)

# ---- motor wires (3 per arm, black) running to ESC
mw = grp("motor_wires")
for i, (x, y) in enumerate(MP):
    for k in (-1, 0, 1):
        nx, ny = -y / math.hypot(x, y) * 0.0025 * k, x / math.hypot(x, y) * 0.0025 * k
        wire(f"mw{i}{k}", [(x * 0.85 + nx, y * 0.85 + ny, 0.0095), (x * 0.5 + nx, y * 0.5 + ny, 0.0092), (x * 0.2 + nx, y * 0.2 + ny, 0.0125)], M["wire_blk"], mw, r=0.0007)

# ---- ESC 4-in-1
esc = grp("esc")
e = box("esc_pcb", (0.036, 0.036, 0.0016), (0, 0, 0.0135), M["esc"], esc); uv_top_project(e)
# battery leads
bl = grp("bat_leads")
wire("lead_red", [(-0.006, -0.018, 0.0145), (-0.008, -0.04, 0.012), (-0.012, -0.075, 0.006), (-0.01, -0.1, 0.006)], M["wire_red"], bl, r=0.0022)
wire("lead_blk", [(0.006, -0.018, 0.0145), (0.008, -0.04, 0.012), (0.012, -0.075, 0.006), (0.01, -0.1, 0.006)], M["wire_blk"], bl, r=0.0022)
xt = box("xt60", (0.016, 0.016, 0.008), (0, -0.108, 0.005), M["xt60"], bl, bevel=0.0012)
# capacitor
cap = grp("cap")
cyl("cap_body", 0.005, 0.022, (0, -0.032, 0.006), M["capm"], rot=(math.radians(90), 0, 0), parent=cap)
wire("cap_leg1", [(-0.002, -0.021, 0.006), (-0.003, -0.019, 0.012), (-0.006, -0.018, 0.0145)], M["steel"], cap, r=0.0004)
wire("cap_leg2", [(0.002, -0.021, 0.006), (0.003, -0.019, 0.012), (0.006, -0.018, 0.0145)], M["steel"], cap, r=0.0004)
# ---- flight controller stack
fc = grp("fc")
f = box("fc_pcb", (0.034, 0.034, 0.0016), (0, 0, 0.026), M["fc"], fc); uv_top_project(f)
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(f"grommet{sx}{sy}", 0.0022, 0.012, (sx * 0.0135, sy * 0.0135, 0.0205), M["rubber"], parent=fc)
box("rx", (0.012, 0.016, 0.004), (0, 0.04, 0.044), M["black"], fc)
wire("rx_ant", [(0, 0.048, 0.044), (0.01, 0.06, 0.05), (0.02, 0.07, 0.07)], M["black"], fc, r=0.0006)
wire("fc_wire1", [(0.01, 0.017, 0.026), (0.006, 0.03, 0.038), (0.0, 0.035, 0.044)], M["wire_yel"], fc, r=0.0005)
# ---- props (Sketchfab 5" tri-blade, CC-BY thevan), tinted light blue
pr = grp("props")
def make_prop(name, x, y, ccw, spin):
    root = empty(name, (x, y, 0.027), pr)
    root.rotation_euler = (0, 0, spin)
    cyl(name + "_hub", 0.0055, 0.008, (0, 0, 0), M["prop"], parent=root)
    cyl(name + "_nut", 0.0032, 0.006, (0, 0, 0.006), M["alu"], parent=root, verts=6)
    for k in range(3):
        a = 2 * math.pi * k / 3
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1)
        bl = bpy.context.object; bl.name = f"{name}_blade{k}"
        bl.scale = (0.031, 0.0075, 0.0011)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for v in bl.data.vertices:  # offset blade out from hub, taper the tip
            v.co.x += 0.034
            t = max(0.0, (v.co.x - 0.01) / 0.055)
            v.co.y *= (1.0 - 0.35 * t)
        bl.parent = root
        bl.rotation_euler = (math.radians(-14 if ccw else 14), 0, a)
        bpy.ops.object.shade_smooth()
        bl.data.materials.append(M["prop"])
    return root
for i, (x, y) in enumerate(MP):
    make_prop(f"prop{i}", x, y, i in (1, 2), math.radians(25 + 40 * i))
# ---- battery 6S + strap
bat = grp("battery")
b = box("lipo", (0.075, 0.036, 0.032), (0, 0, 0.0575), M["lipo"], bat, bevel=0.003)
uv_box_project(b)
bpy.context.view_layer.objects.active = b
box("strap", (0.012, 0.044, 0.036), (0, 0, 0.0575), M["black"], bat, bevel=0.001)
wire("bat_red", [(-0.035, -0.008, 0.06), (-0.05, -0.03, 0.04), (-0.03, -0.07, 0.02), (-0.006, -0.1, 0.008)], M["wire_red"], bat, r=0.0022)
wire("bat_blk", [(-0.035, 0.0, 0.06), (-0.054, -0.026, 0.04), (-0.034, -0.068, 0.02), (0.004, -0.1, 0.008)], M["wire_blk"], bat, r=0.0022)
bat.rotation_euler = (0, 0, math.radians(90))
# ---- rotation arrows (CW / CCW) for the props still
arr = grp("arrows")
for i, (x, y) in enumerate(MP):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.0012, location=(x, y, 0.03))
    t = bpy.context.object; t.parent = arr; t.data.materials.append(M["arrow"])
    ccw = i in (1, 2)
    hx, hy = x + 0.07, y
    cone = cyl(f"arrowhead{i}", 0.004, 0.012, (hx, hy, 0.03), M["arrow"], rot=(math.radians(90 if ccw else -90), 0, 0), parent=arr, verts=12)
    bpy.data.objects[cone.name].data.vertices  # keep
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.005, depth=0.012, location=(hx, hy, 0.03), rotation=(math.radians(-90 if ccw else 90), 0, 0))
    c = bpy.context.object; c.parent = arr; c.data.materials.append(M["arrow"])
    bpy.data.objects.remove(cone)

# ---- standalone cutaway motor for the macro shot (bigger, on the mat)
hero = empty("hero_motor", (0.16, -0.1, 0.0))
hroot, hmesh = import_glb(os.path.join(ASSETS, "cb95d1e8425947e8a03be665de6e6e2c", "model.glb"), 0.06, (0.16, -0.1, 0.0), 0, axis_w="x")
hroot.parent = None
recolor_motor(hmesh)
for o in [hroot] + list(hroot.children_recursive): o.hide_render = True
hero_screw = cyl("hero_screw", 0.0024, 0.03, (0.085, -0.1, 0.02), M["steel"], rot=(0, math.radians(90), 0), verts=16)
cyl("hero_screw_head", 0.0045, 0.003, (0, 0, -0.016), M["steel"], parent=hero_screw, verts=16)
hero_screw.hide_render = True

# ---------------------------------------------------------------- stills
cam_d = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
tgt = empty("tgt")
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
cam_d.dof.use_dof = True; cam_d.dof.focus_object = tgt; cam_d.clip_start = 0.003

def show(names):
    for n, g in P.items():
        on = n in names
        for o in [g] + list(g.children_recursive): o.hide_render = not on

STILLS = {
    1: (["frame", "top"], (-0.18, -0.62, 0.42), (0.0, 0.06, 0.02), 28, 8.0),
    2: (["frame", "motors"], (0.235, -0.17, 0.085), (0.16, -0.10, 0.02), 45, 6.0),
    3: (["frame", "motors", "motor_wires", "esc", "bat_leads", "cap"], (0.07, -0.11, 0.075), (0.0, -0.02, 0.012), 40, 5.6),
    4: (["frame", "motors", "motor_wires", "esc", "bat_leads", "cap", "fc", "props", "arrows", "top"], (0.0, -0.02, 0.62), (0.0, 0.0, 0.0), 30, 11.0),
    5: (["frame", "motors", "motor_wires", "esc", "bat_leads", "cap", "fc", "props", "battery", "top"], (0.17, -0.25, 0.09), (0.0, 0.0, 0.04), 35, 6.5),
}

r = sc.render
r.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
r.resolution_x, r.resolution_y = 540, 960
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 94

args = sys.argv
if "--render" in args or "--atest" in args:
    exec(open(os.path.join(HERE, "anim_b.py")).read())
if "--atest" in args:
    for a in args[args.index("--atest") + 1].split(","):
        sc.frame_set(F(float(a)))
        r.filepath = os.path.join(HERE, os.environ.get("TESTDIR", "test"), f"a_{a}.jpg")
        bpy.ops.render.render(write_still=True)
if "--render" in args:
    s0, e0 = [int(x) for x in args[args.index("--render") + 1].split("-")]
    sc.frame_start, sc.frame_end = s0, e0
    r.filepath = os.path.join(os.environ.get("OUTDIR", os.path.join(HERE, "frames")), "f_")
    bpy.ops.render.render(animation=True)
if "--still" in args:
    for n in [int(x) for x in args[args.index("--still") + 1].split(",")]:
        names, cl, tl, lens, fs = STILLS[n]
        show(names)
        for o in [hroot] + list(hroot.children_recursive): o.hide_render = (n != 2)
        if n == 2:  # macro on the hero cutaway motor instead of the arm
            pass
        cam.location = cl; tgt.location = tl; cam_d.lens = lens; cam_d.dof.aperture_fstop = fs
        r.filepath = os.path.join(HERE, "test", f"b_{n}.jpg")
        bpy.ops.render.render(write_still=True)
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene_b.blend"))
