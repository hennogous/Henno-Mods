"""Blender 5.1 study of the Standard Tailor. All coordinates in district model units.
Run after prepare.py. Author in house space and place once, including all yard props.
"""
import json
import sys
import math
from math import cos, sin, pi, radians
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Matrix
from runpy import run_path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
W = Path(sys.argv[sys.argv.index("--")+1])
mode = sys.argv[-1]
spec = json.loads((HERE / "study.json").read_text())
origin = Vector(spec["origin"])
yaw = radians(spec["yaw"])
place = Matrix.Translation(origin) @ Matrix.Rotation(yaw, 4, 'Z')
A = 'CSC_TAILORS_Tailor'
job = json.loads((W / 'bases.json').read_text())
job["output"] = str(W)
Inspector = run_path(str(HERE.parents[1] / 'blender/csc_model/references/render.py'))['Inspector']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc['stage'] = 'Standard blockout only. Visible studies and props are not export meshes.'
def collection(name):
    col = bpy.data.collections.new(name)
    sc.collection.children.link(col)
    return col

walls = collection('01   Fieldstone sewing room')
loft = collection('02   Limewash upper room')
stair = collection('03   External stair and landing')
stall = collection('04   Open corner shop')
roofs = collection('05   Three tiled ridges')
stock = collection('06   Tailoring and orders')
yard = collection('07   Saved cobbles and yard')
studio = collection('08   Studio • no export')
site = collection('09   Quarter • review only')
section = walls
root = bpy.data.objects.new('Tailor   /   Standard study',None)
sc.collection.objects.link(root)
root.matrix_world = place
root.empty_display_size = 3

# Swatches are UV regions of the original paintings, in image space.
def paint(label, sheet, rect, value=1., tint=(1,1,1)):
    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    tree = mat.node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value = .18
    bs.inputs['Roughness'].default_value = .82
    if sheet:
        texture = tree.nodes.new('ShaderNodeTexImage')
        texture.location = (-620,210)
        texture.image = bpy.data.images.load(str(W/sheet),check_existing=True)
        tex = texture.outputs[0]
        if value != 1 or tint != (1,1,1):
            mul = tree.nodes.new('ShaderNodeMixRGB')
            mul.location = (-330,210)
            mul.blend_type = 'MULTIPLY'
            mul.inputs[0].default_value = 1
            mul.inputs[2].default_value = (*[v*value for v in tint],1)
            tree.links.new(tex,mul.inputs[1])
            tex=mul.outputs[0]
        tree.links.new(tex,bs.inputs[0])
    else:
        bs.inputs[0].default_value = (*tint,1)
    mat.use_backface_culling = True
    return mat,rect

