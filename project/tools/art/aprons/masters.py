"""Blender background import of the six receivers in their original local frames."""
import bpy
import json
from pathlib import Path
import sys
import numpy as np

out = Path(sys.argv[sys.argv.index('--')+1]).resolve()
models = json.loads((out/'models.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0

material = bpy.data.materials.new('CSC_ALL_Decals')
material.use_nodes = True
nodes = material.node_tree.nodes
shader = nodes.get('Principled BSDF')
for channel in 'BH':
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(out/f'CSC_ALL_Decals_{channel}.png'))
    tex.image.pack()
    if channel == 'B':
        tex.location = (-620,290)
        for src,dst in [('Color','Base Color'),('Alpha','Alpha')]:
            material.node_tree.links.new(tex.outputs[src],shader.inputs[dst])
    else:
        tex.location = (-620,-60)
        tex.image.colorspace_settings.name = 'Non-Color'
        tex.label = 'Linear terrain height in game'

for i,(key,data) in enumerate(models.items()):
    # One scene per footprint. Avoid translating the two older local frames.
    scene = bpy.data.scenes.new(key) if i else bpy.context.scene
    scene.name = key
    m, = data['meshes']
    vertices = m['vertices']
    mesh = bpy.data.meshes.new(key)
    mesh.from_pydata([v[:3] for v in vertices],[],[f[:3] for f in m['triangles']])
    mesh.materials.append(material)
    for start in [12,14,16]:
        layer = mesh.uv_layers.new(name='UV'+str((start-10)//2))
        for loop in mesh.loops:
            v = vertices[loop.vertex_index]
            layer.data[loop.index].uv = (v[start],1-v[start+1])
    mesh.uv_layers.active_index = 0
    mesh.update()
    obj = bpy.data.objects.new(key,mesh)
    obj['model'] = data['asset_id']
    obj['group'] = m['materials'][0]['name']
    obj['mesh'] = m['name']
    scene.collection.objects.link(obj)
    scene.cursor.location = np.mean(np.array(vertices)[:,:3],axis=0)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.shading.color_type = 'TEXTURE'
            view.shading.light = 'FLAT'
            view.region_3d.view_rotation = (1,0,0,0)
            view.region_3d.view_perspective = 'ORTHO'
            view.region_3d.view_distance = 330
            view.overlay.show_overlays = False
file = str(out/'CSC_ALL_Decals.blend')
bpy.ops.wm.save_as_mainfile(filepath=file,compress=True)
bpy.ops.wm.open_mainfile(filepath=file)
for key,data in models.items():
    obj, = bpy.data.scenes[key].objects
    mesh = obj.data
    source = np.array(data['meshes'][0]['vertices'])
    assert np.allclose([v.co[:] for v in mesh.vertices],source[:,:3],atol=.00005)
    assert len(mesh.uv_layers)==3
    for i,layer in enumerate(mesh.uv_layers):
        idx = [l.vertex_index for l in mesh.loops]
        uv = np.array([d.uv[:] for d in layer.data])
        uv[:,1] = 1-uv[:,1]
        assert np.allclose(uv,source[idx,12+2*i:14+2*i],atol=.00001)
    print('Reopened',key,len(mesh.vertices),'vertices, three matching UV sets')
assert sum(1 for im in bpy.data.images if im.packed_file) == 2
