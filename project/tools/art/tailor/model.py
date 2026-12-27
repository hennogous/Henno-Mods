"""Standard Tailor. Local coordinates in 05's frame, native V runs down."""
from pathlib import Path
import sys, json
from math import sin, cos, pi, hypot
import numpy as np
from paint import cells
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'alchemist'))
from surfaces import Surface, rot, RECT
from prepare import mesh, layout

A="CSC_TAILORS_Tailor"
ROOT=np.array([-160.,-37.,0.])
ANGLE=-35
# UV1/2 occupy the Tailors NE cell. The independent AO bake consumes the
# Alchemist layout first, then only its UV offsets change on native export.
def beam(s,p,q,d=1.6,key='wood',caps=False):
    axis=(0,1,0) if tuple(p[:2])==tuple(q[:2]) else (0,0,1)
    s.beam(p,q,d,d,key,axis=axis,ends=caps)

def prism(s,front,back,key,edge,uv,reverse=None):
    """Project both faces and wrap one independent strip around the rim."""
    s.face(front,key,uv=uv)
    s.face(back[::-1],key,uv=(reverse or uv)[::-1])
    s.strip(back,front,edge)

def wall(s,x1,x2,y,z1,z2,key,inside=False):
    p=[(x1,y,z1),(x2,y,z1),(x2,y,z2),(x1,y,z2)]
    if inside:p=[p[i] for i in [1,0,3,2]]
    s.face(p,key)

def facade(s,shell):
    # The upper and lower portions of the front are interrupted by the
    # sewing window. Wall returns carry through to the inside.
    for left,right,z,h in [(-47,-7,0,37),(-7,12,0,10),(-7,12,26,11),(12,17,0,37)]:
        for x in range(left,right,40):
            v=min(x+40,right)
            wall(s,x,v,-13,z,z+h,'stone')
            wall(s,x,v,-10,z,z+h,'stone',True)
    for x in (-7,12):
        s.box(x,-11.5,10,1,3.8,16,'wood',sides=(1,3),top=False)
    for z in (9.1,25.9):
        beam(s,(-8,-12,z+.6),(13,-12,z+.6),2.1,'wood',True)
    for x in (-45.5,15.5):
        s.box(x,8.5,0,3,43,37,'stone',sides=(1,3),top=False)
    for x in (-31,1):
        s.box(x,28.5,0,32,3,37,'stone',sides=(0,2),top=False)
    # Continuous buried perimeter, split from the exposed wall for density.
    s.box(-15,8.5,-30,64,43,30,'stone',top=False)
    s.box(-15,8.5,.1,61,40,1.1,'boards',sides=())
    deck=[(-50,-13,36),(17,-13,36),(17,30,36),(-50,30,36)]
    s.face(deck[::-1],'boards')
    s.face([(x,y,37) for x,y,z in deck],'boards')
    s.box(-24,-15.5,-18,16,5.4,20.4,'stone',sides=(0,1,3))
    for x,z,w,h in [(-24,2.4,14.4,24.5),(-24.4,37,12.6,23.2)]:
        wall(s,x-w/2,x+w/2,-13.32,z,z+h,'door')
        beam(s,(x-w/2-1,-13.6,z+h),(x+w/2+1,-13.6,z+h),1.6)
    if not shell:
        for side,angle in [(-1,34),(1,-16)]:
            s.pose(2.5+side*9.5,-13.7,0,angle)
            x=side*3.77
            s.box(x,0,10.8,7.5,1.05,14.5,'wood',sides=(1,2) if side>0 else (2,3))
            s.panel(x,-.53,10.8,7.5,14.5,'shutter')
        s.pose()
        s.box(2,-5,9,21,9,1.75,'wood',sides=(0,))
        s.face([(-2,-9.5,10.85),(8,-9.5,10.85),(8,-2.5,10.85),(-2,-2.5,10.85)],'teal')
        s.panel(2,10,1,21,24,'shelf')

