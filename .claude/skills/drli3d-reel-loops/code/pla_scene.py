"""DrLi3d reel: "Why your PLA car mount melts in a UAE summer" (25.3 s, chained loops).
Bright sunlit UAE sets: Sharjah car park + car interior (Volvo S90, Sketchfab CC-BY),
a sunlit Sharjah workshop with a Bambu Lab A1 mini (Sketchfab CC-BY), and a Dubai skyline (Sketchfab CC-BY).
Run:  python pla_scene.py [--test t1,t2] [--render s-e] [--anchors]   (python = a venv with bpy, pillow, numpy)
Env:  QUALITY std|plus|hq, DEVICE CPU|GPU, STEP (frame step), OUTDIR, TESTDIR, ASSETS, EXPOSURE, FPS (24)"""
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Euler, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.environ.get("ASSETS", os.path.join(HERE, "..", "assets")) + "/"
TEX = os.path.join(HERE, "tex")
FPS = int(os.environ.get("FPS", 24))
END_T = 25.3
QUALITY = os.environ.get("QUALITY", "plus")
RX, RY = {"hq": (1080, 1920), "plus": (810, 1440)}.get(QUALITY, (540, 960))
def F(t): return int(round(t * FPS)) + 1

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T)
random.seed(7)

# ------------------------------------------------------------------ helpers
def link(o): sc.collection.objects.link(o); return o
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def mat(name, color, rough=0.5, metal=0.0, img=None, coat=0.0, trans=0.0, ior=1.45, emit=None, estr=0.0, alpha=1.0, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = ior
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (0.01, 0.006, 0.004)
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    if img:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, img))
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m
def box(name, size, loc, m, parent=None, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bm = o.modifiers.new("b", "BEVEL"); bm.width = bevel; bm.segments = 3; bm.limit_method = "ANGLE"
    o.data.materials.append(m); o.parent = parent; o.location = loc; o.rotation_euler = rot
    bpy.ops.object.shade_smooth() if bevel else None
    return o
def cyl(name, r, h, loc, m, parent=None, rot=(0, 0, 0), verts=40, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=verts, location=(0, 0, 0)); o = bpy.context.object; o.name = name
    if bevel:
        bm = o.modifiers.new("b", "BEVEL"); bm.width = bevel; bm.segments = 3; bm.limit_method = "ANGLE"
    o.data.materials.append(m); o.parent = parent; o.location = loc; o.rotation_euler = rot
    bpy.ops.object.shade_smooth(); return o
def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; return o
def import_glb(path, name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = empty(name)
    for o in new:
        if o.parent is None: o.parent = root
    return root, new
EV = {}
def vis(objs, t_on=None, t_off=None):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        for c in [o] + list(o.children_recursive):
            EV.setdefault(c.name, [])
            if t_on is not None: EV[c.name].append((F(t_on), False))
            if t_off is not None: EV[c.name].append((F(t_off), True))
def apply_vis():
    for n, evs in EV.items():
        o = bpy.data.objects[n]; evs.sort()
        o.hide_render = not evs[0][1] if evs else False
        o.keyframe_insert("hide_render", frame=1)
        for f, hide in evs:
            o.hide_render = hide; o.keyframe_insert("hide_render", frame=max(1, f))
        for fc in fcurves(o):
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
def kf(o, t, loc=None, rot=None, scale=None, interp="BEZIER"):
    fr = F(t)
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=fr)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=fr)
    if scale is not None: o.scale = scale; o.keyframe_insert("scale", frame=fr)
def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    if hasattr(ad.action, "fcurves"): return list(ad.action.fcurves)
    from bpy_extras import anim_utils
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return list(cb.fcurves) if cb else []
def ray_down(x, y, z0=2.0, objs=None):
    """z of the first surface under (x, y) among objs."""
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = sc.ray_cast(dg, Vector((x, y, z0)), Vector((0, 0, -1)))
    return loc.z if hit else None

# ------------------------------------------------------------------ textures (PIL)
os.makedirs(TEX, exist_ok=True)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FB = os.path.join(HERE, "..", "fonts", "Inter-Black.otf")
def tx_asphalt():
    W = 2048; rnd = random.Random(3)
    im = Image.new("RGB", (W, W), (92, 90, 88)); px = im.load()
    noise = Image.effect_noise((W, W), 38).convert("L")
    im = Image.merge("RGB", [Image.eval(noise, lambda v: int(70 + v * 0.22))] * 3)
    d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y = rnd.randrange(W), rnd.randrange(W); r = rnd.randrange(1, 4); g = rnd.randrange(60, 150)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(g, g - 2, g - 5))
    im = im.filter(ImageFilter.GaussianBlur(0.6)); im.save(os.path.join(TEX, "asphalt.png"))
def tx_lines():  # parking bays: 2.6 m wide; texture covers 26 x 26 m
    W = 2048; im = Image.new("L", (W, W), 0); d = ImageDraw.Draw(im); s = W / 26
    for k in range(11):
        x = k * 2.6 * s; d.rectangle([x - 0.06 * s, 2 * s, x + 0.06 * s, 7.2 * s], fill=255); d.rectangle([x - 0.06 * s, 18.8 * s, x + 0.06 * s, 24 * s], fill=255)
    d.rectangle([0, 7.2 * s - 0.06 * s, W, 7.2 * s + 0.06 * s], fill=0)
    im.save(os.path.join(TEX, "bay_lines.png"))