P='Tailor-paint.png'
Q='Workshop.png'
woodrect=(6,654,618,1230)
creamrect=(640,10,1240,612)
M={
 'saffron':paint('16 / Saffron linen',P,creamrect,.98,(1,.49,.055)),
 'plum':paint('17 / Mulberry wool',Q,(200,1125,325,1247),1,(.33,.56,4.35)),
 'ashlar':paint('19 / Dressed stone',P,creamrect,.58,(.92,.94,1.05)),
 'olive':paint('18 / Olive glaze',P,creamrect,.46,(.68,.78,.08)),
 'stone':paint('01 / Irregular fieldstone',P,(4,4,621,621),.82),
 'lime':paint('02 / Ivory limewash',P,creamrect,.97),
 'timber':paint('03 / Oak',P,woodrect,.56),
 'wood':paint('04 / Chestnut',P,woodrect,.87),
 'dark':paint('05 / Oiled rails',P,woodrect,.33),
 'teal':paint('06 / Turquoise',P,(640,640,1242,1242)),
 # Match the Standard kit tile and cap samples in textile/register_paint.py.
 # Ratios of linear RGB at the mean sRGB values of each painted region.
 'roof':paint('07 / Flat violet tiles','Flat-Tiles.png',(2,2,1252,1176),1,(.74764,.95875,1.07009)),
 # The rounded caps catch the sun on top of the painted highlight.
 # Balance that extra light against the Workshop in the Quarter render.
 'cap':paint('08 / Caps',Q,(318,410,620,458),.53,(1.04031,1.02062,1.14588)),
 'gold':paint('09 / Ochre binding',P,creamrect,.93,(1,.61,.16)),
 'ivory':paint('10 / Unbleached linen',P,creamrect),
 'berry':paint('11 / Madder',Q,(200,1125,325,1247),1.0,(.72,.8,1)),
 'blue':paint('12 / Indigo',P,(640,640,1242,1242),1.0,(.5,.58,1.28)),
 'ink':paint('13 / Black iron',P,woodrect,.09,(.38,.79,1.3)),
 'glass':paint('14 / Recess',P,creamrect,.047,(.28,.6,1.22)),
 'pave':paint('15 / Sills',Q,(948,1025,1244,1070),.9),
}
def mesh(name,verts,faces,mat,uv=None,bev=0,group=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    ob=bpy.data.objects.new(name,data)
    (group or section).objects.link(ob)
    ob.parent=root
    material,(u,v,x,y)=M[mat]
    data.materials.append(material)
    layer=data.uv_layers.new(name='Paint')
    for poly in data.polygons:
        pts=[data.vertices[i].co for i in poly.vertices]
        if uv is not None:
            pairs=[uv[i] for i in poly.vertices]
        else:
            axis=sorted(range(3),key=lambda j:max(p[j] for p in pts)-min(p[j] for p in pts),reverse=True)
            a,b=axis[:2]
            if mat in ('stone','lime') and 2 in (a,b) and a==2:a,b=b,a
            left=min(p[a] for p in pts)
            low=min(p[b] for p in pts)
            dx=max(p[a] for p in pts)-left
            dy=max(p[b] for p in pts)-low
            if mat=='stone':dx,dy=max(32,dx),max(32,dy)
            if mat in ('wood','timber','dark'):dx,dy=max(24,dx),max(23,dy)
            pairs=[((p[a]-left)/max(dx,.01),(p[b]-low)/max(dy,.01)) for p in pts]
        for j,(s,t) in zip(poly.loop_indices,pairs):
            layer.data[j].uv=((u+(x-u)*s)/1254,1-(y-(y-v)*t)/1254)
    if bev:
        m=ob.modifiers.new('Soft arris','BEVEL')
        m.width=bev
        m.segments=1
        m.harden_normals=True
    return ob

def box(name,center,dims,mat='timber',bev=.14,rot=0):
    x,y,z=[s*.5 for s in dims]
    ob=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
        (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
        [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,bev=bev)
    ob.location=center
    ob.rotation_euler.z=radians(rot)
    return ob

def slab(name,x1,x2,y1,y2,z1,z2,mat='timber',bev=.14):
    return box(name,((x1+x2)/2,(y1+y2)/2,(z1+z2)/2),(x2-x1,y2-y1,z2-z1),mat,bev)

def beam(name,p,q,size,mat='timber',wide=None):
    a,b=Vector(p),Vector(q)
    ob=box(name,(a+b)*.5,((b-a).length,wide or size,size),mat,.09)
    ob.rotation_euler=(b-a).to_track_quat('X','Z').to_euler()
    return ob

def rod(name,p,q,r,mat='wood',sides=8):
    a,b=Vector(p),Vector(q)
    vs=[(z,r*sin(i*2*pi/sides),r*cos(i*2*pi/sides)) for z in [0,(b-a).length] for i in range(sides)]
    faces=[(i,i+sides,(i+1)%sides+sides,(i+1)%sides) for i in range(sides)]
    faces+=[tuple(range(sides)),tuple(reversed(range(sides,sides*2)))]
    ob=mesh(name,vs,faces,mat)
    ob.location=a
    ob.rotation_euler=(b-a).to_track_quat('X','Z').to_euler()
    return ob

def plankdoor(x,y,z,width,height):
    box('Door • rebate',(x,y-.24,z+height/2),(width+1.6,.64,height+1.6),'dark')
    for i in range(5):
        box('Vertical boards',(x+(i-2)*width/5,y-.64,z+height/2),(width/5-.08,.7,height),'timber',.08)
    for h in (height*.19,height*.81):
        box('Door strap',(x,y-1.11,z+h),(width*.94,.34,1),'ink',.06)
    rod('Latch',(x+width*.29,y-1,z+height*.48),(x+width*.29,y-1.85,z+height*.48),.62,'ink')
    for a in [-1,1]:box('Oak jamb',(x+a*(width/2+.63),y-.64,z+height*.5),(1.3,1.5,height+.8),'dark')
    box('Door lintel',(x,y-.65,z+height+1),(width+4.4,1.8,1.9),'timber')

def window(x,y,z,width,h):
    box('Dark panes',(x,y-.2,z),(width,.7,h),'glass')
    for a in [-1,0,1]:
        box('Mullion',(x+a*width*.5,y-.88,z),(.68 if a==0 else 1,1,h+1),'timber')
        box('Rail',(x,y-.87,z+a*h*.5),(width+1,1.02,.65 if a==0 else 1),'wood')
    box('Window ledge',(x,y-1,z-h*.5-.6),(width+2.6,2.4,1.3),'timber')

# Project one 32-unit square of painted fieldstone per bay. Keep the
# sampling continuous through cut-outs, and put the horizontal join at the foot.
def front_panel(x1,x2,z1,z2):
    for left in (-47,-15):
        for low in (-27,5):
            a,b=max(x1,left),min(x2,left+32)
            c,d=max(z1,low),min(z2,low+32)
            if a>=b or c>=d:continue
            vs=[(x,-13,z) for x,z in [(a,c),(b,c),(b,d),(a,d)]]
            mesh('Masonry face',vs,[(0,1,2,3)],'stone',[((x-left)/32,(z-low)/32) for x,y,z in vs])
    slab('Wall core',x1,x2,-12.96,-10,z1,z2,'stone',0)

front_panel(-47,-7,-12,37)
front_panel(-7,12,-12,10)
front_panel(-7,12,26,37)
front_panel(12,17,-12,37)
for low,high in ((-12,5),(5,37)):
    for start,end in ((-10,6),(6,30)):
        slab('Left bearing wall',-47,-44,start,end,low,high,'stone',0)
        slab('Right bearing wall',14,17,start,end,low,high,'stone',0)
    for a,b in ((-44,-15),(-15,14)):
        slab('Rear return',a,b,27,30,low,high,'stone',0)
slab('Interior boards',-44,14,-10,27,.1,1.2,'timber')
slab('Loft floor and soffit',-44,14,-10,27,35.6,37,'dark')
plankdoor(-24,-13,2.4,13.2,23.7)
box('Stone doorstep',(-24,-15.4,1),(15.8,5.25,2.5),'stone',.48)
box('Sewing bench sill',(2.5,-12.5,10),(22,6,1.7),'timber')
box('Bench head',(2.5,-13.7,26.8),(22,2.5,2.4),'dark')
for side in (-1,1):
    x=2.5+side*9.44
    box('Lining',(x,-11.95,18),(1.1,4.2,16),'timber')
    # Swing the shutters forward on their hinges.
    angle=16 if side==1 else 34
    def leaf(u,h):
        return (x+side*(.4+u*cos(radians(angle))),-14.08-u*sin(radians(angle)),h)
    for j in range(3):
        box('Shutter • open',leaf(1.2+j*2.35,18),(2.3,1.12,14.4),'timber',.12,-angle*side)
    for h in [13.4,22.6]:
        a,b,c=leaf(3.5,h)
        box('Shutter batten',(a-.78*sin(radians(angle))*side,b-.78*cos(radians(angle)),c),(7.13,.7,.95),'wood',.08,-angle*side)
section=loft
# Give the fitting room a wider timber floor over the stone ground storey.
# Keep the landing, door position and three distinct roof levels from 04.
slab('Upper room',-50,-6,-13,30,37,66,'lime',.22)
plankdoor(-24.4,-13,37,11.4,22.8)
window(-38.8,-13,51.9,9.3,12.2)
for y in (-13.45,30.45):
    box('Floor beam',(-28,y,39.12),(45.2,1.95,1.88),'dark')
    box('Wall plate',(-28,y,63.85),(47,2.4,2.3),'timber')
    for x in (-49.5,-6.5):
        box('Loft post',(x,y,51.55),(2.2,2.1,26.35),'timber')
    box('Bay upright',(-16,y,51.5),(1.6,1.9,26.25),'timber')
    beam('Loft brace',(-15.8,y,39.2),(-6.6,y,54),1.6,'timber')
    beam('Loft brace',(-49.3,y,55.8),(-42,y,64),1.75,'timber')
for x in (-49,-45,-35,-16,-8):
    beam('Rafter tail',(x,-12,64.5),(x,-16.2,60.9),1.6,'dark')
for x in (-50.45,-5.55):
    box('Gable tie',(x,8.5,65.1),(2,43.2,1.85),'timber')
    box('Crown post',(x,8.5,76),(1.9,2,20),'dark')
    for side in (-1,1):
        beam('Principal rafter',(x,8.5,84.8),(x,8.5+side*22.2,64.15),1.9,'timber')
        beam('Gable tension brace',(x,8.5+side*11,66),(x,8.5+side*19,69),1.5,'timber')
    for y in (-12,29):
        box('Corner stud',(x,y,51.8),(1.9,2.2,27),'timber')
        beam('Corner knee',(x,y,55),(x,y+(9 if y<0 else -9),65),1.7)
# Project the three-light window above the middle roof. Its stool is high
# enough to leave the ridge and both supporting brackets visible.
bay_start=set(loft.objects)
box('Window bay',(-4.1,8.5,64),(4.1,18,14.4),'dark')
box('Bay sill',(-3.8,8.5,56.9),(6.3,20,1.8),'wood')
box('Drip moulding',(-3.7,8.5,71.3),(6.4,20.5,1.85),'timber')
for side in (-1,1):
    y=8.5+side*7.4
    beam('Oriel bracket',(-5.96,y,52.4),(-1.6,y,56.7),1.55)
    box('Bay cheek',(-4,8.5+side*8.92,64),(3.1,.38,11.6),'timber')
for i in (-1,0,1):
    y=8.5+5.68*i
    box('Recessed casement',(-1.96,y,64),(.55,5.08,11.9),'glass')
    box('Casement bar',(-1.4,y,65.1),(.8,5.6,.68),'wood')
for i in range(4):
    box('Oriel mullion',(-1.61,8.5+(i-1.5)*5.68,64),(1.14,1.03,13.3),'wood')
for ob in set(loft.objects)-bay_start:
    ob.location.z+=1.2
# The flue runs through the rear corner of the house to its footing.
for z in (-11,19,49,79):
    slab('Flue',-46,-38,14,22,z,min(z+30,94),'stone',0)
box('Chimney collar',(-42,18,91),(9.1,9.1,1.65),'ashlar',.18)
for dx,dy in ((0,-4),(0,4),(-4,0),(4,0)):
    box('Flue cap',(-42+dx,18+dy,95),(10.4 if dy else 2.4,5.6 if dx else 2.4,2.6),'ashlar',.24)
box('Soot',(-42,18,94.08),(5.51,5.51,.32),'ink',0)

section=stair
# A wider gallery lets the top tread land beside the door swing.
for i in range(6):
    box('Gallery floorboard',(-32,-26+(i+.5)*13/6,36.1),(32,13/6-.06,1.8),'wood',.09)
for x in (-47,-33):
    box('Landing support',(x,-25,17.4),(1.9,1.9,36.4),'timber')
    beam('Knee brace',(x,-25,27),(x,-17,35),1.7)
    beam('Landing joist',(x,-26,34),(x,-13,34),2.1)
beam('Cantilever',(-33,-25,27),(-17,-25,34.4),1.85)
beam('Gallery fascia',(-47,-25,34.4),(-16,-25,34.4),1.65)
beam('Gallery return',(-16.7,-25,34.5),(-16.7,-13,34.5),1.7)
for x in (-47.25,-33.5):
    beam('Stringer',(x,-62,.25),(x,-25,34.4),2.6,'dark',1.6)
    for i in (0,3,6,9,12):
        y=-62+i*3
        z=.45+i*36.55/12
        box('Newel',(x,y,z+5),(1.42 if i%12==0 else .92,1.35,15.2),'timber')
    beam('Handrail',(x,-62,12.4),(x,-26,48.95),1.32,'wood')
for x in (-47.25,-16.5):
    beam('Landing rail',(x,-26,48.9),(x,-13,48.9),1.36,'wood')
    box('Wall socket',(x,-13.75,42.5),(1.35,1.35,13.5),'timber')
box('End post',(-16.5,-26,42.5),(1.55,1.55,13.4),'timber')
beam('Return rail',(-33.5,-26,48.9),(-16.5,-26,48.9),1.38,'wood')
for i in range(12):
    box('Tread %02d'%(i+1),(-40.375,-62+(i+.5)*3,.36+(i+1)*36.64/12-.8),(13.85,3.35,1.6),'wood')

section=stall
# Open corner with two branches of the same counter. Leave a staff entry
# off the sewing yard, and keep the exposed end clear for pickup.
slab('Shop floor',17,53,0,34,-11,1.25,'stone')
slab('Planks',17,52,1,32,1.2,1.7,'timber')
slab('Rear stone',17,53,31,34,1,7,'stone')
slab('Rear plaster',17,53,31,34,7,32,'lime')
# Close the short return where the shop extends beyond the house.
slab('Rear infill',17,19,30,31,1.5,32,'lime')
# A small recessed stock shelf faces the yard, clear of the counter access.
for x in (21.5,35):
    box('Shelf stile',(x,28.1,13),(1.2,5.8,23),'timber')
for z in (8,15.5,23):
    box('Shelf board',(28.25,28,z),(14.6,6,.86),'wood')
box('Rear stud',(42.8,30.65,18.3),(1.55,1.3,23.5),'timber')
for x,y in [(51.5,1.5),(51.5,32.5),(18,1.5),(18,32.5)]:
    box('Post foot',(x,y,3.8),(4.1,4.1,7.6),'stone')
    box('Oak upright',(x,y,19),(2.45,2.45,24),'timber')
    box('Capital',(x,y,28.5),(3.1,3.1,2.3),'wood')
for y in (1.5,32.5):
    box('Eave plate',(35,y,30.9),(39,3,2.4),'dark')
    beam('Brace',(51.5,y,23),(44,y,30),1.75)
    beam('Brace',(18,y,23),(25.5,y,30),1.75)
for x in [18,51.5]:
    box('Tie',(x,17,30.55),(2.55,33,2.4),'timber')
    for s in (-1,1):
        beam('Corner brace',(x,17+15.5*s,23),(x,17+9*s,30),1.5)
for x,y,dx,dy in [(50,17,5,31),(38,3,22,5)]:
    box('Stone plinth',(x,y,3.2),(dx,dy,4.8),'stone')
    box('Counter',(x,y,8.15),(dx-.4,dy-.4,6.1),'wood')
    # End the front board at the inside face of the return.
    if dx>dy:
        slab('Front board',25.65,46.15,-.85,6.85,10.675,12.225,'wood')
    else:
        slab('Return board',46.15,53.85,.15,33.85,10.675,12.225,'wood')
for y in (6,12,18,24,30):
    box('Counter stile',(52.42,y,8.1),(.48,1.24,6.15),'dark')
for x in (31,38,45):
    box('Counter stile',(x,.62,8.1),(1.24,.5,6.15),'dark')

# Gable parametrised by the ridge axis. Each slope reads one continuous
# painted tile rectangle from ridge to eave, with the rows square to the fall.
section=roofs
def roof(name,start,end,mid,half,head,peak,along_y=False,fill='lime',join=False):
    a=Vector((0,1,0) if along_y else (1,0,0))
    b=Vector((1,0,0) if along_y else (0,1,0))
    def pt(x,y,z):
        return a*x+b*(mid+y)+Vector((0,0,z))
    lo,hi=start-(.2 if join else 3),end+(1.6 if name=='Corner shop' else 2.25)
    span=half+(5 if name=='Sewing room' else 2.1)
    fall=(peak-head)/half
    edge=peak-span*fall
    # Solid gable ends and inner soffits.
    verts=[pt(x,y,z) for x in (start,end) for y,z in [(-half,head),(half,head),(0,peak)]]
    faces=[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]
    if along_y:faces=[f[::-1] for f in faces]
    if name=='Corner shop':
        # Thin plaster infill between the tie and rafters, visible on both sides.
        # The underside of the slopes stays exposed above the two open bays.
        inner=[pt(end-1.6,y,z) for y,z in [(-half,head),(half,head),(0,peak)]]
        mesh(name+' • plaster tympanum',inner+verts[3:],faces,fill)
    else:
        mesh(name+' • gable',verts,faces,fill)
    for sign in (-1,1):
        outside=span*sign
        top=[pt(lo,0,peak+1.35),pt(hi,0,peak+1.35),
             pt(hi,outside,edge+1.35),pt(lo,outside,edge+1.35)]
        face=(0,1,2,3) if (sign>0)!=along_y else (3,2,1,0)
        # Register to complete courses in the painting. The last row is
        # cropped in the original, so the swatch stops at the 12th seam.
        cols,rows={'Upper room':(12,10),'Sewing room':(7.5,11),'Corner shop':(11,8)}[name]
        u0=2.5/12 if name=='Sewing room' else 0
        u1=u0+cols/12
        v=rows/12
        # The last few tiles continue left across the end of the landing,
        # stopping at the face of the upper room.
        if name=='Sewing room' and sign<0:
            stop=half/span
            strip=[pt(x,-depth,peak+1.35-depth*fall)
                   for x,depth in [(-15,half),(lo,half),(lo,span),(-15,span)]]
            mesh('Landing apron',strip,[face],'roof',
                 [(0,1-v*stop),(u0,1-v*stop),(u0,1-v),(0,1-v)])
            mesh('Apron underside',[p-Vector((0,0,1.4)) for p in strip],[face[::-1]],'dark')
            for i,j in [(0,3),(3,2)]:
                beam('Apron timber',strip[i]-Vector((0,0,.7)),strip[j]-Vector((0,0,.7)),1.4)
        mesh(name+' • tiles',top,[face],'roof',[(u0,1),(u1,1),(u1,1-v),(u0,1-v)])
        lower=[t-Vector((0,0,1.4)) for t in top]
        mesh(name+' • lining',lower,[face[::-1]],'dark')
        for k in (0,1,2,3):
            p,q=face[k],face[(k+1)%4]
            mesh(name+' • verge',[lower[p],lower[q],top[q],top[p]],[(0,1,2,3)],'timber',[(0,0),(1,0),(1,.12),(0,.12)])
        beam('Bargeboard',pt(hi,0,peak-.1),pt(hi,outside,edge-.1),1.35,'dark')
        if not join:beam('Bargeboard',pt(lo,0,peak-.1),pt(lo,outside,edge-.1),1.35,'dark')
    # Ridged barrel caps, laid in contiguous multi-tile strips.
    n=math.ceil((hi-lo)/19)
    for k in range(n):
        x0=lo+(hi-lo)*k/n
        x1=lo+(hi-lo)*(k+1)/n
        for j in range(6):
            def cap(x,i):
                t=i*pi/6
                return pt(x,1.5*cos(t),peak+.88+1.53*sin(t))
            mesh(name+' • crest',[cap(x0,j),cap(x0,j+1),cap(x1,j+1),cap(x1,j)],
                [(3,2,1,0) if along_y else (0,1,2,3)],'cap',
                [(0,j/6),(0,(j+1)/6),(1,(j+1)/6),(1,j/6)])
    for xx in (lo,hi):
        rod('Ridge end',pt(xx-.24,0,peak+1.13),pt(xx+.24,0,peak+1.13),1.35,'cap')

roof('Upper room',-50,-6,8.5,21.5,66,86)
roof('Sewing room',-6,17,8.5,21.5,37,52,False,'stone',True)
roof('Corner shop',17,53,17,17,32,44,False,'lime',True)
section=stall
box('Gable tie',(53.45,17,31.25),(1.8,34.6,2.1),'wood')
beam('King post',(53.4,17,31),(53.4,17,44),1.45)
for s in (-1,1):beam('Gable brace',(53.45,17,32),(53.45,17+s*8.15,37.7),1.35)
section=stock
# A suspended double-sided trade sign projects from the shop corner.
# Its blades and bows are modelled for the blockout, ready to paint down.
beam('Sign arm',(51.5,1.5,29.3),(51.5,-11,29.3),1.1,'ink')
beam('Sign brace',(51.5,1,24),(51.5,-4.5,29.3),.87,'ink')
rod('Hanging link',(51.5,-9,29.4),(51.5,-9,26),.45,'ink')
def badge(u,v,z):
    return Vector((51.5,-9,21.5))+Matrix.Rotation(radians(47),3,'Z')@Vector((u,v,z))*.78
rod('Gilt rim',badge(0,-.8,0),badge(0,.8,0),4.87,'gold',12)
rod('Sign field',badge(0,-.92,0),badge(0,.92,0),4.27,'plum',12)
for side in (-1,1):
    def glyph(u,z):
        return badge(u,side*1.04,z)
    for hand in (-1,1):
        beam('Blades',glyph(-hand*1.25,-1.47),glyph(hand*2.15,3.8),.51,'gold')
        def bow(i):
            return glyph(-hand*1.8+1.32*cos(i*pi/4),-2.57+1.32*sin(i*pi/4))
        for i in range(8):
            rod('Bows',bow(i),bow(i+1),.24,'gold',5)
# Hanging tunics face across the street. Tapered waist, flared hem, collar,
# and contrasting cuffs distinguish them from lengths of woven cloth.
def garment(x,y,z,mat,trim,turn,shirt=False):
    R=Matrix.Rotation(radians(turn),3,'Z')
    def at(a,b,c):return R@Vector((a,b,c))+Vector((x,y,z))
    def drape(label,rings,pigment):
        verts=[at(cx+rx*cos(i*pi/4),ry*sin(i*pi/4),h) for h,cx,rx,ry in rings for i in range(8)]
        fs=[]
        for j in range(len(rings)-1):
            for i in range(8):
                p=j*8+i;q=j*8+(i+1)%8
                fs.append((p,q,q+8,p+8))
        fs.extend([tuple(reversed(range(8))),tuple(range(len(verts)-8,len(verts)))])
        mesh(label,verts,fs,pigment)
    drape('Tunic',[(0,0,4.85,2.2),(5,0,3.55,1.65),(10.9,0,4.22,1.92),(12.3,0,1.3,1.18)],mat)
    drape('Hem',[(0,0,4.94,2.28),(.6,0,4.83,2.24)],trim)
    drape('Neck band',[(12.1,0,1.71,1.45),(12.88,0,1.48,1.24)],trim)
    for s in (-1,1):
        drape('Sleeve',[(4.9,5.55*s,1.17,1.56),(10.7,3.67*s,1.45,1.85),(11.5,2.4*s,1.24,1.31)],mat)
        drape('Cuff',[(4.5,5.61*s,1.24,1.63),(5.4,5.44*s,1.2,1.62)],trim)
        beam('Neck edging',at(0,-2.03,9.7),at(s*1.35,-1,12.25),.42,trim)
    if not shirt:
        rod('Hanger shank',at(0,0,12.45),at(0,0,13.3),.21,'dark')
        for side in (-1,1):
            rod('Hanger bow',at(0,0,13.3),at(side*3.65,0,11.02),.23,'timber')
        for k in range(5):
            def hook(j):
                return at(.64*cos(pi*j/4),0,14.45+.73*sin(pi*j/4)) if turn==1 else at(0,.63*cos(pi*j/4),14.45+.73*sin(pi*j/4))
            rod('Hook',hook(k),hook(k+1),.16,'dark')
        rod('Hook neck',hook(4),at(0,0,13.3),.16,'dark')
    else:
        rod('Shoulder block',at(0,0,12.1),at(0,0,13.8),1.07,'timber')
        rod('Finial',at(0,0,13.2),at(0,0,14.4),.68,'wood')
        rod('Dress stand',at(0,0,-12.1),at(0,0,0),.74,'timber')
        rod('Hub',at(0,0,-9.6),at(0,0,-8),1.5,'timber')
        for i in range(3):
            beam('Foot',at(0,0,-8.7),at(4.6*cos(i*2*pi/3),4.6*sin(i*2*pi/3),-11.9),1.1,'dark')
rod('Wall rail',(51.8,2,28),(51.8,32,28),.55,'dark')
for y in (3,31):
    beam('Rail bracket',(51.8,y,28),(51.8,y,31),.82)
garment(51.8,10,13.55,'plum','ivory',76)
garment(51.8,24,13.55,'teal','gold',75)
# The peg projects beyond the return, leaving room for sleeves and
# the landing. The hem falls over the outer edge of the boards.
rod('Banister peg',(-27,-26,49),(-27,-29,49),.46,'timber')
garment(-27,-28.65,34.45,'saffron','ivory',1)
garment(-19,-50,12.5,'ivory','ivory',24,True)
# Counter stock and a shirt length within the open sewing window.
def stack(x,y,z,colors):
    for i,cloth in enumerate(colors):
        box('Folded order',(x,y,z+.64+1.26*i),(9-i*.49,5.4,1.3),cloth,.35,(-1)**i*3)
stack(33,3,12.23,['plum','berry','berry'])
stack(42.4,3,12.23,['saffron','ivory'])
stack(28,27.9,8.43,['teal','ivory','ivory'])
stack(28,27.9,15.93,['berry','plum'])
box('Bench inside',(2,-5,10),(21,9,1.6),'wood')
box('Cutting in progress',(3,-6,10.93),(10,7,.26),'teal',.12,12)
for x in (-5,11):box('Bench leg',(x,-6,5),(1.6,1.6,9),'dark')
for i,col in enumerate(('berry','ivory','blue','teal')):
    rod('Stored bolt',(-7+i*4,5,1.2),(-7+i*4,5,19+i),1.83,col)
# A shallow angular fold carries the cut cloth over the near side.
def tablepoint(x,y,z):
    return Matrix.Rotation(radians(-3),3,'Z')@Vector((x,y,z))+Vector((15,-49,.22))
def textile():
    cross=[(8,15.72),(-8.66,15.72),(-9.45,14.7),(-9.77,9),(-10,3.1)]
    verts=[];uv=[]
    for i,(y,z) in enumerate(cross):
        for j,x in enumerate([-8,-5.3,-1.7,2.1,4.5,7]):
            verts.append(tablepoint(x,y+([.15,-.38,.29,-.45,.24,-.2][j] if i>1 else 0),z+([.61,0,-.7,.35,.74,-.45][j] if i==4 else 0)))
            uv.append((j/5,[1,.46,.41,.19,0][i]))
    ob=mesh('Cutting length',verts,[(k,k+6,k+7,k+1) for k in range(24) if k%6<5],'teal',uv)
    ob.modifiers.new('Two sided hem','SOLIDIFY').thickness=.11
    # Open shears left across a partly marked cut.
    for side in (-1,1):
        beam('Shear blade',tablepoint(3+side*1.35,1.3,16.12),tablepoint(-4-side*1.1,-3.3,16.12),.47,'ink',.68)
        def handle(i):
            return tablepoint(3.55+side*1.52+1.23*cos(i*pi/4),2.35+1.22*sin(i*pi/4),16.15)
        for i in range(8):
            rod('Grip',handle(i),handle(i+1),.26,'ink',5)
    rod('Shear pin',tablepoint(-.85,-1.14,16),tablepoint(-.85,-1.14,16.57),.48,'gold')
    rod('Pincushion',tablepoint(-10.6,3,15.8),tablepoint(-10.6,3,17),1.4,'berry')
    for i in (-1,1):
        rod('Pin',tablepoint(-10.6,3,16.9),tablepoint(-10.6+i*.6,3,18.1),.11,'gold')
textile()

inspect=Inspector(job,'sv')
def move(ob,col):
    for old in list(ob.users_collection):old.objects.unlink(ob)
    col.objects.link(ob)
def native(asset,T,group,only=None):
    key=next(k for k,d in job['assets'].items() if d['id']==asset)
    old=job["assets"][key]
    if only:
        job["assets"][key]=dict(old,attachments=[],models=[dict(m,groups=[g for g in m['groups'] if g['mesh']==only]) for m in old['models']])
    count=len(inspect.objects)
    inspect.assemble(key,T,root=True)
    job["assets"][key]=old
    obs=inspect.objects[count:]
    for ob in obs:
        move(ob,group)
        if group in (stock,yard):
            local=place.inverted()@ob.matrix_world
            ob.parent=root
            ob.matrix_basis=local
        if ob.active_material.get("card"):
            inv=ob.matrix_world.inverted()
            for v in ob.data.vertices:
                p=ob.matrix_world@v.co
                p.z=.055+len(inspect.objects)*.0004
                v.co=inv@p
            ob.visible_shadow=False
    return obs
def prop(name,point,scale,yaw):
    native(name,place@Matrix.Translation(point)@Matrix.Rotation(radians(yaw),4,'Z')@Matrix.Scale(scale,4),stock)
prop('CSC_ALL_Workbench_Wide',(15,-49,.22),1.1,-3)

prop('CSC_ALL_Barrel_Classical_Worked',(-36.4,-19.4,.24),.47,0)
prop('DIS_COM_Crate',(-5,-19,.05),.44,6)
prop('CSC_TAILORS_Basket',(5,-19,.28),.205,25)
native(A,Matrix.Identity(4),yard,'CSC_ALL_Stage_3_Cobble')
# Neutral studio earth and calibrated daylight.
M['ground']=paint('Studio earth',None,(0,0,1,1),tint=(.29,.34,.19))
section=studio
ground=box('Ground   /   review only',(0,0,-1),(2600,2600,2),'ground',0)
sc.world=bpy.data.worlds.new('Studio sky')
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.82,.88,1,1)
bg.inputs[1].default_value=.77
bpy.ops.object.light_add(type='SUN',location=(300,-495,720))
sun=bpy.context.object
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
sun.data.energy=3
sun.data.angle=radians(12)
sun.data.color=(1,.91,.8)
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.name='Gameplay angle'
cam.data.type='ORTHO'
cam.data.clip_end=5000
sc.camera=cam
sc.render.engine='CYCLES'
sc.cycles.samples=6
sc.cycles.use_denoising=True
sc.cycles.max_bounces=3
sc.cycles.transparent_max_bounces=16
sc.render.image_settings.file_format='PNG'
sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
sc.view_settings.exposure=-.25
sc.render.film_transparent=False
center=place@Vector((0,-11,34))
def frame(target,delta,span,w,h):
    cam.location=Vector(target)+Vector(delta)
    cam.rotation_euler=(-Vector(delta)).to_track_quat('-Z','Y').to_euler() if delta[1] else (0,0,0)
    cam.data.ortho_scale=span
    sc.render.resolution_x=w
    sc.render.resolution_y=h
def render(title,target=center,delta=(0,-980,834),span=194,w=940,h=800):
    frame(target,delta,span,w,h)
    sc.render.filepath=str(W/(title+'.png'))
    bpy.ops.render.render(write_still=True)

bpy.context.view_layer.update()
# Read the evaluated study, counting the geometry before and after the
# bevel modifiers and the vertex splits needed for independent UVs and normals.
def stair_counts():
    graph=bpy.context.evaluated_depsgraph_get()
    totals={}
    for ob in stair.objects:
        name=ob.name.split('.')[0]
        label='flight' if name.split()[0] in ('Tread','Handrail','Newel','Stringer') else 'landing'
        g=ob.evaluated_get(graph).data
        splits={(p.vertex_index,tuple(round(value,5) for value in g.corner_normals[p.index].vector),
                 tuple(round(value,5) for value in g.uv_layers.active.data[p.index].uv)) for p in g.loops}
        for key in ('all',label,name.split()[0] if name.startswith('Tread') else name):
            t=totals.setdefault(key,[0]*5)
            for i,n in enumerate((1,len(ob.data.vertices),len(g.vertices),len(splits),len(g.loop_triangles))):
                t[i]+=n
    report={'columns':['objects','control vertices','evaluated vertices','split estimate','triangles'],'counts':totals}
    print(json.dumps(report),flush=True)
    (W/'stair-counts.json').write_text(json.dumps(report,indent=2))
if mode=='count':
    stair_counts()
    sys.exit(0)

if mode=='draft':
    sc.cycles.samples=4
    render('draft',center+Vector((0,0,6)),(108,-1000,620),184,960,850)
    render('Bird',place@Vector((0,-18,0)),(0,0,950),163,720,720)
    sys.exit(0)

if mode in ('03','05'):
    from mathutils.bvhtree import BVHTree
    from xml.etree import ElementTree as ET
    def geometry(ob):
        ob.data.calc_loop_triangles()
        return [tuple(ob.matrix_world @ v.co) for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles]
    def tree(v,f):return BVHTree.FromPolygons(v,f,all_triangles=True)
    layout='CSC_TAILORS_Classical_Base_'+mode
    for asset in [layout,'CSC_TAILORS_Textile_Workshop']+(['CSC_TAILORS_Fashion_House'] if mode=='05' else []):
        native(asset,Matrix.Identity(4),site)
    rows=ET.parse(HERE.parents[3]/"Civ Supply Chains/ArtDefs/CSC_Landmarks.artdef").findall('./m_RootCollections/Element/Element')
    tint=next(row.find("./m_Fields/m_Values/Element/m_ParamName[@text='TintColor']/..") for row in rows if row.find("m_Name[@text='DISTRICT_CSC_TAILORS_QUARTER']") is not None)
    for mat in bpy.data.materials:
        if not mat.node_tree or not mat.node_tree.nodes.get('TintMask'):continue
        nt=mat.node_tree
        red=nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(nt.nodes['TintMask'].outputs['Color'],red.inputs[0])
        base=nt.nodes['Principled BSDF'].inputs['Base Color']
        mix=nt.nodes.new('ShaderNodeMixRGB')
        mix.blend_type='MULTIPLY'
        mix.inputs[2].default_value=(*[float(tint.findtext("m_"+c))/255 for c in "rgb"],1)
        nt.links.new(red.outputs['Red'],mix.inputs[0])
        nt.links.new(base.links[0].from_socket,mix.inputs[1])
        nt.links.new(mix.outputs[0],base)
    bpy.context.view_layer.update()
    v=[];f=[];ids=[]
    for group in (walls,loft,stair,stall,roofs,stock):
        for ob in group.objects:
            a,r=geometry(ob)
            f.extend([tuple(i+len(v) for i in tri) for tri in r])
            v.extend(a);ids.extend([ob.name]*len(r))
    body=tree(v,f)
    hits={}
    for ob in site.objects:
        if ob.active_material.get("card") or 'Donkey' in ob.name:continue
        a,r=geometry(ob)
        overlaps=body.overlap(tree(a,r))
        if overlaps:hits[ob.name]=sorted(set(ids[t[0]] for t in overlaps))
    vs=np.array(v)
    print("Contact",hits,"Bounds",vs.min(0),vs.max(0),flush=True)
    # Native Pantry guide follows the art team's review-only convention.
    raw=json.loads((W/'hex.json').read_text())
    pts=[Vector(p['position']) for p in raw['meshes'][0]['vertices'][:6]]
    floor=mesh('Pantry Hex • review only',pts,[(5,4,3,2,1,0)],'ground',group=site)
    floor.parent=None
    floor['review_only']=True
    ground.hide_render=True
    report={'layout':layout,'bounds':[vs.min(0).tolist(),vs.max(0).tolist()],'static_intersections':hits}
    if (W/('poses'+mode[-1]+'.npz')).exists():
        poses=np.load(W/('poses'+mode[-1]+'.npz'))
        for label,idx in [('body','faces'),('load','bfaces')]:
            points=poses[label]@np.array(Matrix.Rotation(radians(48),3,'Z')).T+[9,-160,0]
            tests=[];overlaps=[]
            for frame_no,pose in enumerate(points):
                if (pose.max(0)<vs.min(0)).any() or (pose.min(0)>vs.max(0)).any():continue
                tests.append(frame_no)
                if body.overlap(tree(pose.tolist(),poses[idx].tolist())):overlaps.append(frame_no)
            report[label]={'poses':len(points),'narrow_checks':len(tests),'intersections':overlaps}
    (W/('site-'+mode+'.json')).write_text(json.dumps(report,indent=2))
    print(report,flush=True)
    render('Quarter-'+mode,(0,0,16),(0,-980,834),710,1120,900)
    render('Plot-'+mode,center,(0,-980,834),240,800,700)
    render('Overhead-'+mode,place@Vector((0,-18,0)),(0,0,980),245,800,800)
    sys.exit(0)

if mode=='gallery':
    stair_counts()
    sc.cycles.samples=12
    render('Tailor-Standard',center+Vector((0,0,9)),(108,-1000,620),194,1280,1080)
    sc.cycles.samples=5
    render('Profile',center+Vector((0,0,6)),(235,-1000,530),186,960,850)
    render('Gameplay')
    render('Ground',center+Vector((0,0,6)),(-40,-950,275),187,880,690)
    render('Return',center,(720,880,480),191,800,670)
    render('Corner',center+Vector((0,0,6)),(375,-900,435),194,850,675)
    render('Plan',place@Vector((0,-18,0)),(0,0,980),194,900,900)
    stock.hide_render=True
    yard.hide_render=True
    clay=bpy.data.materials.new('Studio • unpainted clay')
    clay.diffuse_color=(.65,.57,.45,1)
    sc.view_settings.exposure=-1.24
    sc.view_layers[0].material_override=clay
    render('Structure',center,(0,-980,725),190,880,710)
    sc.view_layers[0].material_override=None
    sc.view_settings.exposure=-.25
    stock.hide_render=False
    yard.hide_render=False
    frame(center+Vector((0,0,9)),(108,-1000,620),194,1280,1080)
    sc.render.filepath='//Tailor-Standard.png'
    sc.cycles.samples=20
    # Keep only review materials, never depend on the generation directory on reopen.
    for img in bpy.data.images:
        # Cycles may release the pixel buffer after the clay pass.
        if img.source=='FILE' and img.users and not img.packed_file:
            img.pack()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=root
    root.select_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.clip_end=5000
                space.overlay.show_overlays=False
                space.shading.type='MATERIAL'
                space.shading.use_scene_lights=True
                space.shading.use_scene_world=True
                space.shading.show_backface_culling=True
                space.region_3d.view_distance=180
                space.region_3d.view_location=center
                space.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=8
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Tailor-Standard.blend'),compress=True)
    sys.exit(0)

if mode=='heights':
    # Centre each standing house. Keep camera span, Z target and scale fixed.
    sc.cycles.samples=5
    def reference(title,pos):
        render(title,Vector((pos[0],pos[1],34)),(0,-980,834),222,530,495)
    reference('Tailor-scale',place@Vector((-7,-6,0)))
    for group in (walls,loft,stair,stall,roofs,stock,yard):group.hide_render=True
    for name,title,mesh_name in [('CSC_BAKERS_Wind_Mill','Wind-Mill','CSC_Level_1_S_Bldg'),
                                 ('CSC_BAKERS_Bakery','Bakery','CSC_Level_2_Bldg'),
                                 ('CSC_APOTHECARIES_Apothecary','Apothecary','Standing'),
                                 (A,'Previous','CSC_Level_2_Bldg')]:
        obs=native(name,Matrix.Identity(4),site)
        bpy.context.view_layer.update()
        house=next(ob for ob in obs if ob.name.startswith(mesh_name))
        pts=np.array([list(house.matrix_world@v.co) for v in house.data.vertices])
        print(title,pts.min(0),pts.max(0),flush=True)
        reference(title,(pts.min(0)+pts.max(0))/2)
        for ob in obs:ob.hide_render=True



