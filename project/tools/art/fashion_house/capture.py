"""Read the approved file. Keep the artist's edits authoritative over earlier charts."""
import bpy, sys, json, hashlib, math
from pathlib import Path
import numpy as np
from mathutils import Vector

out=Path(sys.argv[-1])
sc=bpy.context.scene
fh=next(c for c in sc.collection.children if c.name.startswith('07 |'))
frame=next(o for o in fh.all_objects if 'Frame and curtain' in o.name)
source=Path(bpy.data.filepath)
snapshot=dict(sha=hashlib.sha256(source.read_bytes()).hexdigest(),objects={})
baseline=json.loads((out.parent/'Pair-07/models.json').read_text())
for a in baseline:
    m=a['meshes'][0]
    if m['name'].endswith('Wardrobe'):continue
    o=sc.objects[m['name']]
    v=np.array(m['vertices'])
    assert np.allclose([p.co[:] for p in o.data.vertices],v[:,:3],atol=.00005)
    assert np.array_equal([f.vertices[:] for f in o.data.polygons],np.array(m['triangles'])[:,:3])
    uv=np.array([p.uv[:] for p in o.data.uv_layers['UV1'].data])
    assert np.allclose(uv,(v[:,12:14]*[2,-2]+[0,2])[[p.vertex_index for p in o.data.loops]],atol=.00002)
for o in fh.all_objects:
    if o.type!='MESH' or o.get('review_only') or o.users_collection[0].hide_render:continue
    t=o.matrix_world
    snapshot['objects'][o.name]=dict(matrix=[list(r) for r in t],asset=o.get('ae_asset'),group=o.get('ae_group'),count=len(o.data.vertices),
                                    pose=[*t.translation,math.degrees(t.to_euler().z),max(abs(x) for x in t.to_scale())])
m=frame.data
# Bake the reflection into the new geometry once. Keep the pivot of the
# artist's arbor parent for independent repositioning in both assemblies.
root=frame.parent
yaw=root.rotation_euler.z
from mathutils import Matrix
basis=Matrix.Translation(root.location)@Matrix.Rotation(yaw,4,'Z')
t=basis.inverted()@frame.matrix_world
assert t.determinant()<0
snapshot['arbor']=dict(points=[list(t@v.co) for v in m.vertices],tri=[list(f.vertices)[::-1] for f in m.polygons],
                       uv=[list(l.uv) for l in m.uv_layers['UV1'].data],pose=[*root.location,math.degrees(yaw),1])
(out/'approved.json').write_text(json.dumps(snapshot,indent=2))
sc.render.filepath=str(out/'Approved.png')
sc.cycles.samples=4
sc.render.resolution_percentage=100
bpy.ops.render.render(write_still=True)
