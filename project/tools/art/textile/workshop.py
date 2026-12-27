"""Gallery 12 in Blender units. The two states share their elevations and bearings."""
from pathlib import Path
from math import cos, sin, pi
import sys
import json

import numpy as np

# Use the same strip topology, AO packer and tangent basis as the Alchemist.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "alchemist"))
from surfaces import Surface, rot, RECT
from prepare import mesh
from uv_fit import unwrap

A = "CSC_TAILORS_Textile_Workshop"
ROOT = np.array([9., -160., 0.])
ANGLE = 48
RACK = [5, -89, 0]
LOOM = [-7, -56, 0]
# Grounded CSC_TAILORS_Basket instances beside the incoming bale.
# x, y, scale and yaw in local Workshop space.
COTTON = [(-59.5, 14.5, .39, 18), (-47, 24, .38, -23)]
CELLS = dict(
    tile=(0, 0, 256, 144), plaster=(256, 0, 384, 128),
    stone=(384, 0, 512, 128), wood=(0, 144, 128, 272),
    ridge=(128, 144, 256, 208), fascia=(128, 208, 256, 272),
    brick=(256, 128, 384, 256), window=(384, 128, 512, 256),
    cloth=(0, 272, 96, 400), weft=(96, 272, 224, 336),
    warp=(96, 336, 224, 400), flax=(224, 272, 288, 400),
    clay=(288, 256, 384, 352), fan=(384, 256, 448, 320),
    char=(448, 256, 512, 320), madder=(384, 320, 512, 416),
    timber=(0, 400, 160, 456), red=(80, 456, 136, 512),
    dyed=(160, 400, 240, 512), board=(240, 400, 384, 512),
    sandstone=(384, 416, 512, 512), yarn=(288, 352, 384, 400)
)


def rail(s, p, q, d, h=None, key="wood", caps=False):
    axis = (0, 0, 1) if p[:2] != q[:2] else (0, 1, 0)
    s.beam(p, q, d, h or d, key, axis=axis, ends=caps)


def narrow_rod(s, p, q, d, caps=True):
    # A three-sided section for the thin round poles. The flat underside
    # keeps the cloth in contact along its entire width.
    p,q=map(np.asarray,(p,q))
    along=(q-p)/np.linalg.norm(q-p)
    side=np.cross([0,0,1],along)
    side/=np.linalg.norm(side)
    up=np.cross(along,side)
    rings=[[point+side*u*d+up*v*d for u,v in ((-.5,-.5),(.5,-.5),(0,.5))]
           for point in (p,q)]
    s.strip(*rings,"wood",grain=True)
    if caps:
        s.face(rings[0][::-1],"wood")
        s.face(rings[1],"wood")