def light_panel(s,w,h,x,y,z,offset):
    s.panel(x,y,z,w,h,'window')
    # Continue the projection across the opening onto the receiving wall.
    # Split the casements horizontally in the reserved 128-square E cell.
    anchor=s.point((x,y,z+h/2))
    axis=s.r[:,0]
    for c in s.charts:
        if c['key'] not in ('window','plaster') or 'room_uv' in c:continue
        rel=c['xyz']-anchor
        if np.max(abs(rel@s.r[:,1]))>5 or np.ptp(rel@s.r[:,1])>.001:continue
        c['room_uv']=np.column_stack([offset+rel@axis*1.25,192-rel[:,2]*1.65])
        assert c['room_uv'].min()>128 and c['room_uv'].max()<256

def loft(s,shell):
    # Framed limewash is one painted face per infill. Open up the actual
    # casement in the damaged wall and keep solid strips on both returns.
    for x1,x2,z1,z2 in [(-50,-44,37,66),(-44,-34,37,46),(-44,-34,58,66),(-34,-6,37,66)]:
        wall(s,x1,x2,-13,z1,z2,'plaster')
        if shell:wall(s,x1,x2,-12.86,z1,z2+.25 if z2==66 else z2,'plaster',True)
    for x in (-50,-31,-16,-6):
        beam(s,(x,-13.24,37),(x,-13.24,65),1.95)
    beam(s,(-16,-13.2,39),(-6,-13.2,54),1.6)
    beam(s,(-50,-13.3,55),(-42,-13.3,64),1.55)
    for z in (38.8,64.4):
        beam(s,(-50,-13.4,z),(-6,-13.4,z),1.8)
    for x in (-44,-34):beam(s,(x,-13,45.4),(x,-13,58.4),1.28)
    for z in (46,58):beam(s,(-45,-13,z),(-33,-13,z),1.5)
    if not shell:light_panel(s,10,12,-39,-13.2,46,148)
    s.pose(-50,8.5,0,-90)
    s.panel(0,0,37,43,29,'frame')
    if shell:wall(s,-21.5,21.5,.2,37,66.1,'plaster',True)
    s.pose(-28,30,0,180)
    s.panel(0,0,37,44,29,'frame')
    if shell:wall(s,-22,22,.15,37,66.28,'plaster',True)
    s.pose(-6,8.5,0,90)
    # The projecting window straddles the tie level. Break a real hole in
    # the flush gable behind the trim. Keep the broken reveal open.
    for a,b,lo,hi in [(-21.5,21.5,37,59),(-21.5,-8.5,59,66),(8.5,21.5,59,66)]:
        wall(s,a,b,0,lo,hi,'plaster')
        if shell:wall(s,a,b,.22,lo,hi,'plaster',True)
    for side in (-1,1):
        x=side*21
        beam(s,(x,0,37),(x,0,65.6),2)
        beam(s,(x,0,54),(side*11,0,65),1.7)
        beam(s,(x,0,65.5),(side*8.6,0,65.5),1.7)
        s.box(side*8.65,-2,58,1.2,5,14,'wood',top=False)
        beam(s,(side*7.7,0,52.5),(side*7.7,-4,58),1.35)
        beam(s,(side*21.6,0,65.3),(0,0,85.5),1.7)
    for z in (58,72):
        s.box(0,-2,z-.75,20,5.8,1.5,'wood')
        s.face([(-10,-4.9,z-.75),(-10,.9,z-.75),(10,.9,z-.75),(10,-4.9,z-.75)],'wood')
    beam(s,(0,0,72),(0,0,85.6),1.6)
    for pts in [[(-21.5,0,66),(-8.5,0,66),(-8.5,0,78.09)],
                [(8.5,0,66),(21.5,0,66),(8.5,0,78.09)],
                [(-8.5,0,72),(8.5,0,72),(8.5,0,78.09),(-8.5,0,78.09)],
                [(-8.5,0,78.09),(8.5,0,78.09),(0,0,86)]]:
        s.face(pts,'plaster')
        if shell:s.face([(x,.22,z) for x,y,z in reversed(pts)],'plaster')
    if not shell:light_panel(s,16.3,13,0,-4.26,58.5,224)
    s.pose()
    s.face([(-50,30,66),(-50,-13,66),(-50,8.5,86)],'plaster')
    if shell:
        s.face([(-49.8,-13,66),(-49.8,30,66),(-49.8,8.5,86)],'plaster')
        # Exposed room floor uses the existing continuous ceiling deck.
    for z,h in ((-30,65),(35,35),(70,24)):
        s.box(-42,18,z,8,8,h,'stone',top=False)
    s.box(-42,18,93.8,10.4,10.4,2.5,'stone')
    s.face([(-45,15,96.36),(-39,15,96.36),(-39,21,96.36),(-45,21,96.36)],'iron')