def tx_road():
    W, H = 512, 4096; im = Image.new("RGB", (W, H), (70, 70, 72)); n = Image.effect_noise((W, H), 30).convert("L")
    im = Image.merge("RGB", [Image.eval(n, lambda v: int(58 + v * 0.2))] * 3); d = ImageDraw.Draw(im)
    for y in range(0, H, 512): d.rectangle([W // 2 - 6, y, W // 2 + 6, y + 220], fill=(235, 235, 230))
    d.rectangle([10, 0, 22, H], fill=(235, 200, 40)); d.rectangle([W - 22, 0, W - 10, H], fill=(235, 235, 230))
    im.save(os.path.join(TEX, "road.png"))
def tx_lcd():
    im = Image.new("RGB", (600, 300), (168, 196, 160)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FB, 170); d.text((30, 40), "72.4", font=f, fill=(25, 30, 25))
    d.text((480, 70), "°C", font=ImageFont.truetype(FB, 80), fill=(25, 30, 25)); im.save(os.path.join(TEX, "lcd.png"))
def tx_spool_label(name, sub, bg, fg):
    im = Image.new("RGB", (1024, 1024), bg); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FB, 300 if len(name) <= 3 else 240); bb = f.getbbox(name)
    d.text((512 - (bb[0] + bb[2]) / 2, 330 - (bb[1] + bb[3]) / 2), name, font=f, fill=fg)
    f2 = ImageFont.truetype(FB, 90); bb = f2.getbbox(sub); d.text((512 - (bb[0] + bb[2]) / 2, 620), sub, font=f2, fill=fg)
    im.save(os.path.join(TEX, f"spool_{name}.png"))
def tx_windows():
    W, H = 512, 1024; im = Image.new("RGB", (W, H), (205, 196, 180)); d = ImageDraw.Draw(im)
    for y in range(20, H, 64):
        for x in range(16, W, 48): d.rectangle([x, y, x + 34, y + 44], fill=(120, 150, 170))
    im.save(os.path.join(TEX, "facade.png"))
for f in (tx_asphalt, tx_lines, tx_road, tx_lcd, tx_windows): f()
tx_spool_label("PLA", "60°C", (235, 235, 232), (230, 90, 20)); tx_spool_label("PETG", "80°C", (235, 235, 232), (30, 110, 200)); tx_spool_label("ASA", "100°C", (235, 235, 232), (30, 30, 30))

# ------------------------------------------------------------------ world: bright UAE afternoon
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
wn = w.node_tree.nodes; sky = wn.new("ShaderNodeTexSky")
try: sky.sky_type = "NISHITA"
except Exception: pass
for attr, val in (("sun_elevation", math.radians(52)), ("sun_rotation", math.radians(200)), ("altitude", 10.0), ("air_density", 1.2), ("dust_density", 2.5), ("sun_disc", False)):
    if hasattr(sky, attr): setattr(sky, attr, val)
bg = wn["Background"]; bg.inputs[1].default_value = 0.42
w.node_tree.links.new(sky.outputs[0], bg.inputs[0])
sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.energy = 5.2; sun_d.angle = math.radians(0.8); sun_d.color = (1.0, 0.95, 0.86)
sun = link(bpy.data.objects.new("Sun", sun_d)); sun.rotation_euler = (math.radians(38), 0, math.radians(200))

# ------------------------------------------------------------------ materials
M = dict(
    asphalt=mat("asphalt", (1, 1, 1), 0.82, img="asphalt.png"),
    paint_w=mat("paint_white", srgb("#efefe9"), 0.6),
    road=mat("road", (1, 1, 1), 0.8, img="road.png"),
    pla=mat("PLA_orange", srgb("#ff6a1a"), 0.32, coat=0.2, sss=0.15),
    petg=mat("PETG_blue", srgb("#5aa9ff"), 0.12, trans=0.55, ior=1.57),
    asa=mat("ASA_black", srgb("#1d1f22"), 0.55),
    phone_glass=mat("phone_glass", (0.01, 0.01, 0.012), 0.05, coat=1.0),
    phone_body=mat("phone_body", srgb("#9aa1a8"), 0.3, 0.9),
    wall=mat("wall", srgb("#efe6d8"), 0.9), floor=mat("floor", srgb("#cfc3b0"), 0.5, coat=0.1),
    desk=mat("desk", srgb("#c49a6c"), 0.45, coat=0.15), white=mat("white", srgb("#f2f2ef"), 0.45),
    frame=mat("winframe", srgb("#3a3a3c"), 0.4, 0.6), glass=mat("glass", (1, 1, 1), 0.0, trans=1.0, ior=1.45),
    xray=mat("xray_shell", srgb("#dff4ff"), 0.08, alpha=0.12, emit=srgb("#9fe0ff"), estr=0.35), xin=mat("xray_infill", srgb("#ff7a1a"), 0.4, emit=srgb("#ff7a1a"), estr=2.5),
    lcd=mat("lcd", (1, 1, 1), 0.3, img="lcd.png", emit=(0.6, 0.7, 0.6), estr=0.15), therm=mat("thermo_body", srgb("#ffcc22"), 0.4),
    black=mat("blackplastic", srgb("#202022"), 0.5), steel=mat("steel", srgb("#c9ccd0"), 0.25, 1.0),
    facade=mat("facade", (1, 1, 1), 0.7, img="facade.png"),
)
for nm in ("PLA", "PETG", "ASA"): M["lab_" + nm] = mat("lab_" + nm, (1, 1, 1), 0.5, img=f"spool_{nm}.png")

# ------------------------------------------------------------------ SET 1: Sharjah car park + Volvo S90
car_root, car_objs = import_glb(A + "9462b07c10244fd4a28d86846dc9e3a9/model.glb", "Car")
# paint the car a UAE-typical pearl white; keep glass clear and bright
for o in car_objs:
    for s in getattr(o, "material_slots", []):
        if s.material and s.material.name.startswith("Car_Paint"):
            b = s.material.node_tree.nodes.get("Principled BSDF")
            if b: b.inputs["Base Color"].default_value = (*srgb("#f4f2ee"), 1)
DASH = [o for o in car_objs if o.name.startswith("Dashboard_Dashboard_0")]
ground = box("ground", (260, 260, 0.02), (0, -60, -0.01), M["asphalt"])
uv = ground.data.uv_layers.active.data
for li, l in enumerate(ground.data.loops):
    v = ground.data.vertices[l.vertex_index].co; uv[li].uv = (v.x / 13 + 0.5, v.y / 13 + 0.5)
lines = box("bay_lines", (26, 26, 0.003), (-1.3, -8.0, 0.002), mat("lines", srgb("#f5f5ef"), 0.6))
lm = lines.data.materials[0]; nt = lm.node_tree; ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(TEX, "bay_lines.png"))
lm.blend_method = "CLIP" if hasattr(lm, "blend_method") else None
mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
nt.links.new(ti.outputs["Color"], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(nt.nodes["Principled BSDF"].outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs[0])
# parked cars facing ours across the aisle and alongside
parked = []
for i, (uid, x, y, rz, col) in enumerate([("ebe7c5e98a7448b5abb2eaf0cb22b766", -2.6, -12.5, 0, "#c8102e"), ("aeb2699532b4402e8b75ec8888b800b9", 0.0, -12.6, 0, "#d9d9d6"),
                                           ("ebe7c5e98a7448b5abb2eaf0cb22b766", 2.6, -12.4, 0, "#1f3b73"), ("aeb2699532b4402e8b75ec8888b800b9", -5.2, -12.5, 0, "#2b2b2b"),
                                           ("aeb2699532b4402e8b75ec8888b800b9", 2.6, 0.1, math.pi, "#bfc6cc"), ("ebe7c5e98a7448b5abb2eaf0cb22b766", -2.6, 0.0, math.pi, "#e8e3d6")]):
    r, objs = import_glb(A + uid + "/model.glb", f"Parked{i}")
    ms = [o for o in objs if o.type == "MESH"]
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    bpy.context.view_layer.update()
    for o in ms:
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    size = hi - lo; L = max(size.x, size.y); s = 4.7 / L
    r.scale = (s, s, s)
    if size.x > size.y: r.rotation_euler = (0, 0, math.pi / 2 + rz)
    else: r.rotation_euler = (0, 0, rz)
    r.location = (x - (lo.x + hi.x) / 2 * s, y - (lo.y + hi.y) / 2 * s, -lo.z * s)
    for o in ms:
        for sl in o.material_slots:
            if sl.material and sl.material.node_tree and "Principled BSDF" in sl.material.node_tree.nodes:
                bb = sl.material.node_tree.nodes["Principled BSDF"]
                if bb.inputs["Base Color"].default_value[0] > 0.3 and bb.inputs["Metallic"].default_value < 0.5:
                    pass
    parked.append(r)
# low beige mall wall + palms in the distance, then the Dubai skyline
mall = box("mall", (60, 8, 9), (0, -45, 4.5), M["facade"])
uvm = mall.data.uv_layers.active.data
for li, l in enumerate(mall.data.loops):
    v = mall.data.vertices[l.vertex_index].co; uvm[li].uv = (v.x / 8, v.z / 8)
leaf_m = mat("palm_leaf", srgb("#5f7f2f"), 0.6); trunk_m = mat("palm_trunk", srgb("#8a6e4b"), 0.9)
def palm(x, y, h):
    t = cyl("palm_trunk", 0.18, h, (x, y, h / 2), trunk_m, verts=12)
    for k in range(9):
        a = k / 9 * 2 * math.pi
        lf = box(f"leaf{k}", (0.35, 2.6, 0.02), (x + math.cos(a) * 1.1, y + math.sin(a) * 1.1, h - 0.3), leaf_m, rot=(math.radians(-28), 0, a + math.pi / 2))
for i, x in enumerate(range(-24, 30, 9)): palm(x, -38 + (i % 2), 7 + (i % 3))
city_root, city_objs = import_glb(A + "0e60e12f253442ee8baffa3d9afb2c3d/model.glb", "City")
city_root.location = (0, -2600, -2.0)
haze = mat("city_haze", srgb("#e9dfcf"), 0.8)
for o in list(city_objs):   # keep only the buildings (drop the flat street map and road lines)
    if o.type == "MESH" and not o.name.startswith("Areas:building"):
        bpy.data.objects.remove(o, do_unlink=True); city_objs.remove(o)
for o in city_objs:
    if o.type != "MESH": continue
    o.data.materials.clear(); o.data.materials.append(haze)
bpy.context.view_layer.update()
for o in city_objs:   # cut away everything that would land in our car park
    if o.type != "MESH": continue
    bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world
    dele = [f for f in bm.faces if (mw @ f.calc_center_median()).y > -700]
    bmesh.ops.delete(bm, geom=dele, context="FACES"); bm.to_mesh(o.data); bm.free()

# ------------------------------------------------------------------ the phone mount (droops by rotating its joints)
def phone(name, parent, loc, real=False):
    if real:
        r, objs = import_glb(A + "4328dea00e47497dbeac73c556121bc9/model.glb", name)
        r.scale = (0.162, 0.162, 0.162); r.parent = parent; r.location = loc; r.rotation_euler = (0, 0, 0)
        return r
    g = empty(name, loc, parent)
    box(name + "_body", (0.078, 0.008, 0.16), (0, 0, 0), M["phone_body"], g, bevel=0.004)
    box(name + "_glass", (0.074, 0.002, 0.156), (0, 0.0042, 0), M["phone_glass"], g, bevel=0.003)
    return g
def make_mount(name, m, loc, rotz=0.0, real_phone=False, xray=None, scale=1.0):
    root = empty(name, loc, rot=(0, 0, rotz)); root.scale = (scale,) * 3
    mshell = M["xray"] if xray else m
    cyl(name + "_pad", 0.034, 0.010, (0, 0, 0.005), mshell, root, bevel=0.003)
    cyl(name + "_hub", 0.016, 0.018, (0, 0, 0.018), mshell, root, bevel=0.003)
    joints = []
    par = root; z = 0.026
    for k, (L, tilt) in enumerate([(0.045, 0.0), (0.045, 0.18), (0.03, 0.12)]):
        j = empty(f"{name}_j{k}", (0, 0, z) if k == 0 else (0, 0, prevL), par, rot=(tilt, 0, 0))
        seg = cyl(f"{name}_seg{k}", 0.0085, L, (0, 0, L / 2), mshell, j, bevel=0.002)
        cap = bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0092, location=(0, 0, 0)); sp = bpy.context.object; sp.name = f"{name}_ball{k}"
        sp.data.materials.append(mshell); sp.parent = j; bpy.ops.object.shade_smooth()
        if xray:   # infill visible through the clear shell
            if xray == "solid":
                cyl(f"{name}_in{k}", 0.0072, L * 0.96, (0, 0, L / 2), M["xin"], j, verts=24)
            else:
                for q in range(int(L / 0.007)):
                    zz = 0.0035 + q * 0.007
                    box(f"{name}_inx{k}_{q}", (0.0125, 0.0012, 0.0012), (0, 0, zz), M["xin"], j, rot=(0, 0, math.radians(45 if q % 2 else -45)))
                cyl(f"{name}_wall{k}", 0.0074, L * 0.96, (0, 0, L / 2), mat(f"{name}_w{k}", srgb("#ff8a3a"), 0.4, emit=srgb("#ff8a3a"), estr=0.3, alpha=0.35), j, verts=24)
        joints.append(j); par = j; prevL = L
    cr = empty(name + "_cradle", (0, 0, prevL), par, rot=(-0.3, 0, 0))
    box(name + "_back", (0.088, 0.008, 0.10), (0, 0.004, 0.035), mshell, cr, bevel=0.003)
    for s in (-1, 1):
        box(f"{name}_grip{s}", (0.008, 0.02, 0.05), (s * 0.046, 0.012, 0.05), mshell, cr, bevel=0.003)
    box(name + "_lip", (0.07, 0.022, 0.008), (0, 0.012, -0.012), mshell, cr, bevel=0.003)
    ph = None if xray else phone(name + "_phone", cr, (0, 0.017, 0.07), real=real_phone)
    return dict(root=root, j=joints, cradle=cr, phone=ph)
