# ---------------------------------------------------------------- V2 animation (exec'd from scene_b.py when --render)
# All times are seconds of the voiceover (words_v2.json). FPS from env (24 for V2).
import json
FPS = int(os.environ.get("FPS", 24)); sc.render.fps = FPS
def F(t): return int(round(t * FPS)) + 1
END_T = 80.6
sc.frame_start, sc.frame_end = 1, F(END_T)

def kf(o, t, loc=None, rot=None, scale=None):
    fr = F(t)
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=fr)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=fr)
    if scale is not None:
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; o.keyframe_insert("scale", frame=fr)

VIS = {}
def vis(o, t_on=None, t_off=None):
    for ob in [o] + list(o.children_recursive):
        if t_on is not None: VIS.setdefault(ob.name, []).append((t_on, False))
        if t_off is not None: VIS.setdefault(ob.name, []).append((t_off, True))
def apply_vis():
    for name, ev in VIS.items():
        ob = bpy.data.objects[name]; ev.sort()
        ob.hide_render = not ev[0][1]; ob.keyframe_insert("hide_render", frame=0)
        for t, hidden in ev:
            ob.hide_render = hidden; ob.keyframe_insert("hide_render", frame=F(t))

def drop(o, t, home, h=0.06, dur=0.45):
    x, y, z = home
    kf(o, t - 0.01, loc=(x, y, z + h)); kf(o, t + dur * 0.75, loc=(x, y, z))
    kf(o, t + dur * 0.88, loc=(x, y, z + h * 0.05)); kf(o, t + dur, loc=(x, y, z))

def grow(curve_obj, t0, dur=0.6):
    cu = curve_obj.data
    cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=F(t0))
    cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=F(t0 + dur))

# everything hidden until it is built
for n in ("frame", "top", "motors", "motor_wires", "esc", "bat_leads", "cap", "fc", "props", "arrows", "battery"):
    for ob in [P[n]] + list(P[n].children_recursive): ob.hide_render = False
vis(P["frame"], t_on=2.85); drop(P["frame"], 2.85, (0, 0, 0), h=0.08, dur=0.55)

# bare wire touching the carbon arm -> spark
bare = empty("bare_wire")
bw = wire("bare_red", [(0.16, -0.01, 0.03), (0.09, -0.03, 0.02), (0.05, -0.036, 0.0095)], M["wire_red"], bare, r=0.0016)
bc = wire("bare_cu", [(0.05, -0.036, 0.0095), (0.046, -0.037, 0.0093)], M["copper"], bare, r=0.0011)
spark_m = mat("spark", (1, 0.6, 0.2), 0.5, emit=(1.0, 0.55, 0.15), estr=40)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.0022, location=(0.046, -0.037, 0.0093))
spark = bpy.context.object; spark.data.materials.append(spark_m)
vis(bare, t_on=6.0, t_off=12.25); vis(spark, t_on=10.9, t_off=11.9)
kf(bare, 6.0, loc=(0.03, 0.0, 0.01)); kf(bare, 9.3, loc=(0, 0, 0))
for t, sc_ in [(10.9, 0.2), (11.0, 1.6), (11.15, 0.7), (11.3, 1.3), (11.6, 0.4), (11.85, 0.05)]:
    kf(spark, t, scale=sc_)

# motors drop onto the mounts one by one
vis(P["motors"], t_on=12.5)
for i, r_ in enumerate(motor_roots):
    home = tuple(r_.location)
    drop(r_, 12.55 + 0.3 * i, home, h=0.07)

# hero cutaway motor + long screw hitting the copper windings
for o in [hroot] + list(hroot.children_recursive): VIS.setdefault(o.name, []).extend([(15.85, False), (19.95, True)])
vis(hero_screw, t_on=15.85, t_off=19.95)
kf(hero_screw, 15.85, loc=(0.06, -0.1, 0.02)); kf(hero_screw, 17.0, loc=(0.085, -0.1, 0.02))
kf(hero_screw, 17.8, loc=(0.118, -0.1, 0.02)); kf(hero_screw, 18.0, loc=(0.116, -0.1, 0.02))
hspark = bpy.data.objects.new("hspark", spark.data); sc.collection.objects.link(hspark)
hspark.location = (0.134, -0.1, 0.02); vis(hspark, t_on=17.75, t_off=18.6)
for t, sc_ in [(17.75, 0.2), (17.85, 1.5), (18.0, 0.8), (18.2, 1.2), (18.6, 0.05)]:
    kf(hspark, t, scale=sc_)

# ESC, motor wires (3 per arm), battery leads
vis(P["esc"], t_on=20.7); drop(P["esc"], 20.7, (0, 0, 0), h=0.06)
vis(P["motor_wires"], t_on=24.3)
for k, o in enumerate(P["motor_wires"].children): grow(o, 24.3 + 0.08 * (k % 6), 0.7)
vis(P["bat_leads"], t_on=24.7)
for o in P["bat_leads"].children:
    if o.type == "CURVE": grow(o, 24.7, 0.8)
