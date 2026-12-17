# Blueprint-style workshop environment. exec()'d after the helpers in scene.py are defined.
# expects: mat, srgb, box, cyl, wire, empty, uv_top_project, uv_box_project, import_glb, M, ASSETS, math, os, sc
BP_MAT = globals().get("BP_MAT", "bp_drone.png")

def oak_mat():
    m = bpy.data.materials.new("oak")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 22.0, 1.0)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 1.6; wv.inputs["Distortion"].default_value = 7.0; wv.inputs["Detail"].default_value = 5
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.0; nz.inputs["Detail"].default_value = 8
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    nt.links.new(wv.outputs["Fac"], add.inputs[0]); nt.links.new(nz.outputs["Fac"], add.inputs[1])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.55
    nt.links.new(add.outputs[0], mul.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*srgb("#9c7650"), 1)
    ramp.color_ramp.elements[1].color = (*srgb("#c99f72"), 1)
    nt.links.new(mul.outputs[0], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Coat Weight"].default_value = 0.1
    return m

M["oak"] = oak_mat()
M["bp"] = mat("bpmat", (1, 1, 1), 0.7, img=BP_MAT)
M["peg"] = mat("peg", (1, 1, 1), 0.85, img="pegboard.png")
M["wall_b"] = mat("wall_b", srgb("#6d665e"), 0.9)
M["floor_b"] = mat("floor_b", srgb("#3a3a3c"), 0.6)
M["ceil"] = mat("ceil", srgb("#1c1d20"), 0.9)
M["strip"] = mat("strip", (1, 1, 1), 0.5, emit=(1, 0.98, 0.95), estr=12)
M["window"] = mat("window", (1, 1, 1), 0.5, emit=(0.85, 0.92, 1.0), estr=4)
M["metal_grey"] = mat("metal_grey", srgb("#8e9196"), 0.35, 0.8)
M["inst"] = mat("inst", srgb("#c9ccd1"), 0.45)
M["scope"] = mat("scope_scr", (0, 0, 0), 0.2, emit="img", estr=1.5, img="scope.png")
M["lap_light"] = mat("lap_light", (0, 0, 0), 0.2, emit="img", estr=1.2, img="laptop_light.png")
M["card"] = mat("card", srgb("#d8a24a"), 0.7)
handle_cols = ["#d1352b", "#f0b429", "#2b6cd1", "#1f9d55", "#222222", "#e8e8e8"]

# bench, floor, walls, ceiling
box("bench", (1.9, 0.95, 0.05), (0, 0.12, -0.025), M["oak"], bevel=0.006)
for sx in (-0.88, 0.88):
    for sy in (-0.3, 0.52):
        box("leg", (0.05, 0.05, 0.72), (sx, sy, -0.41), M["metal_grey"])
box("floor", (8, 8, 0.01), (0, 0, -0.77), M["floor_b"])
box("wall", (6, 0.05, 3.0), (0, 0.66, 0.7), M["wall_b"])
box("wall_r", (0.05, 6, 3.0), (1.35, 0, 0.7), M["wall_b"])
box("ceiling", (6, 6, 0.05), (0, 0, 1.7), M["ceil"])
for i, y in enumerate((-0.6, 0.2)):
    box(f"strip{i}", (1.4, 0.06, 0.02), (0, y, 1.66), M["strip"])
box("window", (0.02, 0.9, 0.7), (1.33, -0.3, 0.75), M["window"])

# blueprint mat
bp = box("bpmat", (0.6, 0.44, 0.002), (0, 0.0, 0.001), M["bp"])
uv_top_project(bp)

# pegboard + tools
box("pegboard", (1.1, 0.012, 0.55), (-0.25, 0.63, 0.62), M["peg"])
pb = bpy.data.objects["pegboard"]
uv_box_project(pb)
for i in range(9):
    x = -0.7 + i * 0.075
    col = srgb(handle_cols[i % len(handle_cols)])
    hm = mat(f"handle{i}", col, 0.4)
    cyl(f"sd_handle{i}", 0.011, 0.09, (x, 0.61, 0.78), hm)
    cyl(f"sd_shaft{i}", 0.003, 0.11, (x, 0.61, 0.68), M["steel"])
for i in range(4):  # pliers (simple)
    x = 0.0 + i * 0.07
    for s in (-1, 1):
        o = box(f"plier{i}{s}", (0.012, 0.01, 0.13), (x + s * 0.012, 0.61, 0.55), mat(f"plh{i}{s}", srgb(handle_cols[(i + 2) % 6]), 0.4))
        o.rotation_euler = (0, s * 0.12, 0)
for i in range(5):  # wire spools on a rod
    cyl(f"spool_w{i}", 0.035, 0.03, (-0.62 + i * 0.045, 0.6, 0.45), mat(f"spw{i}", srgb(["#d1352b", "#222222", "#f0b429", "#2b6cd1", "#1f9d55"][i]), 0.5), rot=(0, math.radians(90), 0))

# bench instruments (power supply + scope) at back left
box("psu", (0.2, 0.16, 0.1), (-0.52, 0.48, 0.05), M["inst"], bevel=0.006)
box("scope_body", (0.24, 0.16, 0.14), (-0.28, 0.5, 0.07), M["inst"], bevel=0.006)
sc_scr = box("scope_screen", (0.12, 0.002, 0.08), (-0.31, 0.419, 0.08), M["scope"])
uv_box_project(sc_scr)
for k in range(3):
    cyl(f"knob{k}", 0.008, 0.01, (-0.2 + 0.0 * k, 0.415, 0.05 + 0.03 * k), M["black"], rot=(math.radians(90), 0, 0))
    cyl(f"psuknob{k}", 0.009, 0.01, (-0.58 + 0.05 * k, 0.398, 0.04), M["black"], rot=(math.radians(90), 0, 0))

# shelving unit (Sketchfab, CC-BY jimbogies) on the floor at back right
try:
    shelf_root, _ = import_glb(os.path.join(ASSETS, "ef074447ede84a299e0e99141c2524ab", "model.glb"), 1.0, (0.72, 0.5, -0.77), 0, axis_w="x")
except Exception as ex:
    print("shelf import failed", ex)
# storage boxes on the bench back
for i in range(3):
    box(f"crate{i}", (0.14, 0.12, 0.09), (0.25 + i * 0.16, 0.5, 0.045), M["card"], bevel=0.004)

# laptop (Sketchfab, CC-BY godspeedx14) at front-left, light screen
lap_root, lap_meshes = import_glb(os.path.join(ASSETS, "4e80289a455f403fabe181211b10b98e", "model.glb"),
                                  0.34, (-0.5, 0.1, 0.0), math.radians(-90 + 30))
for o in lap_meshes:
    for i, m in enumerate(o.data.materials):
        if m and m.name.startswith("material_13"):
            o.data.materials[i] = M["lap_light"]

# lights: daylight from window + overhead strips + soft front fill
def area_l(name, loc, rot, size, energy, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = energy; l.color = color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o
area_l("win", (1.2, -0.3, 0.8), (0, math.radians(-70), 0), 1.0, 55, (0.9, 0.95, 1.0))
area_l("over", (0, 0.0, 1.5), (0, 0, 0), 1.4, 40, (1.0, 0.97, 0.92))
area_l("front", (-0.3, -1.0, 0.7), (math.radians(60), 0, math.radians(-15)), 1.2, 16, (1.0, 0.97, 0.94))
wd = bpy.data.worlds.new("World_b"); sc.world = wd; wd.use_nodes = True
wd.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.57, 0.6, 1)
wd.node_tree.nodes["Background"].inputs[1].default_value = 0.22
