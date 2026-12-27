"""Terrace studies. Editable Worked-only Blender trials using Gallery 12 painted panels."""
from pathlib import Path
import json
import sys
import numpy as np
from workshop import (Surface, masonry, living_room, roof, frame, rail, fan, LOOM, rot,
                      narrow_rod, drape, yard, SAFFRON, GREEN, PALE, CELLS, unwrap)


def room_roof(s):
    # A shorter hip with the ridge turned to run over the long room axis.
    # Unfold each kick in the roof at the same scale as the loom canopy.
    corners = [(-4,-33),(39,-33),(39,33),(-4,33)]
    crests = [(17.5,-17),(17.5,-17),(17.5,17),(17.5,17)]

    def point(i,t):
        x,y=np.array(corners[i])*(1-t)+np.array(crests[i])*t
        return (x,y,66+15.7*t**1.29)

    for i in range(4):
        j=(i+1)%4
        p,q=point(i,0),point(j,0)
        axis=np.subtract(q,p)
        axis/=np.linalg.norm(axis)
        mid=(np.array(p)+q)/2
        distance=0
        lengths=np.linalg.norm(np.diff([point(i,r) for r in (0,.38,1)],axis=0),axis=1)
        for k,(t,u) in enumerate(((0,.38),(.38,1))):
            a,b,c,d=point(i,t),point(j,t),point(j,u),point(i,u)
            pts=[a,b,c] if c==d else [a,b,c,d]
            across=np.subtract(d,a)
            across-=axis*np.dot(across,axis)
            run=np.linalg.norm(across)
            xy=np.column_stack(((np.array(pts)-mid)@axis,(np.array(pts)-a)@(across/run)+distance))
            uv=[.5,.96]+xy*[.01,-2.48/136]
            s.face(pts,"tile",uv=uv)
            s.face([(x,y,z-2.1) for x,y,z in pts[::-1]],"board",uv=uv[::-1])
            distance+=run
            rail(s,(*a[:2],a[2]-2.75),(*d[:2],d[2]-2.75),3.2,3.1)
            first=len(s.charts)
            rail(s,a,d,3.85,3.65,"ridge",not k)
            s.charts[first]["ridge_offset"]=sum(lengths[:k])-sum(lengths)/2
        fan(s,p,[-43,0,135,-90][i],.87)
    frame(s,17.5,0,21.5,33,64.4,2.6,3.55)
    rail(s,point(0,1),point(2,1),4.5,4.1,"ridge",True)


def low_roof(s,upper):
    # The entrance is at local -X and the back wall at +X. Run both tile
    # fields to the back, independent of the camera or Quarter rotation.
    left,right,eave=(-33,33,65.8) if upper else (-80,-29,46.5)
    def height(x):
        return eave+.18*(39-x)
    run=43*np.hypot(1,.18)
    half=(right-left)/2
    pts=[(-4,left,height(-4)),(39,left,eave),(39,right,eave),(-4,right,height(-4))]
    # Sample the original pitched roof tile scale along the new slope.
    uv=[(.5+u/100,.96-v*2.48/136) for u,v in
        [(-half,run),(-half,0),(half,0),(half,run)]]
    s.face(pts,"tile",uv=uv)
    s.face([(x,y,z-2.1) for x,y,z in pts[::-1]],"board",uv=uv[::-1])
    for y in (left,right):
        rail(s,(-4,y,height(-4)-2),(39,y,eave-2),2.65,3.8,caps=True)
        if upper or y==left:
            rail(s,(-4,y,height(-4)),(39,y,eave),3.05,2.7,"ridge",True)
    for x in (-4,39):
        rail(s,(x,left-.9,height(x)-1.9),(x,right+.9,height(x)-1.9),2.7,3.7,caps=True)
    mid=(left+right)/2
    for a,b in [(left,mid),(mid,right)]:
        rail(s,(-4,a,height(-4)),(-4,b,height(-4)),3.1,2.9,"ridge",True)
    fan(s,pts[0],-43,.73)
    if upper:
        fan(s,pts[3],-90,.73)
        # Close the two sloping side walls and extend the door elevation
        # up to the high beam. The original upper windows stay in place.
        for y in (-29,29):
            wall=[(-2.2,y,62),(37.2,y,62),(37.2,y,height(37.2)-2),(-2.2,y,height(-2.2)-2)]
            s.face(wall if y<0 else wall[::-1],"plaster")
            rail(s,(-2,y,height(-2)-3),(37,y,height(37)-3),3.75,2.85)
            rail(s,(19,y,62),(19,y,height(19)-2),3.2)
        s.box(-1,0,62,2.8,58,height(-1)-64,"plaster",sides=(1,3),top=False)
        for y in (-28,-9.3,9.3,28):
            rail(s,(-1,y,62),(-1,y,height(-1)-2),3.55)
        rail(s,(-1,-30,height(-1)-3),(-1,30,height(-1)-3),4.3,3)
    else:
        # Keep the open weave below the raised beam facing the loom.
        for y in (-76,-53.5,-31):
            rail(s,(-1,y,43),(-1,y,height(-1)-2),3.5)
            rail(s,(-2,y,height(-2)-3),(37,y,height(37)-3),3.4,3.25)
        rail(s,(-1,-78,height(-1)-3),(-1,-30,height(-1)-3),3.5)