def frame(s, x, y, a, b, z, width, height, key="wood"):
    def rect(offset, dz):
        return [(x+u*(a+offset),y+v*(b+offset),z+dz)
                for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    def section(i):
        return [rect(u*width/2,v*height/2)[i] for u,v in ((1,-1),(1,1),(-1,1),(-1,-1))]
    for i in range(4):
        if key=="fascia":
            a0,a1=section(i),section((i+1)%4)
            for k in range(4):
                t=(k+1)%4
                s.face([a0[k],a1[k],a1[t],a0[t]],key if k%2==0 else "wood")
                if k==2:  # inside lintel starts along its upper edge
                    s.charts[-1]["uv"]=1-s.charts[-1]["uv"]
        else:
            s.strip(section((i+1)%4),section(i),key,grain=True)


def living_room(s, shell):
    # The existing east and south infill now belongs to a private room.
    # A passage through the partition links it to the clear centre of the loft.
    for y,depth in [(-12,30),(20,14)]:
        s.box(1,y,37,2.8,depth,23,"plaster",sides=(1,3),top=False)
    for y in (3,13):
        rail(s,(1,y,37),(1,y,55),3.4,1.9)
    rail(s,(1,1,55),(1,15,55),3.4,2.1)
    s.box(1,8,56,2.8,10,4,"plaster",sides=(1,3),top=False)
    # Keep the timber post at x=19. The window sits in the bay next to
    # the partition. The two sides of the plaster remain visible in damage.
    def infill(x,z,width,height):
        s.box(x,27.5,z,width,3.2,height,"plaster",sides=(0,2),top=False)
    infill(27,38,16,22)
    if shell:
        for x in (2.8,17.2):
            infill(x,38,3.6,22)
        infill(10,38,10.8,6.6)
        infill(10,53.4,10.8,6.6)
        for x in (5.11,14.89):
            rail(s,(x,27.5,44),(x,27.5,54),1.45,3.8)
        for z in (44.92,53.08):
            rail(s,(4.5,27.5,z),(15.5,27.5,z),3.8,1.4)
    else:
        infill(10,38,18,22)
        s.pose(10,29.18,0,180)
        s.panel(0,0,43,18,12,"window")
        c=s.charts[-1]
        c["room_uv"]=[5,133]+c["uv"]*[118,78]
        s.pose()


def masonry(s, shell):
    # From the doorway the wall backs and the back of the lintel are visible.
    for x,y,w,d in [(36,0,4,60), (0,28,68,4), (0,-28,68,4),
                    (-36,16,4,28), (-36,-25.5,4,9)]:
        first=len(s.charts)
        s.box(x,y,-34,w+1,d+1,43,"stone",sides=(0,2) if w>d else (0,1,2,3))
        # A separate below-grade course keeps the foundation on the AO
        # sheet even when the exposed surface is very short on level ground.
        for chart in s.charts[first:]:
            p=chart["xyz"]
            if np.ptp(p[:,2])==0:
                continue
            if not (abs(p[:,0].mean())>38 or abs(p[:,1].mean())>30):
                continue
            q=np.copy(p[:2])
            q[:,2]=-.3
            chart["xyz"]=np.concatenate((p[:2],q,p[2:]))
            chart["uv"]=np.array([(0,1),(1,1),(0,.31),(1,.31),(1,0),(0,0)])
            chart["tri"]=np.array([(0,1,3),(0,3,2),(2,3,4),(2,4,5)])
        if shell and y==28:
            for sign in (-1,1):
                s.box(sign*21.5,y,9,25,d,25,"plaster",sides=(0,2),top=False)
                rail(s,(sign*8.15,y,13),(sign*8.15,y,29),2.3,4.6)
            for z in (14.2,27.8):
                rail(s,(-9,y,z),(9,y,z),4.6,2.1)
            s.box(0,y,9,18,d,4.5,"plaster",sides=(0,2),top=False)
            s.box(0,y,28.5,18,d,5.5,"plaster",sides=(0,2),top=False)
        else:
            s.box(x,y,9,w,d,25,"plaster",sides=(0,2) if w>d else (0,1,2,3),top=False)
    for y in (-25.5,5.6,26.5):
        s.box(-37,y,8.9,5,6.8,24.5,"sandstone",sides=(0,2,3),top=False)
    for i in (-1,1):
        s.box(-38,-9.5+15.2*i,-25,6,5.4,34.3,"stone")
    rail(s, (-37,-24,32.6),(-37,5,32.6),5.5,3.8,caps=True)
    for x in (-17,10,35):
        rail(s,(x,-30,8),(x,-30,34),3.7,2.4)
    s.box(-43.4,-9.5,-18,9.2,22.9,18.32,"sandstone")
    # Ground floor light and spill. A single UV3 projection across the reveal.
    # Position on the long rear elevation so the yard and loom stay unobstructed.
    s.pose(0,30,0,180)
    if not shell:
        s.panel(0,-.08,11,30,20,"window")
        c = s.charts[-1]
        c["room_uv"] = [5,133]+c["uv"]*[118,78]
    s.pose()
    # Full depth floor with an inward-facing soffit.
    s.box(0,0,33.6,78,62,3.4,"board")
    s.face([(-39,31,33.6),(39,31,33.6),(39,-31,33.6),(-39,-31,33.6)],"board")
    frame(s,0,0,36.8,28.8,38,4.5,3.1)
    posts = [(-36,i) for i in (-28,-9.3,9.3,28)]
    posts += [(i,j) for j in (-28,28) for i in (-17,1,19,36)]
    posts += [(36,i) for i in (-9.3,9.3)]
    for x,y in posts:
        rail(s,(x,y,38),(x,y,60),4.4)
    s.box(18,-27.5,38,35.8,3.2,22,"plaster",sides=(0,2),top=False)
    s.box(35,0,38,3.5,54,22,"plaster",sides=(1,3),top=False)
    living_room(s,shell)
    frame(s,0,0,36.5,28.5,61,5.4,6)
    for x in (-1,36):
        for y in (-31,-76):
            s.box(x,y,-24,4.4,4.4,25,"stone")
            rail(s,(x,y,1),(x,y,43),4.4)
    frame(s,17.5,-53.5,18.5,22.5,38,4.25,12,"fascia")
    # Seat the low ridge into a supported stud, including the damaged state.
    rail(s,(17.5,-76,43),(17.5,-64,58),3.5)
    rail(s,(17.5,-30,43),(17.5,-30,60),3.5)
    rail(s,(17.5,-64,58),(17.5,-30,58),3.5)
    rail(s,(-36,0,61),(36,0,61),4)
    for x in (-9,9):
        rail(s,(x,0,61),(x,0,89),3.6)
    rail(s,(-10,0,88),(10,0,88),3.4)


def fan(s, pt, ang, size):
    s.pose(*pt,ang)
    poly=[(-4,0),(4,0),(3.3,4.1),(0,6.6),(-3.3,4.1)]
    # Thin pressed crest. Preserve the painted outline from both sides,
    # with a separate reverse normal, instead of a ring of tiny edge faces.
    for y in (-.025,.025):
        outline = poly if y<0 else poly[::-1]
        s.face([(u*size,y,h*size) for u,h in outline],"fan",
               uv=[(.5+u/8,1-h/6.6) for u,h in outline])
    s.pose()


def roof(s, small, shell):
    # Local perimeter is counter-clockwise. A shed abuts the gallery along
    # its north edge. Its long ridge continues all the way to the plaster.
    if small:
        corners=[(-4,-80),(39,-80),(39,-29),(-4,-29)]
        ridge=[(17.5,-64),(17.5,-64),(17.5,-29),(17.5,-29)]
        eave, peak = 46.5,62.2
    else:
        corners=[(-41,-33),(41,-33),(41,33),(-41,33)]
        ridge=[(-9,0),(9,0),(9,0),(-9,0)]
        eave, peak = 66,91
    def point(i,t):
        x,y=np.array(corners[i])*(1-t)+np.array(ridge[i])*t
        return (x,y,eave+(peak-eave)*t**1.29)
    def slope(a,b,d,e,reverse=False):
        pts=[a,b,d] if d==e else [a,b,d,e]
        along=np.subtract(b,a).astype(float)
        along/=np.linalg.norm(along)
        cross=np.cross(along,np.subtract(e,a))
        up=np.cross(cross/np.linalg.norm(cross),along)
        # Unfold the two slope segments around the same eave. A common
        # length per pixel keeps the courses continuous through the kick.
        mid=(np.array(point(i,0))+point(j,0))/2
        origin=mid.copy()
        distance=0
        if a[2]>eave:
            delta=np.array(a)-mid
            cross_slope=delta-along*np.dot(along,delta)
            origin+=cross_slope
            distance=np.linalg.norm(cross_slope)
        scale=100/248
        xy=(np.array(pts)-origin)@np.array([along,up]).T
        uv=[.5,.96] + (xy+[0,distance])*[1/100,-1/(136*scale)]
        if reverse:
            s.face([(x,y,z-2.1) for x,y,z in pts[::-1]],"board",uv=uv[::-1])
        else:
            s.face(pts,"tile",uv=uv)
    for i in range(4):
        j=(i+1)%4
        if small and i==2:
            continue
        p,q=point(i,0),point(j,0)
        # Mitre closed corners. Only the two abutting ends on the
        # lower shelter require caps. Keep grain straight along each run.
        ends=[]
        for k,pos in ((i,p),(j,q)):
            x,y=pos[:2]
            dx,dy=((-1,-1),(1,-1),(1,1),(-1,1))[k]
            if small and k in (2,3):
                dy=0
            ends.append([(x+dx*t,y+dy*t,eave-1.6+z)
                         for t,z in ((1.3,-1.775),(1.3,1.775),(-1.3,1.775),(-1.3,-1.775))])
        s.strip(ends[1],ends[0],"wood",grain=True)
        if small and i==1:
            s.face(ends[1][::-1],"wood")
        if small and i==3:
            s.face(ends[0],"wood")
        lost = shell and i in (0,3)
        for t,u in [(0,.38),(.38,1)]:
            if not lost:
                for reverse in [False,True]:
                    slope(point(i,t),point(j,t),point(j,u),point(i,u),reverse)
            if not (small and i==3):
                low,high=point(i,t),point(i,u)
                rail(s,(*low[:2],low[2]-2.75),(*high[:2],high[2]-2.75),3.5,3.1,caps=shell)
                if not shell or i!=0:
                    start=len(s.charts)
                    rail(s,low,high,3.85 if not small else 3.8,3.65,"ridge",shell or (t==0 and i==2 and not small))
                    distances=np.linalg.norm(np.diff([point(i,r) for r in (0,.38,1)],axis=0),axis=1)
                    s.charts[start]["ridge_offset"]=(distances[0] if t else 0)-sum(distances)/2
        if lost:
            for v in (.32,.66):
                def r(t):
                    a,b=np.array(point(i,t)),np.array(point(j,t))
                    return tuple(a*(1-v)+b*v-[0,0,3.4])
                rail(s,r(0),r(.38),2.25)
                rail(s,r(.38),r(1),2.25)
    rail(s,point(0,1),point(2,1),4.5,4.1,"ridge",True)
    if not shell:
        for i in ([0,1] if small else [0,1,2,3]):
            fan(s,point(i,0),[-43,0,135,-90][i],.91 if small else 1)
        if not small:
            fan(s,(-41,0,eave),-90,.9)
    if not small:
        # The flue bears on a wider stone foot below the receiving room.
        # Split at the loft floor to keep brick courses at the upper scale.
        s.box(-29,9,-34,10.5,11,43,"stone")
        s.box(-29,9,9,9,9.5,28,"brick",top=False)
        s.box(-29,9,37,9,9.5,53,"brick",top=False)
        s.box(-29,9,89,10.8,11,2.6,"brick")
        s.turn(-29,9,[(91,3),(97.6,3),(97.6,2.2),(94,2.2)],"ridge",6,False)
        s.disk(-29,9,94,2.22,"char",6)

def drape(s, x,y,z,w,h, key):
    # Draped over the beam with a return visible from inside.
    near, far = y-w/2,y+w/2
    pts=[(x-.75,far,z-h),(x-.75,near,z-h),(x,near,z),(x,far,z)]
    s.face(pts,key)
    s.face([(x+.15,y,z) for x,y,z in pts[::-1]],key,uv=[(0,0),(1,0),(1,1),(0,1)])
    s.face([(x,far,z),(x,near,z),(x+3,near,z),(x+3,far,z)],key)
    s.face([(x+3,near,z-4),(x+3,far,z-4),(x+3,far,z),(x+3,near,z)],key)
    # Measure from the top of the hanging front, across the rail and down
    # the return. The exposed reverse has the same pattern as the front.
    drop=np.hypot(h,.75)
    for chart,run in zip(s.charts[-4:], ((drop,drop,0,0), (0,0,drop,drop),
                                         (0,0,3,3), (7,7,3,3))):
        chart["cloth_offset"]=np.column_stack((y-chart["xyz"][:,1],np.array(run)-drop/2))


def drying_length(s, width, drop, key, band, density):
    """Cloth over a rail at local Z=52. Local -Y faces the street."""
    # A shallow centre fold, a free hem and a shorter return into the loft.
    section=[(-2.2,53.35-drop),(-1.35,48),(-1.35,53.35),
             (1.35,53.35),(1.35,46)]
    run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(section,axis=0),axis=1))]
    points=[]
    uv=[]
    triangles=[]
    for i,((y,z),v) in enumerate(zip(section,run)):
        for side in (-1,0,1):
            fold=(1-abs(side))*(.85 if i==0 else .44 if i==1 else 0)
            points.append((side*width/2,y-fold,z+(.62*side if i==0 else 0)))
            uv.append(((side+1)/2,1-v/run[-1]))
        if i:
            for k in (3*i-3,3*i-2):
                triangles.extend([(k,k+1,k+3),(k+1,k+4,k+3)])
    for reverse in (False,True):
        lining=[(x,y+.14 if i//3<2 else y-.14 if i//3==4 else y,
                 z-.14 if i//3 in (2,3) else z) for i,(x,y,z) in enumerate(points)]
        s.chart(lining if reverse else points,
                [t[::-1] for t in triangles] if reverse else triangles,
                uv,key,dim=[width,run[-1]])
        s.charts[-1]["drying"]=(band,density)


def loft_cloth(s,x,y,width,hem,band):
    """Dry plain lengths across the room, perpendicular to the open bays."""
    # Keep each length within one unpatterned colour of the yarn painting.
    # The free edge shifts towards the room and hangs slightly unevenly.
    l,r=x-width/2,x+width/2
    points=[(l+.35,y+.72,hem),(r-.2,y+.72,hem+.68),(r,y,56.2),(l,y,56.2)]
    uv=[(0,1),(1,1),(1,0),(0,0)]
    tri=[(0,1,2),(0,2,3)]
    for reverse in (False,True):
        s.chart([(u,q+.12*reverse,z) for u,q,z in points],
                [t[::-1] for t in tri] if reverse else tri,
                uv,"yarn",dim=[width,56.2-hem])
        s.charts[-1]["drying"]=((band-292)/88,1.15)


# Rail Y, then centre X, width, hem height and painted yarn band per length.
# Stagger the sets seen through the rear posts. Keep a passage through the
# middle and leave room for the chimney between the north and south runs.
SAFFRON, GREEN, PALE = 317, 335, 370
DRYING_ROWS = (
    (23.4, ((-26.4,9,39.6,SAFFRON), (-8.8,8,42.4,GREEN))),
    (17.6, ((-29.3,7.6,41.7,GREEN), (-14,8,39.3,PALE))),
    (-3.3, ((-26.4,9,39,PALE), (-13.4,8.5,41.7,GREEN))),
    (-9.3, ((-26.8,8.2,40.4,GREEN), (-16.3,7,38.5,PALE))),
    (-16.6,((-27.5,9,42,SAFFRON), (-8.6,9.4,39.7,SAFFRON))),
)


def gallery(s):
    drape(s,-39.9,11.8,39.7,15.2,27,"cloth")
    # Span the front bays from post to post, leaving the corner open.
    narrow_rod(s,(-39,-9.3,52),(-39,9.3,52),2.35)
    narrow_rod(s,(-36,-31,52),(1,-31,52),2.35)
    s.pose(-39,-1.1,0,-90)
    drying_length(s,10.8,13.4,"weft",.51,2.1)
    s.pose(-26.6,-31,0)
    drying_length(s,12.4,27.5,"dyed",.5,2.65)
    s.pose(-10.6,-31,0)
    drying_length(s,8,18.3,"weft",.70,1.9)
    s.pose()
    for y,lengths in DRYING_ROWS:
        narrow_rod(s,(-36,y,57.1),(1,y,57.1),1.8,False)
        for x,width,hem,band in lengths:
            loft_cloth(s,x,y,width,hem,band)



def yard(s):
    # The equipment shares the loom foot. Absolute dimensions are retained
    # here until the independent terrain pivot is taken out at export.
    s.pose(*LOOM,3)
    for y in (-12.7,12.7):
        rail(s,(-6,y,1),(7,y,25),2.35)
        # Upper cut is visible. The lower end is housed in the foot.
        post=s.charts[-1]["xyz"]
        end=post[5:9]
        s.pose()
        s.face(end,"wood")
        s.pose(*LOOM,3)
        rail(s,(11,y,1),(5,y,21),2.25)
        rail(s,(-9,y,1),(13,y,1),2.3,caps=True)
    for x,z in [(5.7,22),(-6.6,2.1),(10,2.3),(-2.8,10)]:
        narrow_rod(s,(x,-14.5,z),(x,14.5,z),2.1)
    for i in range(6):
        y=9.25-i*3.7
        pts=[(-7.3,y+1.57,2),(-7.3,y-1.57,2),(.85,y-1.57,15.6),(.85,y+1.57,15.6)]
        # Sample successive bands of one warp, including the reverse.
        for face in (pts,[(x+.16,y,z) for x,y,z in pts[::-1]]):
            s.face(face,"warp",uv=[(0,0),(1,0),(1,1),(0,1)] if face is not pts else None)
            s.charts[-1]["band"]=i
    s.strip([(.65,11.15,15.3),(4.55,11.15,23.5),(7.2,11.15,23.5),(7.2,11.15,19)],
            [(.65,-11.15,15.3),(4.55,-11.15,23.5),(7.2,-11.15,23.5),(7.2,-11.15,19)],
            "weft",closed=False)
    c=s.charts[-1]
    c["tri"]=c["tri"][:,::-1]
    # A shuttle left partway through the warp, with yarn still on the spindle.
    narrow_rod(s,(-4.42,-11,7.88),(-3.46,4,9.54),1.3)
    rail(s,(-4.18,-7,8.35),(-3.87,-2,8.9),1.95,2.1,"dyed",True)
    s.pose()
    # Two sheaves from the last delivery
    # lean together against the corner, outside the delivery threshold.
    for p,q in [((-37,-39,1),(-36,-32,23)),((-30,-40,1),(-31,-32,21))]:
        half=(np.array(q)-p)/2
        axis=half/np.linalg.norm(half)
        lateral=np.cross(axis,[1,0,0])
        lateral/=np.linalg.norm(lateral)
        first=len(s.charts)
        s.turn(0,0,[(-1,3.5),(np.linalg.norm(half),2.6),(2*np.linalg.norm(half),3.35)],"flax",4)
        for c in s.charts[first:]:
            c["xyz"]=p+c["xyz"]@np.array([np.cross(lateral,axis),lateral,axis])
    # Raw fibre is stored in the angle between the hall and the loom.
    for x,y,z in [(-8,-36,10)]:
        s.turn(x,y,[(z-10,3),(z,2.38),(z+10,3.3)],"flax",4)


def tenter(s):
    # The rail, hanging length, dye bath and paddle share one ground pivot.
    s.pose(0,0,0,68)
    for y in (-14.5,14.5):
        s.box(0,y,-18,3.25,3.25,46,"wood")
    narrow_rod(s,(0,-18,25),(0,18,25),2.3)
    s.turn(-7,1,[(-1,6.7),(7.7,9.25),(9.5,9),(10.7,9.5),
                 (10.7,8.35),(8.2,8.15)],"clay",8,False)
    s.disk(-7,1,8.6,8.16,"red",8)
    # A single cloth narrows into the bath. The loose tail hangs behind
    # the rail. Each side is visible through the gaps between the posts.
    rows=[(-7.3,1.8,8.34,4.0),(-5.2,1.1,13.8,5.6),(-1.35,0,26.24,7.3),
          (1.36,0,26.24,7.3),(2.32,-.35,16.3,7.05),(2.1,-.8,13.3,6.9)]
    pts=[]
    for i,(x,y,z,half) in enumerate(rows):
        for k in (-1,0,1):
            fold=(1-abs(k))*(.62 if i in (0,1,4,5) else .08)
            pts.append((x-fold,y+k*half,z+(.62*k if i==5 else 0)))
    tri=[]
    for i in range(len(rows)-1):
        for k in (3*i,3*i+1):
            tri.extend([(k,k+3,k+1),(k+1,k+3,k+4)])
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(pts)[1::3],axis=0),axis=1))]
    uv=[(.5+k*half/14.6,t/dist[-1]) for t,(*_,half) in zip(dist,rows) for k in (-1,0,1)]
    for reverse in (False,True):
        # A small physical separation avoids coincident reverse faces.
        layer=[(x+(.17 if i//3<2 else -.17 if i//3>3 else 0),y,
                z-(.16 if i//3 in (2,3) else 0)) for i,(x,y,z) in enumerate(pts)]
        s.chart(layer if reverse else pts,[t[::-1] for t in tri] if reverse else tri,
                uv,"dyed",dim=[14.6,dist[-1]])
        s.charts[-1]["dipped"]=True
    narrow_rod(s,(-9,-2,7.1),(-14,-10.4,19.5),1.6)
    # The roots are within reach of the bath, angled away from the access path.
    s.pose(-14,-1,0,18)
    s.box(0,0,-1,10.6,8.5,6,"board",top=False)
    s.face([(-5.3,-4.25,5),(5.3,-4.25,5),(5.3,4.25,5),(-5.3,4.25,5)],"madder")
    s.pose()


def build(out):
    parts={}
    for shell in [False,True]:
        s=Surface(A+("_Shell" if shell else "_Mesh"),local=True)
        masonry(s,shell)
        roof(s,False,shell)
        roof(s,True,shell)
        if not shell:
            gallery(s)
        parts[A+("_CON+PIL" if shell else "")]=s
    for suffix,recipe in [("Loom",yard),("Rack",tenter)]:
        s=Surface(A+"_"+suffix,local=True)
        recipe(s)
        parts[s.name]=s
    unwrap([c for s in parts.values() for c in s.charts], CELLS)
    result=[]
    pivots={}
    saved=RECT.copy()
    try:
        RECT.update(CELLS)
        for name,s in parts.items():
            pivot=None
            for c in s.charts:
                if name.endswith("_Loom"):
                    c["xyz"]-=LOOM
                    pivot=LOOM
                elif name.endswith("_Rack"):
                    pivot=RACK
                else:
                    c["xyz"]=ROOT+c["xyz"]@rot(ANGLE).T
            if pivot is not None:
                pivots[name]=[*list(ROOT+rot(ANGLE)@pivot),ANGLE]
            m=mesh(s)
            v=np.array(m["vertices"])
            assert np.isfinite(v).all(), name
            result.append(dict(asset_id=name,kind="model",meshes=[m]))
    finally:
        RECT.clear()
        RECT.update(saved)
    # The reused AO worker assumes the Alchemist lower-left quadrant.
    # Preserve that frame in the bake input only.
    (out/"bake").mkdir(exist_ok=True)
    (out/"bake/models.json").write_text(json.dumps(result))
    for model in result:
        for v in model["meshes"][0]["vertices"]:
            v[13]-=.5
            v[15]-=.5
    (out/"models.json").write_text(json.dumps(result,allow_nan=False))
    (out/"placements.json").write_text(json.dumps(pivots,indent=2))


if __name__=="__main__":
    build(Path(sys.argv[1]))
