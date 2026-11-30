"""Blender: cleans the textured Hunyuan3D-Paint 2.1 mesh, normalises it (feet on the ground, facing -Y, 1.40 m),
packs its textures into the .blend and exports the high mesh for Instant Meshes.
Usage: blender -b --python 01_prep_high.py -- <textured.obj|.glb> <out.blend> <high_for_im.obj>
"""
import bpy, bmesh, sys
from mathutils import Vector

src, out_blend, out_obj = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.lower().endswith('.glb'):
    bpy.ops.import_scene.gltf(filepath=src)
else:
    bpy.ops.wm.obj_import(filepath=src)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
if len(objs) > 1:
    bpy.ops.object.join()
hi = bpy.context.view_layer.objects.active
hi.name = 'Modelo_high'
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# drop small loose islands (marching-cubes debris)
bm = bmesh.new(); bm.from_mesh(hi.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)  # the OBJ is split along UV seams: weld first or every chart looks like an island
bm.verts.ensure_lookup_table()
seen = set(); islands = []
for v in bm.verts:
    if v.index in seen:
        continue
    stack = [v]; isl = []
    seen.add(v.index)
    while stack:
        cur = stack.pop(); isl.append(cur)
        for e in cur.link_edges:
            o = e.other_vert(cur)
            if o.index not in seen:
                seen.add(o.index); stack.append(o)
    islands.append(isl)
islands.sort(key=len, reverse=True)
keep = len(islands[0])
junk = [v for isl in islands[1:] if len(isl) < keep * 0.02 for v in isl]
print(f'islands: {len(islands)}, largest {keep} verts, removing {len(junk)} loose verts')
bmesh.ops.delete(bm, geom=junk, context='VERTS')
bm.to_mesh(hi.data); bm.free()

# orientation check: Hunyuan output imported this way faces -Y
co = [hi.matrix_world @ v.co for v in hi.data.vertices]
zmin = min(c.z for c in co); zmax = max(c.z for c in co)
head = [c for c in co if c.z > zmin + 0.80 * (zmax - zmin)]
ymin = min(c.y for c in head); ymax = max(c.y for c in head)
print('head y range', round(ymin, 3), round(ymax, 3))

# scale to 1.40 m, feet on the ground, centred in XY
h = zmax - zmin
s = 1.40 / h
hi.scale = (s, s, s)
bpy.ops.object.transform_apply(scale=True)
co = [v.co for v in hi.data.vertices]
cx = (min(c.x for c in co) + max(c.x for c in co)) / 2
cy = (min(c.y for c in co) + max(c.y for c in co)) / 2
zmin = min(c.z for c in co)
for v in hi.data.vertices:
    v.co -= Vector((cx, cy, zmin))
hi.data.update()
bpy.ops.object.shade_smooth()

bpy.ops.file.pack_all()  # Paint textures inside the .blend: relative paths break once saved elsewhere (magenta bake)
print("images:", [(i.name, i.size[:]) for i in bpy.data.images])
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True)
bpy.ops.wm.obj_export(filepath=out_obj, export_selected_objects=True, export_uv=False, export_normals=False,
                      export_materials=False, forward_axis='Y', up_axis='Z')
print('PREP_OK', len(hi.data.vertices), 'verts')