BASE = [0.0, 0.18, 0.12]; SAG_X = [0.10, 0.12, 0.10]; SAG_Y = [0.55, 0.75, 0.55]
def droop(mt, t0, t1, amount=1.0):
    """Arm softens and folds sideways (reads clearly from the cabin) and slightly forward."""
    for k, j in enumerate(mt["j"]):
        kf(j, t0, rot=(BASE[k], 0, 0)); kf(j, t1, rot=(BASE[k] + SAG_X[k] * amount, SAG_Y[k] * amount, 0))
def slumped(mt, t, amount=1.0):
    for k, j in enumerate(mt["j"]): kf(j, t, rot=(BASE[k] + SAG_X[k] * amount, SAG_Y[k] * amount, 0))
def upright(mt, t):
    for k, j in enumerate(mt["j"]): kf(j, t, rot=(BASE[k], 0, 0))

bpy.context.view_layer.update()
DX, DY = 0.24, -0.93           # on the dash, in front of the driver, near the windscreen
dz = ray_down(DX, DY, 1.10) or 1.06
print("dash z", dz)
P = Vector((DX, DY, dz))
def at(v, dx=0, dy=0, dz_=0): return (v[0] + dx, v[1] + dy, v[2] + dz_)
pla = make_mount("PLA", M["pla"], (DX, DY, dz), real_phone=True)
petg = make_mount("PETG", M["petg"], (DX, DY, dz))
asa = make_mount("ASA", M["asa"], (DX, DY, dz))
asa2 = make_mount("ASA2", M["asa"], (DX - 0.22, DY + 0.01, (ray_down(DX - 0.22, DY + 0.01, 1.10) or dz)))
pla2 = make_mount("PLA2", M["pla"], (DX - 0.22, DY + 0.01, (ray_down(DX - 0.22, DY + 0.01, 1.10) or dz)))   # for the split comparison
# dash thermometer
thermo = empty("Thermo", (DX - 0.13, DY + 0.08, (ray_down(DX - 0.13, DY + 0.08, 1.10) or dz) + 0.001), rot=(math.radians(12), 0, math.radians(190)))
box("th_body", (0.06, 0.1, 0.018), (0, 0, 0.009), M["therm"], thermo, bevel=0.004)
lcdp = box("th_lcd", (0.046, 0.032, 0.002), (0, 0.018, 0.0185), M["lcd"], thermo)
uvl = lcdp.data.uv_layers.active.data
for li, l in enumerate(lcdp.data.loops):
    v = lcdp.data.vertices[l.vertex_index].co; uvl[li].uv = (v.x / 0.046 + 0.5, v.y / 0.032 + 0.5)