def roof(s,x1,x2,mid,half,head,peak,broken):
    # Shared supports, roof ends and lined planks. Cut the front slope in
    # damage so there is no coincident ghost panel behind the opening.
    house=x1==-50
    left=x1-(3 if house else .15)
    right=x2+(1.6 if x1==17 else 2.25)
    span=half+(5 if x1==-6 else 2.1)
    pitch=(peak-head)/half
    if not house:
        p=[(x2,mid-half,head),(x2,mid+half,head),(x2,mid,peak)]
        s.face(p,'plaster' if x1==17 else 'stone',uv=[(0,1),(1,1),(.5,0)])
        s.face([(x-.32,y,z) for x,y,z in reversed(p)],'wood',uv=[(.5,0),(1,1),(0,1)])
        # Close the inner end above the bearing wall.
        s.face([(x1+.05,y,z) for _,y,z in p],'stone',uv=[(0,1),(1,1),(.5,0)])
    def edge(x,side,d):
        return np.array([x,mid+side*d,peak-pitch*d],float)
    for side in (-1,1):
        def patch(a,b,start,end):
            q=[edge(x,side,d) for x,d in ((a,start),(b,start),(b,end),(a,end))]
            # True slope projection across all pitches and the short return.
            base=-15 if x1==-6 else left
            uv=[((x-base)*512/(140*184),hypot(y-mid,z-peak)*512/(140*168)) for x,y,z in q]
            if side<0:q,uv=q[::-1],uv[::-1]
            tile=[p+[0,0,1.3] for p in q]
            s.face(tile,'tile',uv=uv)
            s.face(q[::-1],'boards')
            for i,j in ((0,1),(1,2),(2,3),(3,0)):
                a0,b0=q[i],q[j]
                if abs(a0[1]-mid)<.01 and abs(b0[1]-mid)<.01:continue
                if max(a0[0],b0[0])<left+.01 and not house:continue
                s.face([a0,b0,tile[j],tile[i]],'beam')
        if broken and side==-1:
            for t in (left+.7,(left+right)*.5,right-.7):
                beam(s,edge(t,side,0),edge(t,side,span),1.85,'wood',True)
            beam(s,edge(left,side,span),edge(right,side,span),1.7)
            if house:patch(left,left+10,0,span)
        else:
            patch(left,right,0,span)
            if x1==-6 and side==-1:patch(-15,left,half,span)
    beam(s,(left,mid,peak+.9),(right,mid,peak+.9),2.82,'ridge',True)

