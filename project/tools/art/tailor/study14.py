"""Study 14. Blender preview on the assembled Pair 13 district. No export.
blender -b --factory-startup --python study14.py -- <assembled> <output> <maps> [14D] [draft|check] service|standard 03|05|06
"""
from pathlib import Path
import sys
S=Path(sys.argv[sys.argv.index('--')+2])
maps=Path(sys.argv[sys.argv.index('--')+3])
here=Path(__file__).with_name('review.py')
__file__=str(here)
alt=sys.argv[-2]=='service'
src=here.read_text(encoding="utf-8").split("    v=[];f=[];ids=[]")[0].replace("if assembled and asset!=layout","if alt and asset!=layout")
exec(compile(src,str(here),"exec"))
house=Matrix.Translation((-160,-37,0))@Matrix.Rotation(radians(15),4,'Z')
local=house.inverted()
prefix='Sacristan' if alt else 'Standard'
single='14D' in sys.argv
sc['stage']=('14D' if single else '14C')+' / '+prefix+' / design review only'
root.hide_set(True)
bpy.context.view_layer.update()

import bmesh
from collections import defaultdict
district=W
W=S
draft='draft' in sys.argv
check='check' in sys.argv
sc.cycles.samples=2 if draft else 4
# Separate groups with independent toggles. Work in the same frame as the standing house.
regions=json.loads((maps/'regions.json').read_text())['regions']
atlas=bpy.data.images.load(str(maps/('B_2.png' if alt else 'B.png')))
painted=bpy.data.materials.new('14 | Tailor painted atlas')
painted.use_nodes=True
nt=painted.node_tree
tex=nt.nodes.new("ShaderNodeTexImage")
tex.image=atlas
shader=nt.nodes['Principled BSDF']
shader.inputs['Roughness'].default_value=.79
shader.inputs['Specular IOR Level'].default_value=.23
nt.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
# The deep purple lining of the painted badge, clear of the scissors.
extra={'silk':(316,327,326,350),'velvet':(392,431,412,453)}
study=collection('14   |   Gable, canopy and Service')
unit=Matrix.Identity(4)
faces=defaultdict(list)
def panel(key,points,uv=None):
    if uv is None:uv=[(0,1),(1,1),(1,0),(0,0)]
    if key in extra:l,t,r,b=[v/512 for v in extra[key]]
    else:l,t,r,b=regions[key][1]
    faces[label].append(([unit@Vector(p) for p in points],[(l+(r-l)*x,1-t-(b-t)*y) for x,y in uv]))