cyl("th_probe", 0.002, 0.07, (0, -0.07, 0.004), M["steel"], thermo, rot=(math.radians(90), 0, 0))

# road for the driving shot (moves under the car; car stays put)
road = box("road", (14, 600, 0.02), (0, -150, 0.001), M["road"])
uvr = road.data.uv_layers.active.data
for li, l in enumerate(road.data.loops):
    v = road.data.vertices[l.vertex_index].co; uvr[li].uv = (v.x / 14 + 0.5, v.y / 40)
towers = empty("Towers")
for i in range(40):
    s = random.choice((-1, 1)); h = random.uniform(40, 160)
    t = box(f"tower{i}", (random.uniform(18, 30), random.uniform(18, 30), h), (s * random.uniform(30, 55), -i * 16 + 20, h / 2), M["facade"], towers)
    uvt = t.data.uv_layers.active.data
    for li, l in enumerate(t.data.loops):
        v = t.data.vertices[l.vertex_index].co; uvt[li].uv = ((v.x + v.y) / 10, v.z / 10)
road.parent = towers   # move together

# ------------------------------------------------------------------ SET 2: sunlit Sharjah workshop (x = +60 m)
WX = 60.0
ws = empty("Workshop", (WX, 0, 0))
box("ws_floor", (5, 5, 0.05), (0, 0, -0.025), M["floor"], ws)
box("ws_back", (5, 0.1, 3), (0, 2.5, 1.5), M["wall"], ws)
box("ws_left", (0.1, 5, 3), (-2.5, 0, 1.5), M["wall"], ws); box("ws_right", (0.1, 5, 3), (2.5, 0, 1.5), M["wall"], ws)
box("ws_ceiling", (5, 5, 0.1), (0, 0, 3.05), M["wall"], ws)
# window wall toward the skyline (-y)
for x0, x1 in ((-2.5, -1.6), (1.6, 2.5)): box("ws_fw", (x1 - x0, 0.1, 3), ((x0 + x1) / 2, -2.5, 1.5), M["wall"], ws)
box("ws_sill", (3.2, 0.1, 0.8), (0, -2.5, 0.4), M["wall"], ws); box("ws_head", (3.2, 0.1, 0.3), (0, -2.5, 2.85), M["wall"], ws)
for x in (-1.6, 0, 1.6): box("ws_mull", (0.05, 0.08, 1.9), (x, -2.5, 1.75), M["frame"], ws)
box("ws_mullh", (3.2, 0.08, 0.05), (0, -2.5, 0.8), M["frame"], ws)
desk = box("ws_desk", (2.2, 0.8, 0.04), (0, -1.75, 0.76), M["desk"], ws, bevel=0.005)
for sx in (-1, 1):
    for sy in (-1, 1): box("ws_leg", (0.05, 0.05, 0.74), (sx * 1.0, -1.75 + sy * 0.33, 0.37), M["frame"], ws)
