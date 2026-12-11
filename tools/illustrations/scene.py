"""Blender (bpy) scene for one exercise: clay body mesh + equipment primitives, Cycles render with a shadow catcher.
Writes <out>.png (RGBA, accent parts in white for tinting) and <out>_acc.png (accent mask)."""
import math
import bpy, bmesh
import numpy as np

# app coords (x fwd, y up, z left) -> Blender (x, -z, y)
def B(p): p = np.asarray(p, float); return (p[0], -p[2], p[1])

MATS = {
    'body':  dict(c=(0.72, 0.71, 0.69), r=0.55, m=0.0, sss=0.04),
    'metal': dict(c=(0.10, 0.10, 0.11), r=0.32, m=0.7),
    'frame': dict(c=(0.16, 0.165, 0.17), r=0.45, m=0.3),
    'pad':   dict(c=(0.06, 0.06, 0.065), r=0.75, m=0.0),
    'acc':   dict(c=(0.80, 0.80, 0.80), r=0.5, m=0.0),
}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, d in MATS.items():
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*d['c'], 1)
        b.inputs['Roughness'].default_value = d['r']; b.inputs['Metallic'].default_value = d['m']
        if d.get('sss'):
            b.inputs['Subsurface Weight'].default_value = d['sss']
            b.inputs['Subsurface Radius'].default_value = (0.05, 0.03, 0.02)
    for n, col in (('em_white', 1.0), ('em_black', 0.0)):
        m = bpy.data.materials.new(n); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (col, col, col, 1)
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])

OBJS = []
SAMPLES = 48

def _link(obj, mat):
    obj.data.materials.append(bpy.data.materials[mat]); OBJS.append((obj, mat))
    for p in obj.data.polygons: p.use_smooth = True
    return obj

def add_body(verts, faces):
    me = bpy.data.meshes.new('body')
    me.from_pydata([B(v) for v in verts], [], [tuple(int(i) for i in f) for f in faces]); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('body', me); bpy.context.collection.objects.link(ob)
    return _link(ob, 'body')

def cyl(a, b, r, mat='metal', bevel=0.0):
    a = np.array(B(a)); b = np.array(B(b)); d = b - a; L = np.linalg.norm(d)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=L, location=tuple((a + b) / 2))
    ob = bpy.context.object
    z = np.array([0, 0, 1.0]); u = d / L; ax = np.cross(z, u); s = np.linalg.norm(ax)
    if s > 1e-8: ob.rotation_mode = 'AXIS_ANGLE'; ob.rotation_axis_angle = (math.atan2(s, z @ u), *(ax / s))
    elif z @ u < 0: ob.rotation_euler = (math.pi, 0, 0)
    if bevel: _bevel(ob, bevel)
    return _link(ob, mat)

def box(c, half, mat='frame', bevel=0.01, rot=None):
    h = np.asarray(half, float)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    ob = bpy.context.object
    for v in ob.data.vertices: v.co = (v.co.x * 2 * h[0], v.co.y * 2 * h[2], v.co.z * 2 * h[1])
    ob.location = B(c)
    if rot is not None:  # rotation about app z (pitch in the sagittal plane), degrees
        ob.rotation_euler = (0, math.radians(-rot), 0)
    if bevel: _bevel(ob, bevel)
    return _link(ob, mat)

def sph(c, r, mat='metal'):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=B(c))
    return _link(bpy.context.object, mat)

def _bevel(ob, w):
    m = ob.modifiers.new('bv', 'BEVEL'); m.width = w; m.segments = 3; m.limit_method = 'ANGLE'

def setup(cam_az=35, cam_el=14, fov=30, size=640, margin=1.26, target=None):
    sc = bpy.context.scene
    # floor shadow catcher
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); fl = bpy.context.object
    fl.is_shadow_catcher = True; fl.name = 'floor'
    # bbox of everything
    pts = []
    for ob, _ in OBJS:
        for c in ob.bound_box: pts.append(ob.matrix_world @ __import__('mathutils').Vector(c))
    P = np.array([tuple(p) for p in pts]); lo, hi = P.min(0), P.max(0)
    ctr = (lo + hi) / 2 if target is None else np.array(B(target))
    rad = np.linalg.norm(hi - lo) / 2
    az, el = math.radians(cam_az), math.radians(cam_el)
    # az 0 = looking at the figure's left side (from app +z = Blender -Y); + turns toward its front (+X)
    dirv = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)])
    dist = rad * margin / math.sin(math.radians(fov) / 2)
    cd = bpy.data.cameras.new('cam'); cd.angle = math.radians(fov)
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
    import mathutils
    from bpy_extras.object_utils import world_to_camera_view
    sc.render.resolution_x = sc.render.resolution_y = size
    for _ in range(4):
        cam.location = tuple(ctr + dirv * dist)
        cam.rotation_euler = mathutils.Vector(ctr - np.array(cam.location)).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        q = np.array([tuple(world_to_camera_view(sc, cam, p))[:2] for p in pts])
        # recentre on the projected box, then fit its larger side into 1/margin of the frame
        c2 = (q.min(0) + q.max(0)) / 2 - 0.5
        right = np.array(cam.matrix_world.to_3x3() @ mathutils.Vector((1, 0, 0)))
        upv = np.array(cam.matrix_world.to_3x3() @ mathutils.Vector((0, 1, 0)))
        span = 2 * dist * math.tan(math.radians(fov) / 2)
        ctr = ctr + right * c2[0] * span + upv * c2[1] * span
        ext = (q.max(0) - q.min(0)).max()
        dist *= ext * margin
    # lights: soft key sun from front-left-above, world ambient
    sd = bpy.data.lights.new('sun', 'SUN'); sd.energy = 1.5; sd.angle = math.radians(14)
    sun = bpy.data.objects.new('sun', sd); sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(38), 0, math.radians(-28 + cam_az))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.85, 0.86, 0.88, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.4
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    return fl

def render(out):
    sc = bpy.context.scene
    sc.render.filepath = out + '.png'; bpy.ops.render.render(write_still=True)
    # accent mask: emission white on accent parts, black elsewhere, no floor
    if any(m == 'acc' for _, m in OBJS):
        bpy.data.objects['floor'].hide_render = True
        for ob, m in OBJS: ob.data.materials[0] = bpy.data.materials['em_white' if m == 'acc' else 'em_black']
        sc.cycles.samples = 4; sc.cycles.use_denoising = False
        sc.render.image_settings.color_mode = 'BW'
        sc.render.filepath = out + '_acc.png'; bpy.ops.render.render(write_still=True)