xt60 = bpy.data.objects["xt60"]; vis(xt60, t_on=25.3)

# capacitor
vis(P["cap"], t_on=28.1); drop(P["cap"], 28.1, (0, 0, 0), h=0.05)

# flight controller + gyro rings
vis(P["fc"], t_on=34.1); drop(P["fc"], 34.1, (0, 0, 0), h=0.06)
ring_m = mat("ring", (1, 1, 1), 0.4, emit=(1, 1, 1), estr=4)
rings = []
for i, rot in enumerate([(0, 0, 0), (math.radians(90), 0, 0), (0, math.radians(90), 0)]):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.13 - 0.012 * i, minor_radius=0.0011, location=(0, 0, 0.03), rotation=rot)
    rg = bpy.context.object; rg.data.materials.append(ring_m); rings.append(rg)
    vis(rg, t_on=36.3 + 0.15 * i, t_off=40.6)
    kf(rg, 36.3, rot=rot)
    kf(rg, 40.6, rot=(rot[0] + (0.0 if i else 0), rot[1], rot[2] + math.radians(160 * (1 if i % 2 else -1))))

# "which way is forward" arrow, then the drone flips
fwd = empty("fwd_arrow", (0, 0, 0.034))
box("fwd_shaft", (0.006, 0.05, 0.0015), (0, 0.0, 0), ring_m, fwd)
bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.012, depth=0.0015, location=(0, 0.032, 0))
tip = bpy.context.object; tip.data.materials.append(ring_m); tip.parent = fwd; tip.rotation_euler = (0, 0, math.radians(90))
vis(fwd, t_on=42.4, t_off=45.6)
kf(D, 40.6, loc=(0, 0, 0), rot=(0, 0, 0)); kf(D, 44.7, loc=(0, 0, 0), rot=(0, 0, 0))
kf(D, 45.05, loc=(0, -0.02, 0.07), rot=(math.radians(-110), 0, 0))
kf(D, 45.55, loc=(0, -0.05, 0.05), rot=(math.radians(-185), 0, math.radians(15)))
kf(D, 45.6, loc=(0, 0, 0), rot=(0, 0, 0))

# propellers drop on, rotation arrows, spin
vis(P["props"], t_on=45.95)
props = [bpy.data.objects[f"prop{i}"] for i in range(4)]
for i, pr_ in enumerate(props):
    home = tuple(pr_.location); r0 = tuple(pr_.rotation_euler)
    drop(pr_, 45.95 + 0.22 * i, home, h=0.05)
    ccw = i in (1, 2)
    kf(pr_, 52.6, rot=r0)
    kf(pr_, 57.3, rot=(r0[0], r0[1], r0[2] + (1 if ccw else -1) * 2 * math.pi * 7))
    kf(pr_, 72.8, rot=(r0[0], r0[1], r0[2] + (1 if ccw else -1) * 2 * math.pi * 7))
    kf(pr_, 80.6, rot=(r0[0], r0[1], r0[2] + (1 if ccw else -1) * 2 * math.pi * 4 + (1 if ccw else -1) * 2 * math.pi * 7))
for i, a in enumerate(P["arrows"].children):
    pass
vis(P["arrows"], t_on=49.0, t_off=57.3)

# battery + top plate
vis(P["top"], t_on=57.35); drop(P["top"], 57.35, (0, 0, 0), h=0.05, dur=0.35)
vis(P["battery"], t_on=57.6)
kf(P["battery"], 57.59, loc=(0, 0, 0.09)); kf(P["battery"], 58.1, loc=(0, 0, 0)); kf(P["battery"], 58.2, loc=(0, 0, 0.002)); kf(P["battery"], 58.3, loc=(0, 0, 0))

# multimeter probes touching the XT60
probes = empty("probes")
for k, (col, dx) in enumerate(((M["wire_red"], -0.004), (M["wire_blk"], 0.004))):
    pe = empty(f"probe{k}", (dx, -0.118, 0.012), probes)
    pe.rotation_euler = (math.radians(-35), math.radians(25 * (1 if k else -1)), 0)
    cyl(f"probe_body{k}", 0.0035, 0.06, (0, 0, 0.034), col, parent=pe)
    cyl(f"probe_tip{k}", 0.0009, 0.012, (0, 0, -0.001), M["steel"], parent=pe)
vis(probes, t_on=62.8, t_off=66.2)
kf(probes, 62.8, loc=(0, -0.03, 0.03)); kf(probes, 63.6, loc=(0, 0, 0))

# transmitter slides onto the mat
tx = empty("transmitter", (0.2, -0.14, 0.0))
box("tx_body", (0.15, 0.085, 0.03), (0, 0, 0.016), M["inst"], tx, bevel=0.01)
for sx in (-1, 1):
    cyl(f"tx_gimbal{sx}", 0.014, 0.004, (sx * 0.042, -0.005, 0.032), M["black"], parent=tx)
    cyl(f"tx_stick{sx}", 0.0025, 0.022, (sx * 0.042, -0.005, 0.043), M["black"], parent=tx)
    cyl(f"tx_cap{sx}", 0.0045, 0.004, (sx * 0.042, -0.005, 0.055), M["black"], parent=tx)