pr_root, pr_objs = import_glb(A + "407fb64c44be4e1888db246b447f811b/model.glb", "Printer")
pr_root.parent = ws; pr_root.scale = (0.5, 0.5, 0.5); pr_root.location = (0.72, -1.72, 0.78); pr_root.rotation_euler = (0, 0, math.radians(-15))
# spools (clear names!)
def spool(name, fil_m, lab_m, loc):
    g = empty("spool_" + name, loc, ws, rot=(math.radians(90), 0, math.radians(-32)))
    for s in (-1, 1):
        f = cyl(f"sp_{name}_fl{s}", 0.1, 0.006, (0, 0, s * 0.033), M["white"], g, verts=64)
    lab = cyl(f"sp_{name}_lab", 0.0995, 0.001, (0, 0, -0.0365), lab_m, g, verts=64)
    me = lab.data; me.uv_layers.new() if not me.uv_layers else None
    uvx = me.uv_layers.active.data
    for li, l in enumerate(me.loops):
        v = me.vertices[l.vertex_index].co; uvx[li].uv = (-v.x / 0.2 + 0.5, v.y / 0.2 + 0.5)
    cyl(f"sp_{name}_fil", 0.085, 0.06, (0, 0, 0), fil_m, g, verts=64)
    cyl(f"sp_{name}_core", 0.03, 0.068, (0, 0, 0), M["white"], g, verts=32)
    return g