def stairs(s,inset=False,timber=False):
    # Local -X is the entrance wall. Cut every stone, including the guard
    # cap and foundation, to that plane. The eighth riser meets the landing.
    start,landing,end=-38.,-17.35,-7.95
    low,high=-42.35,-29.95
    n=8
    rise=37.6/n
    run=(landing-start)/(n-1)
    # Continuous plinth and cheek wall. The other side is the receiving hall.
    if not timber:
        s.box((start+end)/2,low,-7,end-start,1.35,13.8,"stone")
    s.box(end,(low+high)/2,-7,1.1,high-low,13.8,"stone")
    s.box((start+end)/2,(low+high)/2,-7,end-start,high-low,7.01,
          "stone",sides=(3,),top=False)
    s.box((landing+end)/2,(low+high)/2,6.8,end-landing,high-low,30.8,
          "plaster",sides=(0,1,2),top=False)
    if timber:
        # A stepped wall follows the treads below the open banister.
        s.box((start+end)/2,low+.65,-7,end-start,1.3,7+rise,"stone",
              sides=(0,),top=False)
        s.box((start+run+end)/2,low+.65,rise,end-start-run,1.3,6.8-rise,
              "stone",sides=(0,),top=False)
    else:
        s.face([(start,low,6.8),(landing,low,6.8),(landing,low,38.2),
                (start,low,7.4)],"plaster")
    # Keep the ashlar faces upright and stagger the painted slab seams.
    for i in range(n):
        x=start+i*run
        h=(i+1)*rise
        s.face([(x,low,h-rise),(x,low,h),(x,high,h),(x,high,h-rise)],"stone")
        next_x=x+run if i<n-1 else end
        s.face([(x,low,h),(next_x,low,h),(next_x,high,h),(x,high,h)],"sandstone")
        if i<n-1:
            s.charts[-1]["step"]=i
            if timber and i>0:
                s.face([(x,low,6.8),(next_x,low,6.8),(next_x,low,h),(x,low,h)],"plaster")
    if timber:
        # House the posts into the first, third, sixth and landing treads.
        # The handrail meets the existing rail running alongside the room.
        first=start+run/2
        top=landing+.75
        for i in (0,2,5,7):
            x=first+i*run if i<7 else top
            z=13.6+(46.5-13.6)*(x-first)/(top-first)
            newel=i in (0,7)
            rail(s,(x,low,(i+1)*rise-2.1),(x,low,z+(1.6 if newel else 0)),
                 2.48 if newel else 1.65,caps=newel)
        rail(s,(first,low,13.6),(top,low,46.5),2.3,2.1)
        rail(s,(first,low,4.2),(top,low,37.45),2.15,2.4)
        return
    # Vertical cut ends meet both piers without the bottom of a sloped
    # beam protruding beyond the entrance. The upper stones are copings.
    def coping(y,width,z0,z1,thickness,key):
        def section(x,h):
            return [(x,y+dy,h+dz) for dy,dz in
                    [(-width/2,-thickness),(width/2,-thickness),
                     (width/2,0),(-width/2,0)]]
        a,b=section(start,z0),section(landing,z1)
        s.strip(a,b,key,grain=True)
        s.face(a[::-1],key)
        s.face(b,key)
    coping(low,2.65,8.65,43.9,8.6,"stone")
    coping(low,3.35,10.15,45.4,2.05,"sandstone")
    s.box(start+1.85,low,-4,3.65,3.7,15.2,"stone")
    s.box(start+1.95,low,11.15,3.9,4.05,1.15,"sandstone")
    for x in ((landing,) if inset else (landing,end)):
        s.box(x,low,6.8,3.1,3.2,38.3,"stone")
        s.box(x,low,45,3.9,3.9,1.35,"sandstone")
    if not inset:
        s.box((landing+end)/2,low,36.4,end-landing,2.75,8.2,"stone")
        s.box(end,(low+high)/2,36.4,2.75,high-low,8.2,"stone")
        rail(s,(landing,low,44.7),(end,low,44.7),3.36,1.88,"sandstone")
        rail(s,(end,low,44.7),(end,high,44.7),3.36,1.88,"sandstone",True)
    xyz=np.concatenate([c["xyz"] for c in s.charts])
    assert abs(xyz[:,0].min()-start)<1e-6