def stair(s,shell):
    s.box(-32,-19.5,35,32,13,2,'boards')
    s.face([(-48,-26,35),(-48,-13,35),(-16,-13,35),(-16,-26,35)],'boards')
    for x in (-47,-33):
        beam(s,(x,-25,-19),(x,-25,35.5),2.1)
        beam(s,(x,-25,27),(x,-17,35),1.7)
    beam(s,(-33,-25,27),(-17,-25,34.4),1.8)
    beam(s,(-47,-25,34.4),(-16,-25,34.4),1.75)
    # Steeper flight, same landing and storey datum. Keep the 12 rises.
    foot=-54.
    going=(-26-foot)/12
    for x in (-47.25,-33.5):
        beam(s,(x,foot,.91),(x,-25,38.0),2.23,'wood',True)
        if shell:continue
        for i in (0,4,8,12):
            y=foot+i*going
            z=.45+i*36.55/12
            beam(s,(x,y,z-(12 if not i else 2.4)),(x,y,z+12.1),1.25)
        beam(s,(x,foot,12.4),(x,-26,48.95),1.46,'wood',True)
    if not shell:
        for x in (-47.25,-16.5):beam(s,(x,-26,48.9),(x,-13,48.9),1.36)
        beam(s,(-16.5,-26,35),(-16.5,-26,49.5),1.5)
        beam(s,(-33.5,-26,48.9),(-16.5,-26,48.9),1.38)
    for i in range(12):
        if shell and i in (3,4,9):continue
        y=foot+(i+.5)*going
        h=.36+(i+1)*36.64/12
        # Both ends terminate within the stringers. Share the vertices
        # along each tread, preserving the open gap under the nosing.
        a=[(x,y+d,h+z) for x in [-47.25] for d,z in ((-1.21,-1.38),(-1.21,0),(1.21,0),(1.21,-1.38))]
        s.strip([(-33.5,b,c) for x,b,c in a],a,'wood',grain=True,closed=False)

def shop(s,shell,plastered=False):
    base='plaster' if plastered else 'stone'
    s.box(35,17,-24,36,34,25.5,base,sides=(0,1,2),top=False)
    s.face([(17,0,1.5),(53,0,1.5),(53,34,1.5),(17,34,1.5)],'boards')
    # Interior header touches the underside of the rear pitch.
    beam(s,(17.5,31,32.9),(52,31,32.9),2.65)
    if plastered:
        s.box(35,32.5,1.5,36,3,30.5,'plaster',sides=(0,1,2),top=False)
    else:
        s.box(35,32.5,1.5,36,3,5.5,'stone',sides=(0,1,2),top=False)
        s.box(35,32.5,7,36,3,25,'frame',sides=(0,2),top=False)
        s.box(35,32.5,7,36,3,25,'wood',sides=(1,),top=False)
    s.box(17.6,31.8,1,1.2,4.4,31,'wood',sides=(0,1,3),top=False)
    for x,y in [(51.5,1.5),(51.5,32.5),(18,1.5)]:
        s.box(x,y,-19,4,4,26.6,base,sides=(0,1,2) if x>40 else (0,1,3))
        beam(s,(x,y,7.5),(x,y,31),2.5)
    for y in (1.5,32.5):
        beam(s,(16,y,31),(54,y,31),2.5)
        if y==1.5:
            for x,dx in [(18,7),(51.5,-7)]:beam(s,(x,y,23),(x+dx,y,30),1.7)
    beam(s,(53,0,31),(53,34,31),2.1)
    if not plastered:
        beam(s,(53.4,17,31),(53.4,17,44),1.55)
        for side in (-1,1):
            beam(s,(53.4,17,32),(53.4,17+side*8.15,37.7),1.35)
    for x,y,w,d in [(50,17,5,31),(38,3,22,5)]:
        s.box(x,y,.9,w,d,4.7,base,sides=(1,3) if x==50 else (0,2,3),top=shell)
        if not shell:
            s.box(x,y,5.5,w-.4,d-.4,5.4,'counter',sides=(1,3) if x==50 else (0,2,3),top=False)
    if shell:return
    s.box(35.9,3,10.7,20.5,7.7,1.55,'wood')
    s.box(50,17,10.7,7.7,33.7,1.55,'wood')
    s.panel(28.25,25,2,15,21,'shelf')
    s.box(28.25,28.1,2,15,6.1,21,'wood',sides=(1,3))
    for x,k,h in [(32.3,'folds',3.3),(42,'cream',2.2)]:
        s.box(x,3,12.25,9,5.5,h,k)
    beam(s,(51.8,2,28),(51.8,32,28),.92)
    for y in (3,31):beam(s,(51.8,y,28),(51.8,y,31),.82)
    # One physical hexagon. Both faces read upright, with the rim and
    # golden blades painted into the same patch. Use a single bent hanger.
    beam(s,(51.5,1.5,29.3),(51.5,-14,29.3),1.01,'iron')
    beam(s,(51.5,-13,29.4),(51.5,-13,26.1),.8,'iron')
    s.pose(51.5,-13,20.8,43)
    ring=[(5.65*cos(i*pi/3+pi/2),5.65*sin(i*pi/3+pi/2)) for i in range(6)]
    uv=[(.5+x/9.93,.5-z/11.5) for x,z in ring]
    prism(s,[(x,-.65,z) for x,z in ring],[(x,.65,z) for x,z in ring],'sign','brass',uv)
    s.pose()