spools = [spool("PLA", M["pla"], M["lab_PLA"], (-0.95, -1.62, 0.88)), spool("PETG", M["petg"], M["lab_PETG"], (-0.70, -1.62, 0.88)),
          spool("ASA", M["asa"], M["lab_ASA"], (-0.45, -1.62, 0.88))]
# X-ray pair on the desk (scaled 2x for readability)
x20 = make_mount("X20", M["pla"], (WX - 0.02, -1.95, 0.78), xray="grid", scale=2.4)
x100 = make_mount("X100", M["pla"], (WX + 0.30, -1.95, 0.78), xray="solid", scale=2.4)
# X-ray lightbox: dark navy panel behind the pair so the clear shells + glowing infill read like a scan
xr_bg = box("xray_panel", (0.75, 0.02, 0.55), (0.14, -2.22, 1.06), mat("xray_bg", srgb("#0b1830"), 0.6, emit=srgb("#0d2a55"), estr=0.6), ws)
for k in range(1, 12):
    box(f"xray_grid{k}", (0.002, 0.003, 0.55), (0.14 - 0.375 + k * 0.0625, -2.209, 1.06), mat(f"xg{k}", srgb("#2c6fb3"), 0.5, emit=srgb("#2c6fb3"), estr=0.8), ws)
# interior fill so the room reads bright
fill_d = bpy.data.lights.new("ws_fill", "AREA"); fill_d.energy = 700; fill_d.size = 3; fill_d.color = (1.0, 0.97, 0.92)
fill = link(bpy.data.objects.new("ws_fill", fill_d)); fill.location = (WX, -0.5, 2.9); fill.rotation_euler = (0, 0, 0)
win_d = bpy.data.lights.new("ws_win", "AREA"); win_d.energy = 2200; win_d.size = 3.0; win_d.size_y = 2.0; win_d.shape = "RECTANGLE"; win_d.color = (1.0, 0.95, 0.85)
win = link(bpy.data.objects.new("ws_win", win_d)); win.location = (WX, -2.7, 1.8); win.rotation_euler = (math.radians(-80), 0, 0)

# interior fill in the car (sunlit cabins bounce a lot of light)
cab_d = bpy.data.lights.new("cab", "AREA"); cab_d.energy = 60; cab_d.size = 1.2; cab_d.color = (1.0, 0.96, 0.9)
cab = link(bpy.data.objects.new("cab", cab_d)); cab.location = (0.1, -0.2, 1.3); cab.rotation_euler = (math.radians(70), 0, math.radians(180))

# ------------------------------------------------------------------ timeline (matches the script table)
T = dict(fold=1.5, thud=2.05, s3=3.5, s4=5.5, s5=7.0, s6=8.5, s7=10.5, twist=12.0, s9=13.5, petg=14.5, asa=16.5, split=18.5, friend=20.0, choice=22.5, loop=24.5)
# which mount is on the dash
vis([petg["root"], asa["root"], pla2["root"]], t_off=0)
vis(petg["root"], t_on=T["petg"], t_off=T["asa"])
vis(pla["root"], t_off=T["petg"]); vis(pla["root"], t_on=T["split"])
vis(asa["root"], t_on=T["asa"], t_off=T["split"])
vis(pla2["root"], t_off=0)
vis(asa2["root"], t_off=0); vis(asa2["root"], t_on=T["split"], t_off=T["friend"])
vis(thermo, t_off=0); vis(thermo, t_on=T["s4"], t_off=T["s5"])
vis([road, towers], t_off=0); vis([road, towers], t_on=T["asa"], t_off=T["split"])
vis(parked + [lines], t_off=T["asa"]); vis(parked + [lines], t_on=T["split"])
# PLA hero: upright, softens 1.5-2.6 s, phone drops on the dash with a thud at ~2.05 s
upright(pla, 0); upright(pla, T["fold"])
droop(pla, T["fold"], 2.4, 1.0)
slumped(pla, T["petg"] - 0.05); slumped(pla, T["split"]); slumped(pla, T["loop"] - 0.04)
upright(pla, T["loop"])
# PETG: almost holds (slight lean). ASA: rock solid.
upright(petg, T["petg"]); droop(petg, T["petg"], T["asa"], 0.12)
upright(asa, 0)
# the phone: follows the cradle while it folds, then drops flat on the dash (world-space keys)
ph = pla["phone"]
droop_end = {}
def ph_key_from_cradle(t):
    sc.frame_set(F(t)); bpy.context.view_layer.update()
    m = ph.matrix_world.copy(); return m
ph_local = ph.matrix_local.copy()
mats = [(t, None) for t in []]
follow = []
for i in range(0, 8):
    t = T["fold"] + i * 0.05
    sc.frame_set(F(t)); bpy.context.view_layer.update()
    follow.append((t, ph.matrix_world.copy()))
sc.frame_set(F(T["loop"])); bpy.context.view_layer.update(); m_loop = ph.matrix_world.copy()
sc.frame_set(1); bpy.context.view_layer.update(); m_start = ph.matrix_world.copy()
ph.parent = None
def key_world(t, m, interp=None):
    loc, rot, scl = m.decompose()
    ph.location = loc; ph.rotation_mode = "QUATERNION"; ph.rotation_quaternion = rot; ph.scale = scl
    fr = F(t)
    for path in ("location", "rotation_quaternion", "scale"): ph.keyframe_insert(path, frame=fr)
