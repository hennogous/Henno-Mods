import sys,bpy,math,json
from pathlib import Path
from mathutils import Vector
w=Path(sys.argv[sys.argv.index("--")+1])
O=w/'context'
mode=sys.argv[-1]
idx=mode[0]
src=(O/'full.py').read_text(encoding="utf-8-sig").split("def view(plan):")[0]
src=src[:src.index('names = [n for n in')]+'names=selected\n'+src[src.index('if not all(n in job'):]; selected=['CSC_TAILORS_Classical_Base_0'+idx]
if idx=='6':selected+=['CSC_TAILORS_Tailor_2','CSC_TAILORS_Fashion_House_2']
if idx in '35':selected+=['CSC_TAILORS_Tailor']
if idx in '45':selected+=['CSC_TAILORS_Fashion_House']

sys.argv=['blender','--',str(O),selected[0]]
exec(src)
# Native context is kept out of the editable file.
env=bpy.data.collections.new('Review only  /  Base '+idx);sc.collection.children.link(env)
for ob in list(sc.objects):
 if ob.type=='MESH':
  env.objects.link(ob)
  for col in list(ob.users_collection):
   if col!=env:col.objects.unlink(ob)

from mathutils import Matrix
from math import radians
import numpy as np
A="CSC_TAILORS_Textile_Workshop"
c=bpy.data.collections.new("Workshop study")
sc.collection.children.link(c)
with bpy.data.libraries.load(str(w/"Textile-Workshop-12.blend")) as (source,dest):
    dest.materials=[name for name in source.materials if name.startswith("Workshop • ")]
root=bpy.data.objects.new("Site frame",None)
sc.collection.objects.link(root)
root.location=json.loads((Path(__file__).parent/"profile.json").read_text())["origin"]
root.rotation_euler.z=radians(48)
bpy.context.view_layer.update()
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_stage import assembly
objects=assembly(w, Inspector, "Worked")
wear=[]
for ob in objects:
    if "Organic_Patch" in ob["ae_asset"]:
        wear.append(ob)
        ob.hide_render=True
    else:
        c.objects.link(ob)
        for g in list(ob.users_collection):
            if g!=c:g.objects.unlink(ob)
assert len(wear)==5
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
def tree(verts,faces):
 return BVHTree.FromPolygons(verts,faces,all_triangles=True)
