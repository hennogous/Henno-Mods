"""Read the packed study back from disk and check local clearances and linings."""
import bpy
import json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sc=bpy.context.scene
w=Path(bpy.data.filepath).parent
root=next(o for o in sc.objects if o.type=='EMPTY' and o.name.startswith('Tailor '))
inv=root.matrix_world.inverted()
mesh=[o for o in sc.objects if o.type=='MESH' and not o.name.startswith('Ground ')]
files=[im for im in bpy.data.images if im.source=='FILE' and im.users]
missing=[im.name for im in files if not im.packed_file]
assert not missing,missing
assert all(o.parent==root for o in mesh)
assert not any('Hex' in o.name or 'Fashion_House' in o.name for o in mesh)
assert not any(o.data.validate(verbose=True) for o in mesh)
v=[];f=[];ids=[]
for ob in mesh:
    vs=[inv@ob.matrix_world@p.co for p in ob.data.vertices]
    ob.data.calc_loop_triangles()
    for tri in ob.data.loop_triangles:
        f.append([i+len(v) for i in tri.vertices])
        ids.append(ob.name)
    v.extend(vs)
tree=BVHTree.FromPolygons(v,f,all_triangles=True)
checks={}
def test(name,point,direction,minimum,maximum):
    p,n,i,dist=tree.ray_cast(Vector(point),Vector(direction),160)
    assert dist is not None and minimum<=dist<=maximum,(name,dist,ids[i] if i is not None else None)
    assert n.dot(Vector(direction))<0,(name,n)
    checks[name]={'surface':ids[i],'distance':round(dist,2)}
test('Upper door landing',(-23,-20,42),(0,0,-1),4.9,5.1)
test('Ground entrance',(-22,-45,15),(0,1,0),30,32)
test('Upper entrance',(-23,-23,48),(0,1,0),8,10)
test('Window through to the rear',(4,-25,23),(0,1,0),51,53)
test('Window soffit',(2,-11,19),(0,0,1),6.8,7.2)
test('Counter approach',(40,-44,10.8),(0,1,0),43.1,43.2)
test('Shop interior',(38,-26,19),(0,1,0),56,58)
test('Roof lining',(38,13.8,19),(0,0,1),22,23)
test('Shop side between tunics',(70,17,22),(-1,0,0),52,54)
test('Plaster inside gable',(40,21,35),(1,0,0),11,12)
test('Clear staff entry',(23,-21,6),(0,1,0),51,53)
# The new hanging sign crosses the old street ray. Check the original
# masonry behind it and the full street sightline beside the sign.
test('Sign edge from street',(55,-7,18),(-1,0,0),.9,1.2)
test('Stone behind sign',(45,-7,18),(-1,0,0),27.9,28.1)
test('Exposed stone return',(55,-4,18),(-1,0,0),37.9,38.1)
test('Banister tunic',(-27,-43,40),(0,1,0),12,14)
test('Banister peg',(-27,-43,49),(0,1,0),13,15)
for i in range(12):
    test('Tread '+str(i+1),(-40,-62+(i+.5)*3,40),(0,0,-1),39.56-(i+1)*36.64/12,39.72-(i+1)*36.64/12)
height=max(vv.z for vv in v)
assert 96.2<height<96.4
test('Oriel casement',(20,8.5,63.8),(-1,0,0),21.5,21.9)
test('Chimney rim',(-42,14,110),(0,0,-1),13.6,13.8)
test('Shears sign',(51.5,-22,21.5),(0,1,0),11,13)
report=dict(peak=height,packed_images=len(files),mesh_objects=len(mesh),checks=checks)
print(json.dumps(report,indent=2))
(w/'reopened.json').write_text(json.dumps(report,indent=2))



