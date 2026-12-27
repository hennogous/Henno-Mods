"""Shared partial roof and open joinery with state-specific staging."""
import numpy as np

def elevation(s,x,y,angle,left,right,holes):
    # Both faces of a thick wall. The opening gets real jambs and a
    # lintel underside. Keep the standing pairs' central mullions.
    s.pose(x,y,0,angle)
    def span(a,b,z,end):
        s.box((a+b)/2,1.65,z,b-a,3.3,end-z,'plaster',sides=(0,2),top=False)
    for u,w,z,h in holes:
        a,b=u-w/2,u+w/2
        span(left,a,38,68)
        if z>39:
            span(a,b,38,z)
            s.beam((a-1,1.65,z),(b+1,1.65,z),2,4.6)
        span(a,b,z+h,68)
        for t in (a,b):
            s.box(t,1.6,z-.1,2.1,4.3,h+.4,'wood',top=False)
        s.box(u,1.6,z,1.3,1.8,h,'wood',top=False)
        s.beam((a-1,1.65,z+h),(b+1,1.65,z+h),2,4.5)
        left=b
    span(left,right,38,68)
    s.pose()

def canopy(s):
    # Preserve the left rear quadrant of 04. Timber lines follow the same
    # bowed pitch. Backing and infill make the torn edges solid.
    s.pose(-20,28,73)
    def pt(t,j,d=1):
        a=48 if j<3 else 48*25.5/40.5
        return np.array([a*(2*t-1),d*32*(1,.6905,.375,0)[j],
                         28.5*(0,.2074,.513,1)[j]-10.8*t*(1-t)])
    for a,b,n in [(0,.5,3),(.5,1,1)]:
        for j in range(n):
            p=[pt(a,j),pt(a,j+1),pt(b,j+1),pt(b,j)]
            q=[v-[0,0,2.1] for v in p]
            s.face(p,'tile',uv=[(.5-v[0]/99,1-(j+(i in (1,2)))/3) for i,v in enumerate(p)])
            s.face(q[::-1],'boards')
            for i in range(4):
                if (i==1 and j<n-1) or (i==3 and j>0):continue
                if (i==2 and not a and j==0) or (i==0 and a):continue
                k=(i+1)%4
                s.face([q[i],q[k],p[k],p[i]],'slate')
    for t in (0,.5,1):
        for d in (-1,1):
            upto=3 if t==.5 or (t==0 and d==1) else 2
            for j in range(upto):
                s.beam(pt(t,j,d)-[0,0,3],pt(t,j+1,d)-[0,0,3],3.2,3.2,axis=(1,0,0))
        s.beam(pt(t,0,-1)-[0,0,3],pt(t,0)-[0,0,3],3.6,3.6,axis=(1,0,0))
    for d in (1,-1):
        for t in (0,.5):
            if d==-1 and t:continue
            s.beam(pt(t,0,d)-[0,0,2],pt(t+.5,0,d)-[0,0,2],4.6,3.8,'slate')
        s.beam(pt(0,2,d)-[0,0,3],pt(.5,2,d)-[0,0,3],3,3)
    s.beam(pt(0,3)-[0,0,2],pt(.5,3)-[0,0,2],3.5,4)
    for x in (-62,-25):
        s.pose(x,0,0)
        s.beam((0,-1,69),(0,56,69),3,4,axis=(1,0,0))
        s.beam((0,3,69),((4 if x==-62 else -4),16,83),3,3,axis=(1,0,0))
    s.pose()
    for y in (-37,-4):
        for x in (-65,-22):
            s.beam((x,y,36),(-43.5,y,50),3.3,3.3)
        s.beam((-63,y,36),(-24,y,36),3.3,3.3)
    s.beam((-43.5,-39,50),(-43.5,0,50),3.3,3.3,axis=(1,0,0))

def damage(A,Surface,house,arcade,flues,post):
    s,sc,stock,rubble=[Surface(k,True) for k in ('Shell','Scaffolding','FashionStock','FashionBreakage')]
    house(s,True)
    arcade(s,True)
    s.box(-20,28,38.2,84,56,.15,'boards',sides=())
    for x,y,a,l,r,holes in [(-43,0,0,-19,18,[(0,23,45,20)]),
                            (-25,0,90,0,14,[]),(-4,13.5,0,-21,26,[(0,28,38.35,25)]),
                            (22,36,90,-22.5,20,[(0,23,44,20)]),
                            (0,56,180,-22,62,[(0,23,45,20),(39,23,45,20)]),
                            (-62,26,-90,-30,26,[(0,23,45,20)])]:
        elevation(s,x,y,a,l,r,holes)
        s.pose(x,y,0,a)
        s.beam((l,1.65,68),(r,1.65,68),3.5,4.4)
    s.pose()
    s.beam((-26,1.7,67),(22,1.7,67),4.6,4)
    s.beam((20,0,67),(20,17,67),4.6,4,axis=(1,0,0))
    for x,y,w,d in [(4.75,-4.5,51.5,9),(26.3,26.2,8.7,52.4)]:
        s.box(x,y,35,w,d,3.35,'boards')
        s.face([(x+i*w/2,y+j*d/2,35) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]],'wood')
    for x in (-19,19):
        s.beam((x,.4,28.5),(x,-7.3,35.6),2.65,2.7,axis=(1,0,0),ends=False)
    for y in (3,19,46):
        s.beam((21.7,y,28.5),(29.3,y,35.6),2.65,2.7,ends=False)
    canopy(s)
    flues(s,38.35)
    # Scaffold on two faces with a clear working route between them.
    for x,y,angle,width,levels in [(-62,-49,0,37,(18,38)),(45,2,90,48,(25,48,69))]:
        sc.pose(x,y,0,angle)
        for i in (0,width):
            for j in (0,10):
                sc.beam((i,j,-4),(i,j,levels[-1]+8),2.3,2.3,buried_start=True)
            for z in levels:
                sc.beam((i,0,z-2),(i,10,z-2),2,2,axis=(1,0,0),ends=False)
        for i,z in enumerate(levels):
            sc.beam((-2,5,z),(width+2,5,z),2,12,'boards')
            sc.beam((0,0,z+7),(width,0,z+7),1.4,1.4,ends=False)
            sc.beam((width*(i%2),0,levels[i-1] if i else 1),(width*(1-i%2),0,z),1.65,1.65,ends=False)
    stock.pose(29,-24,0,-11)
    for j in (0,2):
        stock.beam((-13,4*j,1.6),(14-j,4*j,1.6),3.7,3.8)
    stock.beam((-11,4,5.25),(11,4,5.25),3.65,5.4)
    for j in range(2):
        stock.box(-6,4,7.06+j*2.7,9,7,2.74,'slate')
    # Centre loose timbers on their bearing surfaces. The garden and
    # parapet have different floor levels.
    for x,y,z,a,w in [(-39,-42,-.22,9,24),(27,-16,-.23,-34,22),
                      (-13,24,38.35,27,25),(-45,17,38.35,-18,19),(26,27,38.35,84,22)]:
        rubble.pose(x,y,z,a)
        rubble.beam((-w/2,0,1.6),(w/2,0,1.6),3.2,3.6)
        if x!=26:
            rubble.beam((-w*.3,-5,1.1),(w*.32,-3,1.1),2.2,2.2)
            rubble.box(1,3.84,0,6.6,4.1,1.5,'slate')
        else:
            rubble.box(1,-2.8,0,6,1.8,1.55,'slate')
    return [s,sc,stock,rubble]