key_world(0, m_start)
for t, m in follow: key_world(t, m)
rest = Vector(at(P, 0.0, 0.12, 0.0)); rest.z = (ray_down(rest.x, rest.y, 1.10) or dz) + 0.005
lie = Matrix.Translation(rest) @ Euler((math.radians(-90), 0, math.radians(8))).to_matrix().to_4x4() @ Matrix.Diagonal((0.162, 0.162, 0.162, 1))
lie_hi = Matrix.Translation(rest + Vector((0, 0, 0.012))) @ Euler((math.radians(-84), 0, math.radians(8))).to_matrix().to_4x4() @ Matrix.Diagonal((0.162, 0.162, 0.162, 1))
key_world(T["thud"], lie); key_world(T["thud"] + 0.1, lie_hi); key_world(T["thud"] + 0.2, lie)
key_world(T["loop"] - 0.04, lie); key_world(T["loop"], m_loop); key_world(END_T, m_loop)
# time-lapse sun arc during the fold (1.5-3.5 s)
kf(sun, 0, rot=(math.radians(38), 0, math.radians(200))); kf(sun, T["fold"], rot=(math.radians(38), 0, math.radians(200)))
kf(sun, T["s3"], rot=(math.radians(28), 0, math.radians(235))); kf(sun, T["loop"] - 0.04, rot=(math.radians(28), 0, math.radians(235)))
kf(sun, T["loop"], rot=(math.radians(38), 0, math.radians(200)))
# X-ray pair: both soften; at the twist the solid one bends too
upright(x20, T["s6"]); upright(x100, T["s6"])
droop(x20, T["s7"], T["twist"], 0.55); droop(x100, T["s7"], T["twist"], 0.25)
slumped(x100, T["s9"], 0.8)
# driving: the road and towers slide toward the camera (+y) at ~60 km/h
kf(towers, T["asa"] - 0.01, loc=(0, 0, 0)); kf(towers, T["split"], loc=(0, 33.0, 0), interp="LINEAR")
for fc in fcurves(towers):
    for k in fc.keyframe_points: k.interpolation = "LINEAR"

# ------------------------------------------------------------------ camera shots (eased moves, hard cuts)
cam_d = bpy.data.cameras.new("Cam"); cam_d.sensor_width = 36; cam_d.dof.use_dof = True
cam = link(bpy.data.objects.new("Cam", cam_d)); sc.camera = cam
tgt = empty("CamTarget"); tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
cam_d.dof.focus_object = tgt
P = Vector((DX, DY, dz))              # dash mount base
def at(v, dx=0, dy=0, dz_=0): return (v[0] + dx, v[1] + dy, v[2] + dz_)
WS = Vector((WX + 0.14, -1.95, 0.78))
SHOTS = [  # t0, t1, cam_from, cam_to, tgt_from, tgt_to, lens_from, lens_to, fstop   (cabin cams stay under the windscreen/roof)
    (0.0, 1.5, at(P, -0.10, 0.36, 0.16), at(P, -0.07, 0.27, 0.13), at(P, 0, 0, 0.10), at(P, 0, 0, 0.10), 40, 46, 4.0),
    (1.5, 2.6, at(P, 0.15, 0.30, 0.20), at(P, 0.12, 0.27, 0.18), at(P, 0, 0.04, 0.07), at(P, 0, 0.06, 0.04), 36, 38, 4.5),
    (2.6, 3.5, at(P, -0.05, 0.50, 0.24), at(P, -0.04, 0.46, 0.23), at(P, 0, 0.06, 0.02), at(P, 0, 0.06, 0.02), 30, 32, 5.6),
    (3.5, 5.5, (-0.25, 0.75, 1.18), (-0.18, 0.55, 1.15), at(P, -0.1, 0, 0.05), at(P, -0.05, 0, 0.05), 28, 32, 6.0),
    (5.5, 7.0, at(P, -0.16, 0.36, 0.17), at(P, -0.15, 0.30, 0.15), at(P, -0.13, 0.09, 0.01), at(P, -0.13, 0.09, 0.01), 50, 56, 4.0),
    (7.0, 8.5, (WX + 0.25, -0.85, 1.25), (WX + 0.33, -1.0, 1.18), (WX + 0.72, -1.72, 0.92), (WX + 0.72, -1.72, 0.92), 32, 36, 5.6),
    (8.5, 10.5, (WX + 0.02, -1.20, 0.98), (WX + 0.10, -1.22, 0.97), at(WS, 0, 0, 0.15), at(WS, 0, 0, 0.15), 35, 37, 9.0),
    (10.5, 12.0, (WX + 0.14, -1.25, 0.95), (WX + 0.14, -1.30, 0.95), at(WS, 0, 0, 0.15), at(WS, 0, 0, 0.14), 35, 38, 9.0),
    (12.0, 13.5, (WX + 0.36, -1.45, 0.95), (WX + 0.34, -1.48, 0.94), at(WS, 0.16, 0, 0.15), at(WS, 0.16, 0, 0.13), 40, 44, 7.0),
    (13.5, 14.5, (WX - 0.62, -0.80, 1.20), (WX - 0.66, -0.86, 1.16), (WX - 0.70, -1.62, 0.88), (WX - 0.70, -1.62, 0.88), 24, 25, 6.0),
    (14.5, 16.5, at(P, 0.12, 0.30, 0.20), at(P, 0.09, 0.25, 0.17), at(P, 0, 0, 0.08), at(P, 0, 0, 0.08), 42, 46, 4.5),
    (16.5, 18.5, (0.02, -0.60, 1.20), (0.04, -0.63, 1.19), at(P, 0, -0.04, 0.09), at(P, 0, -0.05, 0.09), 28, 30, 6.5),
    (18.5, 20.0, at(P, -0.11, 0.42, 0.18), at(P, -0.11, 0.34, 0.16), at(P, -0.11, 0, 0.07), at(P, -0.11, 0, 0.07), 36, 40, 7.0),
    (20.0, 22.5, (DX + 0.08, -1.78, 1.32), (DX + 0.05, -1.62, 1.30), at(P, 0, 0.03, 0.05), at(P, 0, 0.03, 0.05), 50, 55, 5.6),
    (22.5, 24.5, at(P, -0.05, 0.40, 0.12), at(P, -0.04, 0.44, 0.22), at(P, 0, 0.04, 0.04), at(P, 0, 0.04, 0.03), 34, 34, 6.0),
    (24.5, END_T, at(P, -0.10, 0.36, 0.16), at(P, -0.095, 0.345, 0.155), at(P, 0, 0, 0.10), at(P, 0, 0, 0.10), 40, 41, 4.0),
]
DOF_MULT = float(os.environ.get("DOF_MULT", "2.0"))
for (t0, t1, c0, c1, g0, g1, l0, l1, fs) in SHOTS:
    for fr, c, g, l in ((F(t0), c0, g0, l0), (F(t1) - 1, c1, g1, l1)):
        cam.location = c; cam.keyframe_insert("location", frame=fr)
        tgt.location = g; tgt.keyframe_insert("location", frame=fr)
        cam_d.lens = l; cam_d.keyframe_insert("lens", frame=fr)
        cam_d.dof.aperture_fstop = fs * DOF_MULT; cam_d.dof.keyframe_insert("aperture_fstop", frame=fr)