def drying(s,y,x,w,z,hem,band,skew):
    # Separate double-sided lengths over their rods. Offset the free hems
    # and keep the short return on the other side of the pole.
    rings=[(-1.35-skew,hem),(-.86,z-.3),(-.42,z+.8),(.55,z+.8),(.9,z-5.3)]
    run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(rings,axis=0),axis=1))]
    points,uv,tri=[],[],[]
    for i,((offset,h),v) in enumerate(zip(rings,run)):
        for j in (-1,0,1):
            points.append((x+j*w/2+(skew*1.1 if i==0 else 0),
                           y+offset-(1.05 if i==0 and j==0 else .5 if i==1 and j==0 else 0),
                           h+(.65*j*skew if i==0 else 0)))
            uv.append(((j+1)/2,1-v/run[-1]))
        if i:
            for a in (3*i-3,3*i-2):
                tri.extend([(a,a+1,a+3),(a+1,a+4,a+3)])
    for back in (False,True):
        reverse=[(u,v+(.1 if i<6 else -.1 if i>=12 else 0),h-(.1 if 6<=i<12 else 0))
                 for i,(u,v,h) in enumerate(points)]
        s.chart(reverse if back else points,[t[::-1] for t in tri] if back else tri,
                uv,"yarn",dim=[w,run[-1]])
        s.charts[-1]["drying"]=((band-292)/88,1.07)


def inset_hall(s):
    # Cut the stairwell out of both the receiving hall and its soffit.
    # Keep both jambs on the original entrance and return the far wall
    # behind the landing. The back room still bears on the full width.
    s.charts=[c for c in s.charts if c["key"]!="board"]
    for c in s.charts:
        p=c["xyz"]
        if p[:,1].max()<=10 or p[:,0].min()>=-1:
            continue
        if c["key"]=="sandstone":
            p[:,1]-=14
        elif p[:,0].max()>30:
            p[p[:,0]<0,0]+=27
        else:
            p[p[:,1]>20,1]-=14
    for z,h,key in [(-34,43,"stone"),(9,25,"plaster")]:
        s.box(-20.5,14,z,27,4,h,key,sides=(0,2),top=z<0)
        s.box(-6.5,21,z,3,18,h,key,top=z<0)
    for x,y,w,d in [(0,-7.3,78,47.4),(15.5,23.7,47,14.6)]:
        s.box(x,y,33.6,w,d,3.4,"board",sides=(1,2))
        s.box(x,y,33.6,w,d,3.4,"board",sides=(0,3),top=False)
        s.face([(x-w/2,y+d/2,33.6),(x+w/2,y+d/2,33.6),
                (x+w/2,y-d/2,33.6),(x-w/2,y-d/2,33.6)],"board")