def beam(a,b,w,key='wood',depth=None):
    a,b=Vector(a),Vector(b)
    v=(b-a).normalized()
    u=v.cross(Vector((0,0,1) if abs(v.z)<.99 else (1,0,0))).normalized()
    n=v.cross(u)
    d=depth or w
    q=[(u*i*w+n*j*d)*.5 for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for i,j in [(-1,0),(0,1),(1,2),(2,3)]:
        panel(key,[a+q[j],b+q[j],b+q[i],a+q[i]])
    for p,r in [(a,q[::-1]),(b,q)]:panel(key,[p+k for k in r])
def finial(x,y,z,k):
    tiers=[(2.5,0),(1.6,2.4),(2.32,4.4),(.28,8.7)]
    for i,(r,h) in enumerate(tiers[:-1]):
        def ring(j):
            rad,height=tiers[j]
            return [(x+rad*k*cos(a*pi/3),y+rad*k*sin(a*pi/3),z+height*k) for a in range(6)]
        a,b=ring(i),ring(i+1)
        for j in range(6):panel('wood' if i==0 else 'brass',[a[j-1],a[j],b[j],b[j-1]])
    panel('brass',ring(3),[(.5,.5)]*6)
def trim(lines):
    # Set grain along the actual curve with no transverse wood on the returns.
    lengths=[0]
    for a,b in zip(lines,lines[1:]):lengths.append(lengths[-1]+(Vector(a[0])-Vector(b[0])).length)
    for i,(a,b) in enumerate(zip(lines,lines[1:])):
        p,q=lengths[i]/lengths[-1],lengths[i+1]/lengths[-1]
        for j in range(4):
            panel('wood',[a[j-1],b[j-1],b[j],a[j]],[(p,1),(q,1),(q,0),(p,0)])
    panel('wood',lines[-1][::-1])
cx=-6.5
label='14.1  |  Swept oak bargeboards'
for y,end in [(-21.45,-1),(33.7153,1)]:
    for side in (-1,1):
        rail=[]
        for d,high,low in [(0,94.0,88.25),(13,79.05,73.43),(21,72.05,67.18),(25,70.05,65.8),(29.3,69.25,64.7),(31.6,69.82,64.4)]:
            x=cx+d*side
            row=[(x,y+end*j,h) for j,h in [(1.68,low),(1.68,high),(-1.85,high),(-1.85,low)]]
            rail.append(row if side*end<0 else row[::-1])
        trim(rail)
    finial(cx,y,92.9,1 if end<0 else .83)
# The wing gables expose the same timber at a lighter weight.
for x,y,out,run,top,seat in [(55.95,2,1,17,44,32),(-61.15,11.2653,-1,19,45,34)]:
    for side in (-1,1):
        rail=[]
        for d,z in [(0,top+2.6),(.64*run,seat+5.5),(run+2.7,seat+1.6),(run+3.7,seat+1.68)]:
            row=[(x+out*j,y+d*side,h) for j,h in [(1,z-3.1),(1,z),(-1.4,z),(-1.4,z-3.1)]]
            rail.append(row if out*side>0 else row[::-1])
        trim(rail)
label='14.2  |  Guild hex'
def hexagon(r,y):
    return [(cx+r*cos(i*pi/3+pi/2),y,75.45+r*sin(i*pi/3+pi/2)) for i in range(6)]
a,b=hexagon(7.05,-21.45),hexagon(7.05,-19.05)
panel('sign',a,[(.5+(x-cx)/12.44,.5-(z-75.45)/14.23) for x,y,z in a])
for i in range(6):panel('brass',[a[i-1],b[i-1],b[i],a[i]])
# Replace the little swinging sign and both arms on a separate copy of the native mesh.
original=next(o for o in walls.objects if o.name.startswith('Standing'))
revised=original.copy()
revised.data=original.data.copy()
study.objects.link(revised)
revised.name='14.0  |  Standing, original hanger and upper flue removed'
bm=bmesh.new()
bm.from_mesh(revised.data)
def hanger(f):
    v=np.asarray([local@original.matrix_world@x.co for x in f.verts])
    x,y,z=v.T
    return x.min()>47 and (y.max()<-25 or (y.min()<-26 and z.min()>28.6 and z.max()<30))
def flue(f):
    v=np.asarray([local@original.matrix_world@x.co for x in f.verts])
    return v[:,2].min()>69.9 and (np.abs(v[:,:2]-[7,19])<5.85).all()
bmesh.ops.delete(bm,geom=[f for f in bm.faces if hanger(f) or flue(f)],context='FACES')
if single:
    # Bounds from study09.bay(LEFT, 6, -90, 48.5), including both corbels
    # and the hood. Require every corner inside so the long eave stays intact.
    west=[]
    wall=[]
    for f in bm.faces:
        p=np.array([local@original.matrix_world@v.co for v in f.verts])
        if (p>=[-40.68,-5.65,41.9]).all() and (p<=[-30.12,17.65,67.13]).all():
            west.append(f)
        elif np.allclose(p[:,0],-31,atol=.02) and np.ptp(p[:,1])>48 and p[:,2].min()>36.9:
            wall.append(f)
    assert len(wall)==2 and len(west)>20,(len(wall),len(west))
    print('Left bay removed',len(west),'triangles')
    bmesh.ops.delete(bm,geom=west+wall,context='FACES')
    # Reset the full panel to the same painted frame as the opposite wall.
    # The native AO and room masks still describe the former projecting bay.
    label='14.8  |  West wall without bay'
    back=-18+44*43*1.25/49
    panel('frame',[(-31,back,37),(-31,-18,37),(-31,-18,66),(-31,back,66)])
# Draw the sample garment forward to the shaded lip of the canopy.
offset=original.matrix_world.inverted()@house
for v in bm.verts:
    x,y,z=local@original.matrix_world@v.co
    if 25<x<41 and -23<y<-16.45 and 15.55<z<30.7:
        v.co+=offset.to_3x3()@Vector((0,-2.08,-1.38))
bm.to_mesh(revised.data)
bm.free()
label='14.3  |  Veranda'
def valance(left,right,y,h,count):
    step=(right-left)/count
    for i in range(count):
        x=left+i*step
        panel('silk',[(x,y,h-1.6),(x+step*.5,y,h-2.34),(x+step,y,h-1.6),(x+step,y,h),(x,y,h)],[(0,.8),(.5,1),(1,.8),(1,0),(0,0)])
        panel('brass',[(x+step*.5-.88,y-.12,h-1.4),(x+step*.5,y-.18,h-3.94),(x+step*.5+.88,y-.12,h-1.4)],[(0,0),(.5,1),(1,0)])
def veranda():
    left,right=20,54.6
    for x in (21.5,52.4):
        beam((x,-14,23.3),(x,-21.95,30.13),1.32)
    beam((left-.5,-22.05,30.24),(right+.5,-22.05,30.24),1.08)
    path=[(-16,32.45),(-19.1,31.25),(-22.68,30.92)]
    for (y,z),(yy,zz) in zip(path,path[1:]):
        panel('silk',[(left,yy,zz),(right,yy,zz),(right,y,z),(left,y,z)])
    valance(left,right,-22.68,30.93,7)
veranda()
label='14.6  |  Shouldered stone flue'
# Keep the original shaft through the lower floors. The wide part starts
# inside the attic and shoulders in above the upslope flashing.
def ring(r,z):
    return [Vector((7+i*r,19+j*r,z)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def stack(key,first,last,v0,v1):
    a,b=ring(*first),ring(*last)
    for i in range(4):
        u=.15+(i%2)*.34
        panel(key,[a[i-1],a[i],b[i],b[i-1]],[(u,v0),(u+.33,v0),(u+.33,v1),(u,v1)])
stack('stone',(4,70),(6.22,71.2),.97,.91)
stack('stone',(6.22,71.2),(6.22,82.6),.91,.56)
stack('stone',(6.22,82.6),(4.36,88.4),.56,.36)
stack('stone',(4.36,88.4),(6.12,90),.36,.27)
stack('stone',(6.12,90),(6.12,92.4),.27,.18)
stack('stone',(6.12,92.4),(3.85,92.4),.18,.075)
stack('iron',(3.85,92.4),(3.85,90.2),.06,.53)
panel('iron',ring(3.85,90.2),[(.06,.91),(.79,.91),(.79,.65),(.06,.65)])
# Face each dormer down its own pitch. Ease the eastern one forward for the chimney.
dormers=[(-1,3,'14.4  |  West dormer')]
if not single:
    dormers.append((1,0,'14.7  |  East dormer'))
for side,y,name in dormers:
    label=name
    unit=Matrix.Translation((cx+side*25,y,0))@Matrix.Rotation(radians(side*90),4,'Z')
    panel('window',[(-4.9,0,69.65),(4.9,0,69.65),(4.9,0,79.85),(-4.9,0,79.85)])
    panel('plaster',[(-6,.22,79.1),(6,.22,79.1),(0,.22,85.6)],[(0,1),(1,1),(.5,0)])
    beam((-6.15,0,69.65),(6.15,0,69.65),1.55)
    beam((-6,0,79.65),(6,0,79.65),1.3)
    for i in (-1,1):
        x=5.56*i
        beam((x,0,70),(x,0,79.8),1.55)
        panel('frame',[(x,0,69),(x,12,69),(x,12,79.45),(x,0,79.45)][::i])
        beam((0,-.9,86),(7.7*i,-.9,78.55),1.8)
        panel('tile',[(0,-1.02,87),(i*7.9,-1.02,79.25),(i*7.9,13,79.25),(0,19.5,87)][::i],[(0,0),(0,.25),(.27,.25),(.39,0)][::i])
        beam((7.7*i,-.87,78.6),(7.7*i,13,78.6),1.34)
    beam((0,-1.56,86.88),(0,19,86.88),1.94,'ridge')
label='14.5  |  Sacristan order kiosk'
if alt:
    stall=Matrix.Translation((69,-78,0))@Matrix.Rotation(radians(-32),4,'Z')
    unit=stall
    for x in (-9.8,9.8):
        for y in (-9.8,9.8):beam((x,y,-.4),(x,y,25),2.08)
    for i in range(4):
        unit=stall@Matrix.Rotation(radians(i*90),4,'Z')
        if i!=2:
            panel('frame',[(-9,-9.6,0),(9,-9.6,0),(9,-9.6,9),(-9,-9.6,9)])
            beam((-10,-9.85,.78),(10,-9.85,.78),1.6)
            # Stop the side runs at the inner edge of the continuous front counter.
            start=-4.77 if i==1 else -11.4
            end=4.77 if i==3 else 11.4
            beam((start,-8.25,9.24),(end,-8.25,9.24),6.95,'wood',1.5)
        beam((-11,-10,23.65),(11,-10,23.65),1.9)
        valance(-13.1,13.1,-13.1,24.76,5)
        beam((-13.56,-13.1,24.64),(13.56,-13.1,24.64),1.26)
        for r,z,r2,z2,v,t in [(13.61,25.24,7.23,29.3,.44,.28),(7.23,29.3,.75,39.52,.28,.015)]:
            panel('tile',[(-r,-r,z),(r,-r,z),(r2,-r2,z2),(-r2,-r2,z2)],[(.5-r/51,v),(.5+r/51,v),(.5+r2/51,t),(.5-r2/51,t)])
        beam((-13.4,-13.4,25.2),(-7.23,-7.23,29.46),1.09,'ridge')
        beam((-7.23,-7.23,29.46),(-.42,-.42,39.72),1.06,'ridge')
    unit=stall
    finial(0,0,38.52,.68)
    beam((-8,-8,11.44),(-.15,-8,11.44),5.41,'cream',3)
    beam((-7.7,-8,14.22),(-.35,-8,14.22),5.24,'folds',2.8)
    beam((7.9,-4,11.64),(7.9,4,11.64),5.52,'cream',3.4)
    beam((-8,5,10),(-8,5,19.5),4.3,'teal')
    beam((-8,.1,10),(-8,.1,18),4.28,'folds')
    panel('folds',[(1,-12,4.4),(7.8,-12,4.4),(7.8,-12,10.4),(1,-12,10.4)])
    panel('velvet',[(1,-12,10.4),(7.8,-12,10.4),(7.8,-5,10.4),(1,-5,10.4)])
    panel('boards',[(-10,-10,.38),(10,-10,.38),(10,10,.38),(-10,10,.38)])
parts={}
for name,rows in faces.items():
    vertices=[];polys=[];uv=[]
    for pts,coords in rows:
        polys.append(list(range(len(vertices),len(vertices)+len(pts))))
        vertices.extend(pts);uv.extend(coords)
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],polys)
    layer=data.uv_layers.new(name='UVMap')
    for loop in data.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
    data.materials.append(painted)
    ob=bpy.data.objects.new(name,data)
    study.objects.link(ob)
    ob.matrix_world=house
    parts[name[:4]]=ob
bpy.context.view_layer.update()
def visible(ob,show):
    ob.hide_render=not show
    ob.hide_set(not show)
def version(change,dormer=True):
    visible(original,not change)
    visible(revised,change)
    for key,o in parts.items():visible(o,change and (dormer or key not in ('14.4','14.7')))
def audit():
    contacts={}
    for key,ob in parts.items():
        vs,fs=geometry(ob)
        target=tree(vs,fs)
        hits=[]
        for other in inspect.objects:
            if other.active_material.get("card") or 'Donkey' in other.name:continue
            if other==original and key!='14.5':continue
            if target.overlap(tree(*geometry(other))):hits.append(other.name)
        contacts[key]=hits
    if alt:
        poses=np.load(district/('poses'+mode[-1]+'.npz'))
        target=tree(*geometry(parts['14.5']))
        for key,tri in [('body','faces'),('load','bfaces')]:
            p=poses[key]@np.array(Matrix.Rotation(radians(48),3,'Z')).T+[9,-160,0]
            box=np.array(geometry(parts['14.5'])[0])
            pick=np.where(((p.max(1)>=box.min(0))&(p.min(1)<=box.max(0))).all(1))[0]
            hits=[int(i) for i in pick if target.overlap(tree(p[i].tolist(),poses[tri].tolist()))]
            contacts[key]={'samples':len(p),'contacts':hits}
    contacts['dormer_to_stack']={k:len(tree(*geometry(parts[k])).overlap(tree(*geometry(parts['14.6'])))) for k in ['14.4','14.7'] if k in parts}
    print('Checks',contacts,flush=True)
    (S/(prefix+'-'+mode+'.json')).write_text(json.dumps(contacts,indent=2))
audit()
view=(0,-980,834)
look=house@Vector((20,-22,35))
def shot(title,p,d,span,width,height):
    render(title,p,d,span,width//2 if draft else width,height//2 if draft else height)
if not check:
    version(True)
    shot(prefix+'-District',(-38,0,27),view,530,1340,1040)
    if alt and not single:
        shot('Plan',house@Vector((19,-43,0)),(0,0,980),266,1060,956)
    site.hide_render=True
    shot(prefix,look,view,225,1296,1136)
    shot(prefix+'-Street',house@Vector((12,-16,37)),(-345,-1000,475),254,1260,920)
    if alt:
        for name,delta in [('West',(-635,-790,506)),('East',(1020,-310,555))]:
            shot(name,house@Vector((-6,3,69)),delta,157,1010,690)
        for name,change,dorm in ([] if single else [('Twin',True,True),('Original',False,False)]):
            version(change,dorm)
            shot(name,look,view,224,680,600)
    version(True)
    site.hide_render=False
    if not draft:
        sc.render.filepath="//"+prefix+"-District.png"
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.shading.color_type='TEXTURE'
        frame((-38,0,27),view,530,1340,1040)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(S/(prefix+'.blend')),compress=True)