for idb in (cam, tgt, cam_d):
    for fc in fcurves(idb):
        for k in fc.keyframe_points: k.interpolation = "BEZIER"; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
apply_vis()

# ------------------------------------------------------------------ render settings (bright, crisp)
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"
if os.environ.get("DEVICE", "CPU").upper() == "GPU":   # NVIDIA (OptiX/CUDA), AMD (HIP), Apple (Metal), Intel (oneAPI)
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind; prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == kind]
            if devs:
                for d in prefs.devices: d.use = d.type == kind
                sc.cycles.device = "GPU"; print("GPU render:", kind, [d.name for d in devs]); break
        except Exception: pass
    else: print("no GPU found, rendering on CPU")
sc.cycles.samples = {"hq": 32, "plus": 20}.get(QUALITY, 12)
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = {"hq": 0.015, "plus": 0.02}.get(QUALITY, 0.035)
sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_motion_blur = QUALITY in ("hq", "plus"); r.motion_blur_shutter = 0.35
r.resolution_x, r.resolution_y = RX, RY; r.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
sc.view_settings.exposure = float(os.environ.get("EXPOSURE", "0.35"))
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 94
r.use_persistent_data = True
json.dump({"T": T, "fps": FPS, "end": END_T, "shots": [s[:2] for s in SHOTS]}, open(os.path.join(HERE, "timeline_pla.json"), "w"))

args = sys.argv
if "--test" in args:
    for a in args[args.index("--test") + 1].split(","):
        sc.frame_set(F(float(a)))
        r.filepath = os.path.join(HERE, os.environ.get("TESTDIR", "test"), f"t_{a}.jpg")
        bpy.ops.render.render(write_still=True)
if "--render" in args:
    s0, e0 = [int(x) for x in args[args.index("--render") + 1].split("-")]
    # frame by frame: with bpy as a module, render(animation=True) does not re-evaluate the animation per frame
    # (every frame came out as frame 1), so set each frame and render a still.
    od = os.environ.get("OUTDIR", os.path.join(HERE, "frames"))
    for fr in range(s0, e0 + 1, int(os.environ.get("STEP", "1"))):
        sc.frame_set(fr)
        r.filepath = os.path.join(od, f"f_{fr:04d}.jpg")
        bpy.ops.render.render(write_still=True)
if "--anchors" in args:
    from bpy_extras.object_utils import world_to_camera_view
    parts = {"pla": "PLA_cradle", "x20": "X20_j1", "x100": "X100_j1", "thermo": "th_lcd", "petg": "PETG_cradle",
             "asa": "ASA_cradle", "asa2": "ASA2_cradle", "sp_pla": "spool_PLA", "sp_petg": "spool_PETG", "sp_asa": "spool_ASA"}
    out = {"fps": FPS, "frames": {}}
    for fr in range(1, F(END_T) + 1):
        sc.frame_set(fr); row = {}
        for k, n in parts.items():
            p = world_to_camera_view(sc, cam, bpy.data.objects[n].matrix_world.translation)
            row[k] = [round(p.x, 4), round(1 - p.y, 4), int(p.z > 0)]
        out["frames"][fr] = row
    json.dump(out, open(os.path.join(HERE, "anchors.json"), "w")); print("anchors", len(out["frames"]))
if "--save" in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "pla.blend"))
