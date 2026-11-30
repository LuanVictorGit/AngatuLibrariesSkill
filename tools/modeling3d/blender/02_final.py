"""Blender: retopologised mesh (Instant Meshes) + UVs + PBR bake (albedo, normal, roughness/metallic) from the
Hunyuan3D-Paint 2.1 mesh, humanoid rig, animations and GLB/FBX export.
Usage: blender -b --python 02_final.py -- <high.blend> <low.obj> <out_dir> <tex_px>   (absolute paths)
MODEL3D_NO_RIG=1 skips the rig (props, objects).
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rigkit
import numpy as np

high_blend, low_obj, outdir, tex = sys.argv[sys.argv.index('--') + 1:]
tex = int(tex)
os.makedirs(outdir, exist_ok=True)
texdir = os.path.join(outdir, 'texturas'); os.makedirs(texdir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=high_blend)
hi = bpy.data.objects['Modelo_high']
bpy.ops.wm.obj_import(filepath=low_obj, forward_axis='Y', up_axis='Z')
low = [o for o in bpy.context.selected_objects if o.type == 'MESH'][0]
low.name = 'Modelo'; low.data.name = 'Modelo'
bpy.ops.object.select_all(action='DESELECT')
low.select_set(True); bpy.context.view_layer.objects.active = low
bpy.ops.object.shade_smooth()

# ---------------- UVs of the new mesh
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.6, scale_to_bounds=False)
bpy.ops.uv.pack_islands(rotate=True, margin=0.006)
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------- high mesh material (Paint 2.1 textures)
hmat = hi.active_material
if hmat is None:  # (untextured test input)
    hmat = bpy.data.materials.new('teste'); hmat.use_nodes = True; hi.data.materials.append(hmat)
nt = hmat.node_tree
imgs = {n.image.name: n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image}
print('Paint textures:', list(imgs))
def find(tag):
    for k, n in imgs.items():
        if tag in k.lower():
            return n
    return None
n_alb = next((n for k, n in imgs.items() if 'metal' not in k.lower() and 'rough' not in k.lower() and 'normal' not in k.lower()), None)
n_met = find('metal'); n_rou = find('rough')
bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None) or nt.nodes.new('ShaderNodeBsdfPrincipled')
out_node = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new('ShaderNodeOutputMaterial')
if not out_node.inputs['Surface'].links:
    nt.links.new(bsdf.outputs['BSDF'], out_node.inputs['Surface'])
emit = nt.nodes.new('ShaderNodeEmission')

# ---------------- new mesh material and images
def new_img(name, color=True):
    im = bpy.data.images.new(name, tex, tex, alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    return im
img_alb = new_img('Modelo_albedo'); img_nrm = new_img('Modelo_normal', False)
img_rou = new_img('tmp_rough', False); img_met = new_img('tmp_metal', False)
lmat = bpy.data.materials.new('Modelo_PBR'); lmat.use_nodes = True
lnt = lmat.node_tree
def principled(ntree):
    b = next((n for n in ntree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        b = ntree.nodes.new('ShaderNodeBsdfPrincipled')
        o = next((n for n in ntree.nodes if n.type == 'OUTPUT_MATERIAL'), None) or ntree.nodes.new('ShaderNodeOutputMaterial')
        ntree.links.new(b.outputs['BSDF'], o.inputs['Surface'])
    return b
lbsdf = principled(lnt)
t_alb = lnt.nodes.new('ShaderNodeTexImage'); t_alb.image = img_alb
low.data.materials.clear(); low.data.materials.append(lmat)

sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
if os.environ.get('BAKE_THREADS'):
    sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['BAKE_THREADS'])
bk = sc.render.bake
bk.use_selected_to_active = True; bk.use_cage = False
bk.cage_extrusion = 0.012; bk.max_ray_distance = 0.04; bk.margin = 12

def bake(img, btype, **kw):
    for n in lnt.nodes:
        n.select = False
    t = lnt.nodes.new('ShaderNodeTexImage'); t.image = img; t.select = True; lnt.nodes.active = t
    bpy.ops.object.select_all(action='DESELECT')
    hi.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type=btype, **kw)
    lnt.nodes.remove(t)
    print('bake', btype, img.name, 'ok', flush=True)

# albedo
bk.use_pass_direct = False; bk.use_pass_indirect = False; bk.use_pass_color = True
bake(img_alb, 'DIFFUSE', pass_filter={'COLOR'})
# normal map (high-mesh detail: seams, pockets, folds)
bake(img_nrm, 'NORMAL', normal_space='TANGENT')
# roughness / metallic through emission
def bake_channel(node, img, default):
    for l in list(out_node.inputs['Surface'].links):
        nt.links.remove(l)
    if node is not None:
        nt.links.new(node.outputs['Color'], emit.inputs['Color'])
    else:
        emit.inputs['Color'].default_value = (default, default, default, 1)
    nt.links.new(emit.outputs['Emission'], out_node.inputs['Surface'])
    bake(img, 'EMIT')
bake_channel(n_rou, img_rou, 0.85)
bake_channel(n_met, img_met, 0.0)
nt.links.new(bsdf.outputs['BSDF'], out_node.inputs['Surface'])

# pack the glTF ORM map: G = roughness, B = metallic
px_r = np.array(img_rou.pixels[:]).reshape(-1, 4)
px_m = np.array(img_met.pixels[:]).reshape(-1, 4)
orm = np.ones_like(px_r)
orm[:, 1] = np.clip(px_r[:, 0], 0.35, 1.0)   # cloth: never mirror-like
orm[:, 2] = np.clip(px_m[:, 0], 0.0, 1.0) * 0.6
img_orm = new_img('Modelo_orm', False)
img_orm.pixels = orm.ravel().tolist()

for im, fn in ((img_alb, 'albedo.png'), (img_nrm, 'normal.png'), (img_orm, 'orm.png')):
    im.filepath_raw = os.path.join(texdir, fn); im.file_format = 'PNG'; im.save()

# final material
t_nrm = lnt.nodes.new('ShaderNodeTexImage'); t_nrm.image = img_nrm
nmap = lnt.nodes.new('ShaderNodeNormalMap')
t_orm = lnt.nodes.new('ShaderNodeTexImage'); t_orm.image = img_orm
sep = lnt.nodes.new('ShaderNodeSeparateColor')
lnt.links.new(t_alb.outputs['Color'], lbsdf.inputs['Base Color'])
lnt.links.new(t_nrm.outputs['Color'], nmap.inputs['Color'])
lnt.links.new(nmap.outputs['Normal'], lbsdf.inputs['Normal'])
lnt.links.new(t_orm.outputs['Color'], sep.inputs['Color'])
lnt.links.new(sep.outputs['Green'], lbsdf.inputs['Roughness'])
lnt.links.new(sep.outputs['Blue'], lbsdf.inputs['Metallic'])
for im in (img_rou, img_met):
    bpy.data.images.remove(im)

# ---------------- only the new mesh stays in the scene
bpy.data.objects.remove(hi, do_unlink=True)

# unrigged FBX (for Mixamo / AccuRIG uploads)
bpy.ops.object.select_all(action='DESELECT'); low.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(outdir, 'modelo_sem_rig_para_mixamo.fbx'), use_selection=True,
                         path_mode='COPY', embed_textures=True, apply_scale_options='FBX_SCALE_ALL')

# ---------------- rig + animations (MODEL3D_NO_RIG=1 for props without a skeleton)
NO_RIG = os.environ.get('MODEL3D_NO_RIG') == '1'
if not NO_RIG:
    m = rigkit.measure(low)
    rig = rigkit.build_armature(m, 'Modelo_Rig')
    rigkit.bind(low, rig)
    for fn in rigkit.ANIMS:
        fn(rig, m)
    rig.animation_data.action = bpy.data.actions['Parado']
    sc.render.fps = rigkit.FPS

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(outdir, 'modelo.blend'))

bpy.ops.object.select_all(action='DESELECT'); low.select_set(True)
if not NO_RIG:
    rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(outdir, 'modelo_animado.glb'), export_format='GLB',
                          use_selection=True, export_animations=not NO_RIG, export_animation_mode='ACTIONS',
                          export_force_sampling=True, export_image_format='WEBP', export_image_quality=92,
                          export_yup=True)
bpy.ops.export_scene.fbx(filepath=os.path.join(outdir, 'modelo_animado.fbx'), use_selection=True,
                         path_mode='COPY', embed_textures=True, add_leaf_bones=False, bake_anim=not NO_RIG,
                         bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False)
print('FINAL_OK')