def terrace(parts,external=True,far=False,inset=False,timber=False,low=False):
    def part(label):
        s=Surface(label,local=True)
        parts.append(s)
        return s

    s=part("01  Receiving hall")
    masonry(s,False)
    # Retain exactly the existing lower masonry, inward-facing floor, and
    # portico. Replace the former upper posts and remove the lower pane.
    s.charts=[c for c in s.charts if c["key"]!="window" and
              (c["xyz"][:,2].max()<=37.01 or c["xyz"][:,1].mean()<-31.1
               or (c["xyz"][:,1].mean()<-29 and c["xyz"][:,0].mean()>-2.5
                   and c["xyz"][:,2].min()<2))]
    # The original sandstone apron was a separate slab spanning the opening.
    # Retain the flanking piers and let the ground-wear decal reach indoors.
    s.charts=[c for c in s.charts if not (c["key"]=="sandstone"
              and c["xyz"][:,2].max()<1 and c["xyz"][:,0].max()<-38)]
    # Complete the short rear bearing under the canopy ridge.
    if low:
        s.charts=[c for c in s.charts if c["xyz"][:,2].max()<=44]
    else:
        rail(s,(17.5,-30,43),(17.5,-30,60),3.5)
    # Project the supporting studs to the foundation on the blank elevation.
    if inset:
        inset_hall(s)
    for x in ((-1,35) if inset else (-35,-1,35)):
        rail(s,(x,30.05,9),(x,30.05,34),2.6,2.1)
    s=part("02  Loom canopy")
    if low:
        low_roof(s,False)
    else:
        roof(s,True,False)

    s=part("03  Living quarters")
    for x in (-1,19,36):
        for y in (-28,28):
            rail(s,(x,y,36.9),(x,y,60),4.4)
    for y in (-9.3,9.3):
        rail(s,(36,y,36.9),(36,y,60),4.4)
    s.box(17.5,-27.5,37,37,3.2,23,"plaster",sides=(0,2),top=False)
    s.box(35,0,37,3.5,54,23,"plaster",sides=(1,3),top=False)
    # Keep the existing east wall and move the partition onto the exact
    # bearing line of the canopy posts. Refit the northern bay to the stud.
    start=len(s.charts)
    living_room(s,False)
    for c in s.charts[start:]:
        if c["key"]=="window":
            c["xyz"][:,0]-=1
        elif c["xyz"][:,0].max()<5:
            c["xyz"][:,0]-=2
        else:
            c["xyz"][:,0]=np.where(c["xyz"][:,0]<3,-1,c["xyz"][:,0])
    # The window onto the drying deck is also visible from the street.
    s.pose(-2.49,-13.7,0,-90)
    s.panel(0,0,43.8,16.2,10.8,"window")
    c=s.charts[-1]
    c["room_uv"]=[5,133]+c["uv"]*[118,78]
    s.pose()
    frame(s,17.5,0,18.5,28.5,61,5.4,6)
    # Recessed plank door on the terrace side of the private room.
    s.box(.4,8,37,1.3,9.6,17,"board",sides=(1,3),top=False)
    for z in (39.5,51.9):
        rail(s,(-.6,4,z),(-.6,12,z),1,1.3)
    s=part("04  Violet shed roof" if low else "04  Violet hip")
    if low:
        low_roof(s,True)
    else:
        room_roof(s)
    s=part("05  Hearth and chimney")
    for z,h,d,key in [(-34,43,10.5,"stone"),(9,28,8.5,"brick"),(37,47,8.5,"brick"),(84,2.6,10.4,"brick")]:
        s.box(29,12,z,d,d,h,key,top=z in (-34,84))
    s.turn(29,12,[(86.5,3),(92,3),(92,2.2),(89,2.2)],"ridge",6,False)
    s.disk(29,12,89,2.23,"char",6)
    if low:
        for c in s.charts:
            z=c["xyz"][:,2]
            z[z>=84]-=7

    s=part("06  Planked terrace")
    edge=16.4 if inset else 30.5
    count=8 if inset else 10
    depth=(edge+30.5)/count
    s.box(-19.75,(edge-30.5)/2,36.96,37.5,edge+30.5,.64,"board",top=False)
    for i in range(count):
        y=-30.5+depth*i
        s.face([(-38.5,y,37.6),(-1,y,37.6),(-1,y+depth,37.6),(-38.5,y+depth,37.6)],"wood")
    if inset:
        s.box(-4.5,23.45,37,7,14.1,.6,"board",sides=(0,1,2,3))
    sections=[((-37,-29),(-37,29)),((-37,29),(-1,29))]
    posts=[(-37,-29),(-37,29),(-17,29)]
    if external:
        sections.extend([((-37,-29),(-17.35,-29)),((-7.95,-29),(-1,-29))])
        posts.extend([(-17.35,-29),(-7.95,-29)])
    else:
        sections.append(((-37,-29),(-1,-29)))
        posts.append((-19,-29))
    if far:
        sections=[((x,-y),(u,-v)) for (x,y),(u,v) in sections]
        posts=[(x,-y) for x,y in posts]
    if inset:
        # The rail ends at the eighth riser, leaving the full landing clear.
        sections=[((-37,-29),(-37,15)),((-37,-29),(-1,-29)),
                  ((-37,15),(-17.35,15)),((-17.35,28.45),(-1,28.45))]
        posts=[(-37,-29),(-37,15),(-17,-29),(-17.35,15)]
    for z,d in [(37.6,2.8),(46.5,2.1)]:
        for a,b in sections:
            rail(s,(*a,z),(*b,z),d,caps=False)
    for x,y in posts:
        rail(s,(x,y,37),(x,y,48.1),2.25,caps=True)
    if external:
        stair=part("07  Inset stair" if inset else "07  Far stair" if far else "07  Street stair")
        stairs(stair,inset,timber)

    s=part("08  Drying frames")
    # Keep a clear turn from the far landing around the end of the rack.
    outer=17.5 if far else 22
    rows=(-23,-11,1.5) if inset else (-13,3,outer)
    for y,z in zip(rows,(56,58,59)):
        # Half a bay at the landing leaves a clear aisle to the upstairs door.
        end=-22.8 if inset and y==rows[2] else -10
        rail(s,(-36.9,y,37),(-36.9,y,z+1),1.85,caps=True)
        rail(s,(end,y,37),(end,y,z+1),1.85,caps=True)
        narrow_rod(s,(-38.6,y,z),(end+1.3,y,z),1.45)
    for i,(y,z,cloths) in enumerate([
        (rows[0],56,[(-29.5,10,39.15,SAFFRON,1.42),(-17.2,9.4,43.2,GREEN,.5)]),
        (rows[1],58,[(-30,9,41.7,GREEN,.73),(-17.9,10.8,40.3,PALE,-.65)]),
        (rows[2],59,[(-29.5,10.3,41,PALE,.4),(-16.9,9.6,45,SAFFRON,1.45)])]):
        s=part(f"09  Drying row {i+1}")
        if inset and i==2:
            cloths=cloths[:1]
        for x,width,hem,band,skew in cloths:
            drying(s,y,x,width,z,hem,band,skew)
    s=part("10  Finished textile")
    drape(s,-39.9,6.6 if inset else 12,47.65,15.2,26,"cloth")
    s=part("11  Loom and fibre")
    yard(s)
    if inset:
        # Swing the loom about its own foot. Keep the delivery sheaves by the wall.
        for c in s.charts:
            if c["key"]!="flax":
                c["xyz"]=(c["xyz"]-LOOM)@rot(20).T+[-12,-60,0]
    if not external or far:
        # Keep the original fibre at the corner where the stair would land.
        return parts
    # The solid flight replaces the space previously used for loose fibre.
    # Place the same loom one stride farther out under the canopy.
    s.charts=[c for c in s.charts if c["key"]!="flax"]
    for c in s.charts:
        c["xyz"][:,1]-=3.55
    # A single sheaf on the narrow ledge of ground beside the bench.
    s.turn(-24.4,-45.95,[(0,2.95),(9,2.1),(18.7,2.92)],"flax",5)
    return parts