box("tx_screen", (0.04, 0.02, 0.002), (0, 0.022, 0.032), M["scope"], tx)
cyl("tx_ant", 0.003, 0.06, (0.05, 0.04, 0.05), M["black"], rot=(math.radians(-20), 0, 0), parent=tx)
tx.rotation_euler = (0, 0, math.radians(-20))
vis(tx, t_on=69.3)
kf(tx, 69.3, loc=(0.45, -0.2, 0.0)); kf(tx, 70.0, loc=(0.2, -0.14, 0.0))
apply_vis()

# ---- camera shots: (t0, t1, cam_from, cam_to, tgt_from, tgt_to, lens0, lens1, fstop)
SHOTS = [
    (0.0, 2.35, (-0.30, -0.95, 0.55), (-0.18, -0.70, 0.40), (0, 0.15, 0.05), (0, 0.05, 0.02), 26, 28, 8),
    (2.35, 6.0, (0.24, -0.32, 0.30), (0.16, -0.24, 0.21), (0, 0, 0.01), (0, 0, 0.01), 35, 35, 6),
    (6.0, 12.2, (0.13, -0.125, 0.055), (0.11, -0.105, 0.045), (0.045, -0.038, 0.008), (0.046, -0.037, 0.009), 45, 45, 6.5),
    (12.2, 15.85, (0.0, -0.31, 0.31), (0.05, -0.26, 0.24), (0, 0, 0.01), (0, 0, 0.012), 32, 32, 7),
    (15.85, 19.95, (0.25, -0.21, 0.075), (0.225, -0.175, 0.062), (0.15, -0.1, 0.022), (0.155, -0.1, 0.022), 50, 50, 5),
    (19.95, 27.6, (0.13, -0.17, 0.15), (0.08, -0.13, 0.11), (0, 0, 0.012), (0, -0.01, 0.012), 40, 40, 5),
    (27.6, 33.7, (0.07, -0.135, 0.065), (0.05, -0.115, 0.055), (0, -0.03, 0.008), (0, -0.026, 0.01), 40, 40, 6.5),
    (33.7, 40.6, (-0.19, -0.23, 0.21), (-0.14, -0.18, 0.16), (0, 0, 0.025), (0, 0, 0.025), 35, 35, 6),
    (40.6, 45.6, (0.0, -0.11, 0.42), (0.0, -0.08, 0.34), (0, 0, 0.03), (0, 0, 0.03), 30, 30, 9),
    (45.6, 48.7, (0.21, -0.21, 0.13), (0.15, -0.16, 0.10), (0, 0, 0.025), (0, 0, 0.025), 35, 35, 6),
    (48.7, 57.3, (0.0, -0.012, 0.60), (0.0, -0.006, 0.52), (0, 0, 0), (0, 0, 0), 30, 30, 11),
    (57.3, 62.8, (0.18, -0.26, 0.095), (0.13, -0.21, 0.075), (0, 0, 0.045), (0, 0, 0.042), 35, 35, 6.5),
    (62.8, 66.2, (0.05, -0.165, 0.042), (0.04, -0.148, 0.035), (0, -0.108, 0.006), (0, -0.108, 0.006), 50, 50, 4),
    (66.2, 72.8, (-0.10, -0.46, 0.31), (-0.05, -0.38, 0.24), (0.05, -0.03, 0.02), (0.07, -0.05, 0.02), 30, 30, 8),
    (72.8, END_T, (0.0, -0.50, 0.32), (-0.26, -1.08, 0.64), (0, 0, 0.03), (0, 0.22, 0.16), 32, 26, 8),
]
for (t0, t1, c0, c1, g0, g1, l0, l1, fs) in SHOTS:
    for fr, c, g, l in ((F(t0), c0, g0, l0), (F(t1) - 1, c1, g1, l1)):
        cam.location = c; cam.keyframe_insert("location", frame=fr)
        tgt.location = g; tgt.keyframe_insert("location", frame=fr)
        cam_d.lens = l; cam_d.keyframe_insert("lens", frame=fr)
        cam_d.dof.aperture_fstop = fs; cam_d.dof.keyframe_insert("aperture_fstop", frame=fr)
# subtle handheld drift
try:
    from bpy_extras import anim_utils
    ad = tgt.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        if fc.data_path == "location":
            n = fc.modifiers.new("NOISE"); n.strength = 0.0012; n.scale = 45
except Exception as ex:
    print("noise skipped", ex)
sc.cycles.samples = 12
sc.cycles.adaptive_threshold = 0.04
sc.render.use_persistent_data = True
json.dump({"shots": [s[:2] for s in SHOTS], "fps": FPS, "end": END_T}, open(os.path.join(HERE, "timeline_v2.json"), "w"))