def shirt(s,x,y,z,key,turn,stand=False):
    s.pose(x,y,z,turn)
    # The cut follows the four paintings. Collar and folds live on the
    # broad faces. Side strip gives thickness to the hem and shoulders.
    outline=[(-4.65,.3),(4.65,.3),(4.14,3.8),(6.6,2.1),(5.38,11.9),(2,12.8),
             (-2,12.8),(-5.38,11.9),(-6.6,2.1),(-4.14,3.8)]
    uv=[(.5+a/13.6,1-b/12.96) for a,b in outline]
    # Fan from an interior waist point keeps the notched underarms convex
    # within each triangle, without splitting at the painted sleeve seams.
    layers=[]
    for d in (-1,1):
        loop=[(a,d*(1.55-.08*abs(a)),b) for a,b in outline]
        layers.append(loop)
        tris=[(10,i,j) for i,j in [(0,1),(1,2),(2,4),(4,5),(5,6),(6,7),(7,9),(9,0)]]
        tris.extend([(2,3,4),(7,8,9)])
        if d>0:tris=[t[::-1] for t in tris]
        s.chart(loop+[(0,d*2.15,7)],tris,uv+[(.5,.46)],key,dim=[13.6,13])
    s.strip(layers[1],layers[0],key)
    # The welt takes only fabric from below the neckline.
    s.charts[-1]['uv']=s.charts[-1]['uv']*[.55,.085]+[.22,.54]
    if stand:
        beam(s,(0,0,-9),(0,0,13.8),1.45,'wood',True)
        for i in range(3):
            beam(s,(0,0,-8),(4.6*cos(i*2*pi/3),4.6*sin(i*2*pi/3),-12.14),1.02,'wood',False)
    else:
        beam(s,(0,0,12.3),(0,0,14.53),.53,'brass')
    s.pose()

def cutting(s):
    s.box(0,0,15.48,15,17.4,.28,'teal',sides=(1,2,3),top=False)
    s.face([(-7.5,-8.7,15.77),(7.5,-8.7,15.77),(7.5,8.7,15.77),(-7.5,8.7,15.77)],'cut')
    for back in (False,True):
        points=[];uv=[]
        for j,(x,d,h) in enumerate([(-7.5,.2,3),(-4,-.3,2.7),(1,.4,3.8),(4,-.4,3.2),(7.5,0,2.5)]):
            for y,z in [(-8.69,15.76),(-9.65,14.5),(-10+d,h)]:
                points.append((x,y+(.08 if back else 0),z-(.09 if back else 0)))
                uv.append((x/15+.5,(15.8-z)/13.4))
        tris=[]
        for i in range(4):
            for j in (0,1):
                k=3*i+j
                tris.extend([(k,k+1,k+4),(k,k+4,k+3)])
        s.chart(points,[v[::-1] for v in tris] if back else tris,uv,'teal',dim=[15,13])

