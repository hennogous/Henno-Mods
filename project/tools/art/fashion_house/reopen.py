"""Check the packed Blender review and its relationship to the saved neighbours."""
import bpy
import json
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np

stage=Path(bpy.data.filepath).parent
sc=bpy.context.scene
objects=[]
for m in json.loads((stage/'models.json').read_text()):
    obj=sc.objects[m['asset_id']]
    objects.append(obj)
    data=m['meshes'][0]
    assert len(obj.data.vertices)==len(data['vertices'])
    assert len(obj.data.polygons)==len(data['triangles'])
    assert len(obj.data.uv_layers)==3
    if bpy.data.filepath.endswith('States.blend'):
        for j,loop in enumerate(obj.data.loops):
            v=data['vertices'][loop.vertex_index]
            assert np.allclose(obj.data.uv_layers['UV2'].data[j].uv,[v[14]*2,2-v[15]*2])
    assert all(obj.vertex_groups['Bone'].weight(v.index)==1 for v in obj.data.vertices)
    assert obj.active_material.use_backface_culling
    print(obj.name,len(obj.data.vertices))
images={n.image for n in objects[0].active_material.node_tree.nodes if n.type=='TEX_IMAGE'}
assert len(images)==(4 if Path(bpy.data.filepath).stem=='Test' else 5) and all(im.packed_file for im in images)
print('Packed',sorted(i.name for i in images))
def geom(o):
    xyz=np.array([o.matrix_world@p.co for p in o.data.vertices])
    return xyz.min(0),xyz.max(0),BVHTree.FromPolygons(xyz.tolist(),[list(f.vertices) for f in o.data.polygons])
def contact(a,b):
    return not ((a[0]>b[1]).any() or (b[0]>a[1]).any()) and bool(a[2].overlap(b[2]))
hero=[geom(o) for o in objects]
hits=[]
for i,h in enumerate(hero):
    for j in range(i):
        if contact(h,hero[j]):
            hits.append((objects[i].name,objects[j].name))
for o in sc.objects:
    if any(c.hide_render for c in o.users_collection):continue
    if o.type!='MESH' or o in objects or o.get('review_only') or 'Pantry Hex' in o.name or 'Hex edge' in o.name:
        continue
    if not o.active_material or o.active_material.get('card'):continue
    body=geom(o)
    for i,h in enumerate(hero):
        if contact(h,body):
            hits.append((objects[i].name,o.name))
print('Site contacts',hits)
assert len(hits)==int(stage.name=='Service') and all('Wardrobe' in x and 'Coach' in y for x,y in hits)
print('Ground',[(o.name,round(float(h[0][2]),2)) for o,h in zip(objects,hero)])
assert all(h[0][2]<0 for o,h in zip(objects,hero) if not o.name.endswith('Wardrobe'))
for coach in [o for o in sc.objects if o.get('ae_semantic_path','').startswith('Coach ')]:
    geo=geom(coach)
    colliders=[o.name for o in sc.objects if o.type=='MESH' and o!=coach and not any(c.hide_render for c in o.users_collection) and not o.get('review_only') and o.active_material and not o.active_material.get('card') and contact(geo,geom(o))]
    print(coach.get('ae_semantic_path'),geo[0],geo[1],colliders)