def scan(idx):
 bpy.context.view_layer.update()
 inv=root.matrix_world.inverted()
 def part(o):
  mat=inv@o.matrix_world
  o.data.calc_loop_triangles()
  return [tuple(mat@v.co) for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles]
 allv=[];allf=[];ids=[]
 rack_parts=[]
 baskets=[]
 other_parts=[]
 for ob in c.all_objects:
  if ob.type!='MESH':continue
  v,f=part(ob)
  if ob.get("ae_asset") in ("CSC_TAILORS_Rugs",A+"_SailRack"):
   rack_parts.append(tree(v,f))
  else:
   part_tree=tree(v,f)
   if ob.get("ae_asset") in (A,A+"_2") and ob.name.startswith(A+"_Mesh"):
    hall=part_tree
    hall_tri=np.array(v)[f]
   other_parts.append((ob.name,part_tree))
   if ob.get("ae_asset")=="CSC_TAILORS_Basket":
    assert abs(min(point[2] for point in v))<.01
    baskets.append(part_tree)
  # Ground-conforming joints are outside the obstacle test. Only the
  # two low tread faces coincide with the animated foot plane.
  if ob.get('ae_asset') in (A,A+'_2'):
   f=[tri for tri in f if not all(-49<=v[k][0]<=-38.78 and -21.1<=v[k][1]<=2.05 and v[k][2]<.4 for k in tri)]
  allf.extend(tuple(i+len(allv) for i in tri) for tri in f);allv.extend(v)
  ids.extend([ob.name]*len(f))
 shell=tree(allv,allf)
 assert len(rack_parts)==1
 rack_hits=[name for name,other in other_parts if rack_parts[0].overlap(other)]
 print("CHECK cloth rack vs building and yard",idx,rack_hits,flush=True)
 # The back post of either rack is deliberately socketed into the
 # right-hand corner post. Reject contact beyond this single timber.
 for name,other in other_parts:
  for _,j in rack_parts[0].overlap(other):
   assert other is hall,(name,j)
   # The cap rail is longer than the post, so use the corner of
   # the actual overlap rather than the far end of that beam.
   assert np.any(np.all(abs(hall_tri[j,:,:2]-[36,-76])<3.1,axis=1)),(name,hall_tri[j])
 assert len(baskets)==2
 cotton_hits=[name for basket in baskets for name,other in other_parts
              if other is not basket and basket.overlap(other)]
 print("CHECK cotton baskets vs building and yard",idx,cotton_hits,flush=True)
 assert not cotton_hits
 results={}
 # Nearby native solids, no flat decals or Hex.
 surroundings=[]
 for ob in env.objects:
  if 'Delivery_Donkey' in ob.name:continue # animated body is tested in its sampled poses
  if ob.type!='MESH' or ob.active_material.get("card") or ob.get("review_only"):continue
  v,f=part(ob)
  vs=np.array(v)
  if vs[:,1].min()>160 or vs[:,0].min()>110 or vs[:,0].max()<-155:continue
  if ob.name.startswith(('Shrub','WR_Base','Tree_B')):print('PLANT',ob.name,vs.min(0).round(),vs.max(0).round())
  other=tree(v,f)
  hits=other.overlap(shell)
  if hits:results[ob.name]=sorted(set(ids[h[1]] for h in hits))
  surroundings.append((ob.name,other))
 print('CHECK contact with context',idx,results,flush=True)
 if idx=='2':
  (w/('check'+idx+'.json')).write_text(json.dumps(dict(context=results,rack=rack_hits,cotton=cotton_hits)))
  return
 a=np.load(w/('poses'+idx+'.npz'))
 hits={}
 for name,faces in (('body','faces'),('load','bfaces'),('stockbody','faces'),('stockload','bfaces')):
  points=a[name]-np.asarray(Matrix.Rotation(radians(-48),3,"Z")@(root.location-Vector((9,-160,0))));f=a[faces].tolist()
  for i,v in enumerate(points):
   if v[:,1].min()>155 or v[:,2].max()<0 or np.ptp(v,axis=0).max()<.1:continue
   t=tree(v.tolist(),f)
   for label,other in [('Workshop',shell)]+surroundings:
    overlaps=t.overlap(other)
    if overlaps:
     details=sorted(set(ids[h[1]] for h in overlaps)) if label=='Workshop' else []
     hits.setdefault(name+' '+label+' '+str(details),[]).append(i)
 print('CHECK path contacts',idx,[(k,len(v)) for k,v in hits.items() if not k.startswith('stock')],flush=True)
 (w/('check'+idx+'.json')).write_text(json.dumps(dict(context=results,sweep=hits,rack=rack_hits,cotton=cotton_hits)))
scan(idx)
if mode.endswith("scan"):
    sys.exit(0)
sc.cycles.samples=4
def render(title,center,delta,span,dims):
 cam.location=Vector(center)+Vector(delta)
 cam.rotation_euler=(-Vector(delta)).to_track_quat('-Z','Y').to_euler() if delta[1] else (0,0,0)
 sc.render.resolution_x,sc.render.resolution_y=dims
 cam.data.ortho_scale=span
 sc.render.filepath=str(w/(title+'.png'))
 bpy.ops.render.render(write_still=True)

if idx=="2" and mode!="2project":
    render("dry",(26,-179,36),(0,-980,834),187,(820,820))
    render("dry-plan",(27,-180,0),(0,0,900),207,(710,710))
for ob in wear:ob.hide_render=False
render("site"+idx,(0,0,16),(0,-980,834),710,(1120,900))
if idx=="2":
    render("wet",(26,-179,36),(0,-980,834),187,(820,820))
    render("wet-plan",(27,-180,0),(0,0,900),207,(710,710))
    render("gallery",(26,-179,36),(0,-1000,620),180,(1080,1080))