def build(path,external=True,far=False,inset=False,timber=False,low=False):
    parts=terrace([],external,far,inset,timber,low)
    unwrap([c for s in parts for c in s.charts],CELLS)
    objects=[]
    for s in parts:
        verts,faces,uv,light=[],[],[],[]
        for c in s.charts:
            a,b,r,d=CELLS[c["key"]]
            if "step" in c:
                c["uv"][:,0]+=(c["step"]%5-2)*.094
            assert -.001<=c["uv"].min() and c["uv"].max()<=1.001, (s.name,c["key"],c["uv"])
            tex=(c["uv"]*[r-a-8,d-b-8]+[a+4,b+4])/1024
            faces.extend((c["tri"]+len(verts)).tolist())
            verts.extend(c["xyz"].tolist())
            uv.extend(tex.tolist())
            light.extend((c.get("room_uv",np.tile([5,506],(len(tex),1)))/512).tolist())
        if far and s.name.startswith("07"):
            # Reflect after unwrapping to keep the stone cuts. Restore outward winding.
            verts=[(x,-y-(13.9 if inset else 0),z) for x,y,z in verts]
            faces=[face[::-1] for face in faces]
        objects.append(dict(label=s.name,points=verts,faces=faces,uv=uv,light=light))
        if timber and s.name.startswith("07"):
            objects[-1]["timber_rail"]=True
        if low and s.name[:2] in ("02","04"):
            objects[-1]["roof_slope"]=-.18
        if inset and s.name.startswith("11"):
            objects[-1]["fibre"]=[i for i,key in enumerate(
                c["key"] for c in s.charts for _ in c["xyz"]) if key=="flax"]
    path.write_text(json.dumps(objects,allow_nan=False))
    print(sum(len(s["points"]) for s in objects),"trial vertices before split and shared props")


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("directory",type=Path)
    options=parser.add_mutually_exclusive_group()
    options.add_argument("--no-stairs",action="store_true")
    options.add_argument("--far-stairs",action="store_true")
    options.add_argument("--inset-stairs",action="store_true")
    options.add_argument("--timber-rail",action="store_true",help="Revised inset stair and shelter study")
    options.add_argument("--low-roofs",action="store_true",help="Timber rail with two single-slope roofs")
    args=parser.parse_args()
    timber=args.timber_rail or args.low_roofs
    build(args.directory/"terrace.json",external=not args.no_stairs,
          far=args.far_stairs or args.inset_stairs or timber,
          inset=args.inset_stairs or timber,timber=timber,low=args.low_roofs)
