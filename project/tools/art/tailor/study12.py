"""Hand-shaped members for Tailor 12B. Use the same painted cells as 12A."""
import numpy as np
from model import beam


def post(s,x,y,foot,head):
    # A broad shoulder under the plate, a lean shaft and a planted foot.
    levels=[(foot,2.13),(foot+5,1.34),(head-6,1.18),(head,2.38)]
    points=[]
    for z,r in levels:
        points.extend((x+r*dx,y+r*.79*dy,z) for dx,dy in
                      [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)])
    faces=[]
    for j in (0,5,10):
        for i in range(j,j+4):
            faces.extend([(i,i+1,i+6),(i,i+6,i+5)])
    s.chart(points,faces,[((z-foot)/(head-foot),k/4) for z,r in levels for k in range(5)],
            'wood',dim=[head-foot,11])


def shop_bearings(s,start):
    # Keep the existing stone feet, brackets and exact sockets of the rail.
    for x,y in [(51.5,1.5),(51.5,32.5),(18,1.5)]:
        def shaft(c):
            return (c['key']=='wood' and len(c['xyz'])==10 and
                    np.allclose(c['xyz'].min(0),[x-1.25,y-1.25,7.5]) and
                    np.allclose(c['xyz'].max(0),[x+1.25,y+1.25,31]))
        index,=[i for i in range(start,len(s.charts)) if shaft(s.charts[i])]
        del s.charts[index]
        post(s,x,y,7.5,31)


def door(s,x,y):
    # A shallow segmental head cuts through the plank painting. Keep the
    # hinge straps aligned and the opening at its existing width.
    s.pose(x,y,0,0)
    head=[(-8.2,23.5),(-5.3,26.8),(0,28.25),(5.3,26.8),(8.2,23.5)]
    points=[(-8.2,1),(8.2,1)]+head[::-1]
    s.face([(u,-.28,h) for u,h in points],'door',
           uv=[(.5+u/16.4,(28.25-h)/27.25) for u,h in points])
    outside=[(-10.2,24.4),(-6.25,28.7),(0,30.4),(6.25,28.7),(10.2,24.4)]
    inner=[(u,-1.62,h) for u,h in head]
    outer=[(u,-1.62,h) for u,h in outside]
    s.strip(inner,outer,'wood',closed=False)
    s.strip([(u,.1,h) for u,h in head],inner,'wood',closed=False)
    s.strip(outer,[(u,.1,h) for u,h in outside],'wood',closed=False)
    for i in [-1,1]:
        beam(s,(9.16*i,-.56,-1),(9.16*i,-.56,24.3),2.18,'wood',True)
    s.pose()


# Coordinates from the ridge out to the drip. The support at 24.5 lies
# over the wall. Only the short section beyond it has a shallow pitch.
PROFILE=np.array([[0,89.6],[13,74.55],[21,67.63],[24.5,65.9],[29.3,64.9]])
LIFT=1.65


def end_frame(s,detailed):
    # Front and back follow the actual underside of the timber roof.
    top=PROFILE[:-1].copy()
    top[:,1]+=LIFT*.88
    line=[(-u,h) for u,h in top[:0:-1]]+[tuple(q) for q in top]
    pts=[(x,0,h) for x,h in line]+[(x,0,65.8) for x,h in line]
    n=len(line)
    faces=[]
    for k in range(n-1):
        faces.extend([(k,k+n,k+n+1),(k,k+n+1,k+1)])
    s.chart(pts,faces,[(.5+x/49,(92-h)/27) for x,_,h in pts],'plaster',dim=[49,26])
    beam(s,(-25,-.5,66.2),(25,-.5,66.2),2.6)
    beam(s,(0,-.55,66),(0,-.55,90.7),2.45)
    if detailed:
        # Seat both braces against the actual rafters. The slope continues
        # down towards the wall, so the outside corner reaches it first.
        seat=8.5
        height=np.interp(seat,top[:,0],top[:,1])
        for i in (-1,1):
            beam(s,(i*15.3,-.56,66),(i*seat,-.56,height),2.1)


def house_roof(s,x,y,half):
    s.pose(x,y,0,-90)
    length=half+3.45
    run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PROFILE,axis=0),axis=1))]
    # Each roof pitch is one continuous painted island. Arc length keeps
    # tile courses in phase over the changing pitch at the eave.
    for sign in (-1,1):
        points=[];uv=[];faces=[]
        for j,(d,h) in enumerate(PROFILE):
            for i in [-1,0,1]:
                points.append((i*length,sign*d,h+abs(i)*LIFT))
                uv.append((.5+.5*i,run[j]/46))
            if j:
                for k in [3*j-3,3*j-2]:
                    faces.extend([(k,k+1,k+4),(k,k+4,k+3)])
        if sign<0:
            faces=[f[::-1] for f in faces]
        skin=[(u,v,z+1.65) for u,v,z in points]
        dim=[length*2,run[-1]]
        s.chart(skin,faces,uv,'tile',dim=dim)
        s.chart(points,[f[::-1] for f in faces],uv,'boards',dim=dim)
        # A continuous fascia wraps the front and back edges. Its lower
        # edge sits below the soffit and covers the plaster-to-rafter joint.
        for side in (-1,1):
            rail=skin[2 if side>0 else 0::3]
            if side*sign<0:rail=rail[::-1]
            lower=[(a,b,z-3.1) for a,b,z in rail]
            s.strip(lower,rail,'wood',closed=False)
            s.strip(lower,[(a-side*2.35,b,z) for a,b,z in lower],'wood',closed=False)
            s.strip([(a-side*2.35,b,z+1.55) for a,b,z in lower],
                    [(a-side*2.35,b,z) for a,b,z in lower],'wood',closed=False)
        lip=skin[-3:]
        if sign>0:lip=lip[::-1]
        lower=[(a,b,z-3.05) for a,b,z in lip]
        s.strip(lower,lip,'wood',closed=False)
        s.strip(lower,[(a,b-sign*2,z) for a,b,z in lower],'wood',closed=False)
    # Shoulder and rounded crown on a single cap with oversized end faces.
    cap=[(-2.42,-.75),(-2.13,1.73),(-1.16,2.83),(1.16,2.83),(2.13,1.73),(2.42,-.75)]
    pts=[(i*(length+1.3),u,89.6+abs(i)*LIFT+h) for i in (-1,0,1) for u,h in cap]
    tris=[]
    for i in (0,6):
        for k in range(i,i+5):
            tris.extend([(k,k+6,k+7),(k,k+7,k+1)])
    s.chart(pts,tris,[(i*.5,j/5) for i in range(3) for j in range(6)],'ridge',dim=[58,10])
    for seq in [pts[:6],pts[-6:][::-1]]:
        s.face(seq,'ridge',uv=[(.5+v/5,(94.4-z)/4.3) for u,v,z in seq])
    s.pose()
    # Broad base and flared stone crown sit on a continuous narrow flue.
    for z,h in ((-30,65),(35,35)):
        s.box(7,19,z,8,8,h,'stone',top=False)
    def ring(w,z):
        return [(7+dx*w,19+dy*w,z) for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for lo,hi in [((4,70),(3.5,91.7)),((3.5,91.7),(5.7,94.3))]:
        for i in range(4):
            j=(i+1)%4
            a,b=ring(*lo),ring(*hi)
            s.face([a[i],a[j],b[j],b[i]],'stone')
    s.box(7,19,94.25,11.5,11.5,2.2,'stone')
    s.face(ring(3.65,96.5),'iron')