def models():
    parts={}
    for shell in (False,True):
        s=Surface(A+"_Shell" if shell else "Standing",local=True)
        for func in (facade,loft,stair,shop):
            func(s,shell)
        roof(s,-50,-6,8.5,21.5,66,86,shell)
        roof(s,-6,17,8.5,21.5,37,52,shell)
        roof(s,17,53,17,17,32,44,shell)
        if not shell:
            shirt(s,51.8,10,13.55,'plum',76)
            shirt(s,51.8,24,13.55,'green',75)
            beam(s,(-27,-26,49),(-27,-29,49),.9)
            shirt(s,-27,-28.65,34.45,'saffron',1)
        parts[A+('_CON+PIL' if shell else '')]=s
    s=Surface("Fitting",local=True)
    shirt(s,0,0,12.5,'linen',0,True)
    parts[A+'_Fitting']=s
    s=Surface("Cutting",local=True)
    cutting(s)
    parts[A+'_Cutting']=s
    for name in ('Stock','Breakage'):
        s=Surface('Tailor'+name,local=True)
        if name=='Stock':
            for j in range(3):
                beam(s,(-12,-44+3*j,1.35),(9,-44+3*j,1.35),2.65,'wood',True)
            s.box(4,-40.7,2.7,9,7,3.8,'tile')
        else:
            for x,y,a,L in [(-29,-43,-32,7),(27,-16,16,10),(15,-20,-57,6)]:
                s.pose(x,y,0,a)
                beam(s,(-L,0,1.1),(L,0,2.3),2.2,'wood',True)
                s.pose(x+2,y-2,0,a+27)
                s.box(1,-.3,.05,5,4,1.1,'tile')
        parts[s.name]=s
    return parts

def register(c):
    # Keep joinery and illustration registration. Crop repeating painted
    # surfaces proportionally, including long strips folded over the edges.
    key=c["key"]
    if c.get('painted_caps'):return
    if key=='tile' and c['xyz'][:,2].max() < 10:
        # Loose tiles and the pile of roof stock sample at course scale.
        c['uv']=.5+(c['uv']-.5)*c['dim']*[.023,.025]
        return
    if key not in ('wood','board','boards','beam','stone','plaster','iron','ridge','brass'):return
    uv=c["uv"].copy()
    dim=np.array(c["dim"],float)
    if len(uv)==4 and np.ptp(c['xyz'][:,2])>0 and key=='wood' and np.ptp(uv[:2,0])<.001:
        dim=dim[::-1]
    if min(dim)<.001:raise ValueError((key,dim))
    if key in ('wood','beam','boards','iron','brass') and dim[1]>dim[0]:
        dim=dim[::-1]
        uv=uv[:,::-1]*[1,-1]+[0,1]
    a,b,u,v=cells[key]
    size=np.array([u-a-8,v-b-8])
    scale=min(4.5,*(size/dim))
    c['uv']=.5+(uv-.5)*dim*scale/size

def build(out):
    parts=models()
    paired='--paired' in sys.argv
    if paired:
        from sacristan import CART,cart,POS
        parts[CART]=cart()
    charts=[c for s in parts.values() for c in s.charts]
    layout(charts)
    RECT.update(cells)
    results=[];pivots={}
    for name,s in parts.items():
        local={A+'_Fitting':([-19,-50,0],24),A+'_Cutting':([15,-49,.22],-3)}
        for c in s.charts:
            register(c)
            if paired and name==CART:
                pivots[name]=POS
            elif name in local:
                pos,angle=local[name]
                pivots[name]=[*list(ROOT+rot(ANGLE)@pos),ANGLE+angle]
            else:
                c['xyz']=ROOT+c['xyz']@rot(ANGLE).T
        m=mesh(s)
        assert np.isfinite(m['vertices']).all()
        results.append(dict(asset_id=name,kind='model',meshes=[m]))
    (out/'bake').mkdir(exist_ok=True)
    (out/'bake/models.json').write_text(json.dumps(results))
    for model in results:
        for v in model['meshes'][0]['vertices']:
            v[12]+=.5;v[13]-=.5;v[14]+=.5;v[15]-=.5
    (out/'models.json').write_text(json.dumps(results,allow_nan=False))
    (out/'placements.json').write_text(json.dumps(pivots,indent=2))
    (out/'counts.json').write_text(json.dumps({m['asset_id']:len(m['meshes'][0]['vertices']) for m in results},indent=2))

if __name__=='__main__':build(Path(sys.argv[1]))

