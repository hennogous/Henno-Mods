"""Fashion House 04 in the shared hero chart format. Coordinates are house-local."""
import json
import sys
from pathlib import Path
from math import cos, sin, radians, pi, hypot

import numpy as np
from paint import cells

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'alchemist'))
from surfaces import RECT, rot
from lean import Compact as Surface, arbor
from prepare import mesh, layout

A='CSC_TAILORS_Fashion_House'
origin=np.array([166.,52.,0.])
yaw=-35

def grid(s,rows,uv,k,reverse=False,dim=None):
    w=len(rows[0])
    faces=[]
    for j in range(1,len(rows)):
        for i in range(1,w):
            p=j*w+i
            faces.extend([(p-w-1,p-w,p),(p-w-1,p,p-1)])
    if reverse:
        faces=[t[::-1] for t in faces]
    s.chart(sum(rows,[]),faces,uv,k,dim=dim)

def fascia(s,path,width,h,k):
    # One wrapped strip per bent member. Keep grain parallel to the span.
    pts=np.array(path,float)
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    rows=[]
    for p,d in zip(pts,np.gradient(pts,axis=0)):
        across=np.array([-d[1],d[0],0.])
        across*=.5*width/np.linalg.norm(across)
        v=np.array([0,0,h])
        rows.append([p-across-v,p+across-v,p+across,p-across,p-across-v])
    grid(s,rows,[(u/dist[-1],t/4) for u in dist for t in range(5)],k,dim=[dist[-1],2*(width+h)])
    # Close the cut ends of the rakes. Eaves terminate inside them.
    if len(path)>2:
        s.face(rows[0][3::-1],k)
        if abs(pts[-1,2]-pts[0,2])<2:s.face(rows[-1][:4],k)

def roof(s,big):
    if big:
        s.pose(-20,28,73)
        A1,B,H,bow=48,32,28.5,2.7
    else:
        s.pose(-43.5,-18.5,38,90)
        A1,B,H,bow=23.5,22.7,16,1.55
    L=A1*25.5/40.5
    def pos(d,j,t):
        limit=L if j==3 else A1
        end=limit if big else (21.5,17.4,12.4,5.6)[j]
        return np.array([-limit+(end+limit)*t,d*(1,.6905,.375,0)[j]*B,
                         H*(0,.2074,.513,1)[j]-bow*4*t*(1-t)])
    def roll(path,r):
        # A rounded ridge with the painted joints running across the ridge axis.
        rows=[]
        for p,axis in zip(path,np.gradient(path,axis=0)):
            axis=axis/np.linalg.norm(axis)
            u=np.array([-axis[1],axis[0],0.])
            u/=np.linalg.norm(u)
            v=np.cross(axis,u)
            # The bottom of the roll is buried between the two tile planes.
            # Drop the two outer edges into the tile planes, even on hips.
            rows.append([p+r*(a*u+b*v) for a,b in [(0.8,-1.34),(.65,.85),(-.65,.85),(-.8,-1.34)]])
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        grid(s,rows,[(x/64,i/3) for x in dist for i in range(4)],'ridge',dim=[dist[-1],r*3])
        # Ends at the ridge are buried in the ridge button.
        if len(path)==2:
            s.face(rows[0][::-1],'slate')
    ts=[0,.5,1]
    run=np.r_[0,np.cumsum(np.linalg.norm(np.diff([pos(-1,j,0)[1:] for j in range(4)],axis=0),axis=1))]
    for d in [-1,1]:
        rows=[[pos(d,j,t) for t in ts] for j in range(4)]
        grid(s,rows,[(.5-d*p[0]/99,1-run[j]/44) for j,row in enumerate(rows) for p in row],
             'tile',d>0,[2*A1,run[-1]])
        fascia(s,[p+[0,0,.26] for p in rows[0]],2.85,3.8,'slate')
        # Soffit turns into the upper wall, including the gallery.
        s.strip([p-[0,0,3.35] for p in rows[0]][::d],
                [p*[.85,.78,0]-[0,0,3.15] for p in rows[0]][::d],'wood',closed=False)
    for t,sign in [(0,-1),(1,1)]:
        if not big and t:
            for j in range(3):
                v=[pos(-1,j,t),pos(1,j,t),pos(1,j+1,t),pos(-1,j+1,t)][:3 if j==2 else 4]
                s.face(v,'tile',uv=[(.5+p[1]/99,1-run[q]/44) for p,q in zip(v,[j,j,j+1,j+1])])
            for d in (-1,1):
                roll([pos(d,j,t) for j in (0,2,3)],1.65)
            continue
        x=sign*(42.1 if big else 18.6)
        g=[[x,p[1]*.89,p[2]-(3 if j==0 else .7)] for d,j in [(-1,0),(1,0),(1,1),(1,2),(-1,2),(-1,1)] for p in [pos(d,j,t)]][::sign]
        s.face(g,'plaster',uv=[(.5+y/66,.83-z/30) for x,y,z in g])
        s.beam((x,-B*.9,-1.7),(x,B*.9,-1.7),2.5,2.55,axis=(0,0,1),ends=False)
        for d in [-1,1]:
            path=[pos(d,j,t) for j in (0,1,2)]
            fascia(s,[p+[0,0,.71] for p in path],3.4,5.1,'slate')
            s.strip([p-[0,0,4] for p in path][::sign*d],
                    [[x,p[1],p[2]-3.4] for p in path][::sign*d],'wood',closed=False)
        a,b,c=pos(-1,2,t),pos(1,2,t),pos(1,3,t)
        s.face([a,b,c][::sign],'tile',uv=[(.5+sign*p[1]/99,.85-np.linalg.norm((p-a)[::2])/44) for p in [a,b,c][::sign]])
        fascia(s,[a+[0,0,.25],b+[0,0,.25]],3.35,4,'slate')
        s.face([(p[0],p[1],p[2]-3.4) for p in (a,b)]+[(x,b[1],b[2]-3.4),(x,a[1],a[2]-3.4)] if sign<0 else [(x,a[1],a[2]-3.4),(x,b[1],b[2]-3.4),(b[0],b[1],b[2]-3.4),(a[0],a[1],a[2]-3.4)],'wood')
        for p in [a,b]:
            roll([p,c],2.35 if big else 1.83)
        s.turn(sign*L,0,[(H+1.1,2.38),(H+4.25,1.13)],'brass',4)
    roll([pos(-1,3,t) for t in ts],2.85 if big else 2.2)
    s.pose()

def flues(s,foot=78):
    # Match the Cafe's offset tops, projecting capstones and short pots.
    # The hidden hearth cores can extend through the rooms in the damage state.
    for x,y,z in [(-39,38,109.4),(-4,38,112.9)]:
        shaft=[(x+i,y+j,foot) for i,j in [(-3.9,-3.9),(3.9,-3.9),(3.9,3.9),(-3.9,3.9)]]
        s.strip(shaft,[(a,b,z-6.7) for a,b,h in shaft],'stone')
        post(s,x,y,z-7.4,z-4.35,10,'plaster')
        s.box(x,y,z-7.4,10,10,3.05,'plaster',sides=())
        s.sweep([[(x+r*cos((i+.5)*2*pi/5),y+r*sin((i+.5)*2*pi/5),h) for i in range(5)]
                 for r,h in [(2.8,z-4.4),(3.28,z),(2.18,z)]],'render')
        s.disk(x,y,z-.08,2.44,'wood',5)

def post(s,x,y,start,end,w,k):
    foot=[(x+i*w/2,y+j*w/2,start) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    s.strip(foot,[(u,v,end) for u,v,h in foot],k)

def house(s,shell=False):
    s.box(-20,28,-27,85.5,57.5,31.5,'stone')
    s.box(-20,28,4,84,56,33,'plaster',top=False)
    s.box(-20,28,34.4,86,58,3.8,'render')
    if not shell:
        upper(s)
    pillars(s)
    openings(s,shell)

def upper(s):
    s.box(-20,34.75,38,84,42.5,32.25,'plaster',top=False)
    s.box(-43.5,6.75,38,37,13.5,32.25,'plaster',sides=(0,1,3),top=False)
    s.box(-20,28,68,86,58,3,'wood',top=False)
    s.face([(-63,-1,68),(-63,57,68),(23,57,68),(23,-1,68)],'boards')

def pillars(s):
    for x,y in [(-60,2),(20,2),(-60,54),(20,54)]:
        post(s,x,y,3,68,6.45,'render')
    for x,y in [(-24,2),(20,16)]:
        s.box(x,y,38,6,6,30,'render',top=False)

def openings(s,shell):
    # Thin projected sills cast onto the rendered wall, while the paired
    # mullions, keystones, glass and their recesses all belong to B.
    for x,y,z,angle in [(-43,0,45,0),(22,26,11,90),(22,36,44,90),
                         (0,56,45,180),(-39,56,45,180),(-62,26,45,-90),
                         (-20,56,11,180),(-62,26,11,-90)]:
        if shell and z>40:continue
        s.pose(x,y,z,angle)
        s.panel(0,-.32,0,23,20,'window')
        if shell:continue
        # Project onto the real receiving wall as well as the window face.
        # The two rear pairs share a continuous UV3 chart, 39 units apart.
        if z<40:
            centre=(340,233)
        elif angle==180:
            centre=(303 if x==0 else 350,150)
        else:
            centre=(308,191)
        for c in s.charts:
            if c['key'] not in ('window','plaster') or 'room_uv' in c:
                continue
            local=(c['xyz']-s.o)@s.r
            if np.max(abs(local[:,1]))>.34 or np.ptp(local[:,1])>.001:
                continue
            if max(local[:,2])<10 or min(local[:,2])>10:
                continue
            # Centre the lower rear halo under the glass. The full wall is
            # 84 units wide and the receiver has 44 texels to its right.
            scale = 1 if angle == 180 and z < 40 and c['key'] == 'plaster' else 47/39
            c['room_uv']=centre+(local[:,[0,2]]-[0,10])*[scale,-1.16]
        if z>=44 and angle in (0,90):
            s.beam((-11.75,-.6,.5),(11.75,-.6,.5),1.3,3.4,'render')
    s.pose()
    for j in range(3):
        s.box(0,-9+3.5*j,-5,27-1.6*j,4.2,6.1+1.76*j,'render',sides=(0,1,3))
    s.panel(0,-1.05,4.4,27,28,'portal')
    if shell:return
    # The tiled projecting hood is deliberately separate from the painting.
    rows=[[(r*cos(i*pi/6),y,22.26+r*.688*sin(i*pi/6)) for i in range(7)] for r,y in [(15,.3),(15,-5.65),(13,-5.65),(13,.3)]]
    grid(s,rows,[(i/6,j/3) for j in range(4) for i in range(7)],'slate',False,[45,14])

def gallery(s):
    s.box(-2,6.6,37.9,40,14,.45,'boards',sides=())
    s.beam((-23,1.75,67.5),(19,1.75,67.5),3,5,ends=False)
    s.beam((20,.75,67.5),(20,16.75,67.5),3,5,axis=(1,0,0),ends=False)
    for sign in (-1,1):
        s.beam((-2+sign*20,1,59),(-2+sign*12,1,67),3.6,3,'wood',ends=False)
    for x in (-11,3):
        s.panel(x,13.16,38.3,14,7,'panel')
        s.panel(x,13.16,45.3,14,18,'pane')
    for c in s.charts:
        p=c['xyz']
        if c['key'] in ('pane','plaster') and np.max(abs(p[:,1]-13.5))<.35 and p[:,2].max()>50:
            c['room_uv']=[351,191]+(p[:,[0,2]]-[-4,54.3])*[8/7,-1.16]
    s.beam((-19,12.9,64.15),(11,12.9,64.15),2,1.6)
    folds=[(38.45,14.2,4.1),(49,14.6,2),(67.5,7.8,10.6)]
    rows=[[(x+w*(i/2-1),-2.95+.63*(-1)**i+max(z-51,0)*.145,z+.23*(-1)**i) for i in range(5)] for z,x,w in folds]
    uv=[(i/4,1-(z-38.45)/29.05) for z,x,w in folds for i in range(5)]
    grid(s,rows,uv,'wine',False,[16,30])
    grid(s,[[(x,y+.24,z) for x,y,z in row] for row in rows],uv,'wine',True,[16,30])
    s.panel(14.55,-4.15,48.35,5.7,1.48,'brass')
    for x,y,length,angle in [(-21,-9,51.75,0),(30.75,-9,61.5,90),(30.75,52.5,8.75,180),(-21,0,9,-90)]:
        s.pose(x,y,0,angle)
        # Miter the returns so the inside and outside lattice stop at the corner.
        start=0 if angle==-90 else 1.9
        end=length if angle==180 else length-1.9
        lo,hi=(0,length)
        for k,m,n,d,reverse in [('Sun',lo,hi,0,False),('Shade',start,end,1.9,True)]:
            count=2 if length>35 else 1
            for j in range(count):
                left=m+(n-m)*j/count
                right=m+(n-m)*(j+1)/count
                edge=(right-left)*3/240
                tint='Shade' if angle==0 and j==0 or angle in (180,-90) else k
                v=[(left,d,38.35),(right,d,38.35),(right,d,48.45),(left,d,48.45)]
                s.face(v[::-1] if reverse else v,tint,uv=[(.5-edge,1),(.5+edge,1),(.5+edge,0),(.5-edge,0)][::-1] if reverse else [(.5-edge,1),(.5+edge,1),(.5+edge,0),(.5-edge,0)])
        s.face([(0,0,48.45),(length,0,48.45),(end,1.9,48.45),(start,1.9,48.45)],'wood')
        s.panel(length/2,0,35,length,3.35,'wood')
        if angle in (0,90):
            inner=(9 if angle==0 else 8.75)
            l,r=(0,43) if angle==0 else (9,61.5)
            v=[(0,0,38.35),(length,0,38.35),(r,inner,38.35),(l,inner,38.35)]
            s.face(v,'boards')
            s.face([(x,y,35) for x,y,z in v][::-1],'wood')
            s.panel(length/2,-.08,38.35,1.75,10.1,'wood')
    for x,y,a in [(-18.75,0,0),(18.75,0,0)]+[(22,y,90) for y in (2,24,50.5)]:
        s.pose(x,y,0,a)
        s.beam((0,.3,28.5),(0,-7.3,35.6),2.65,2.7,'wood',axis=(1,0,0),ends=False)
    for x,y,a in [(-13,-10.65,0),(2,-10.65,0),(32.25,14,90),(32.25,38,90)]:
        s.pose(x,y,0,a)
        # The rail receives each box. The flowers close against the rail.
        s.strip([(-5.5,1.80,46.6),(-5.5,-1.81,46.6),(5.5,-1.81,46.6),(5.5,1.8,46.6)],
                [(-5.5,1.80,49.29),(-5.5,-1.81,49.29),(5.5,-1.81,49.29),(5.5,1.8,49.29)],'wood',closed=False)
        pts=[(-5.45,-1.79,49.25),(5.45,-1.79,49.25),(5.45,1.79,49.25),(-5.45,1.79,49.25),
             (-4.2,-1.1,51.79),(4.2,-1.1,51.79),(4.2,1.1,51.79),(-4.2,1.1,51.79)]
        faces=[(4,5,6),(4,6,7)]
        for i in range(4):
            j=(i+1)%4
            faces.extend([(i,j,j+4),(i,j+4,i+4)])
        s.chart(pts,faces,[(0,1),(1,1),(1,0),(0,0),(.14,.74),(.86,.74),(.86,.26),(.14,.26)],'foliage',dim=[12,8])
    s.pose()

def arcade(s,shell=False):
    s.box(-43.5,-18.5,-25,37,37,28.4,'stone',sides=(0,1,3))
    s.box(-60,-18.5,3.4,4,37,31,'plaster',sides=(0,1,3),top=False)
    s.box(-43.5,-18.5,33.2,37,37,2,'wood',sides=(0,1,3),top=False)
    s.face([(-62,-37,33.2),(-62,0,33.2),(-25,0,33.2),(-25,-37,33.2)],'boards')
    for x,y in [(-59,-34.2),(-28,-34.2),(-28,-2.7),(-59,-2.7)]:
        post(s,x,y,3,34,6.3,'plaster')
        if x>-58 or y<-30:
            s.box(x,y,17.4,7.4,7.4,3.3,'render')
    for x,y,a in [(-43.5,-34.3,0),(-28,-18.5,90)]:
        s.pose(x,y,0,a)
        arc=[(12.6*cos(i*pi/6),19.6+12.6*sin(i*pi/6)) for i in range(7)]
        # Inward arch, rear spandrel and front spandrel share a profile.
        uv=[(.5+u/28,1-(z-19)/16) for u,z in arc]
        rows=[[(u,d,z) for u,z in arc] for d in (-3.15,3.15)]
        grid(s,rows,[(i/6,j) for j in range(2) for i in range(7)],'render',False,[40,6.3])
        for j,row in enumerate(rows):
            # Fan the haunches to the two shoulder corners, avoiding thin
            # strips on the intrados and preserving the visible arch profile.
            top=[(row[i][0],row[i][1],34) for i in (0,-1)]
            tri=[(i,i+1,7 if i<3 else 8) for i in range(6)]+[(7,3,8)]
            s.chart(row+top,[q[::-1] for q in tri] if not j else tri,uv+[(.95,.01),(.05,.01)],'plaster',dim=[25,15])
    if shell:
        s.pose()
        s.box(-43.5,-18.5,35,37,37,.2,'boards',sides=())
        return
    s.pose(-43.5,-30.6,0)
    s.box(0,0,11.9,26,11.1,1.7,'boards')
    for x in (-10.75,10.75):
        s.box(x,0,3.4,2.5,9,8.65,'wood',top=False)
    s.face([(-10,-5.7,13.76),(0,-5.7,13.76),(0,5,13.76),(-10,5,13.76)],'wine')
    s.panel(-5,-5.71,5,10,8.77,'wine')
    s.box(6,0,13.6,10.75,7.5,4.3,'shelf',sides=(0,1,3))
    s.box(-5,27.3,3,20,6,18,'wood',sides=(1,3))
    s.panel(-5,24.2,3.5,19,17,'shelf')
    s.pose()

def fitting():
    gown=Surface(A+'_Gown',True)
    gown.turn(0,0,[(-2,4.6),(3,2.9)],'wood',4,False)
    gown.turn(0,0,[(2.8,10.25),(17.9,3.12)],'wine',6,False)
    rows=[]
    for z,r,g in [(3.3,11.65,.37),(8.2,10.5,.28),(18.1,3.45,0)]:
        row=[]
        for i in range(13):
            t=-pi/2+g+(2*pi-2*g)*i/12
            f=r*(1.04 if i%2 else .96)
            row.append((f*cos(t),f*.9*sin(t),z))
        rows.append(row)
    grid(gown,rows,[(i/12,v) for v in (1,.68,0) for i in range(13)],'silk',dim=[60,17])
    gown.turn(0,0,[(17.9,3.5),(22.5,4.91),(25,1.9)],'silk',6,False)
    gown.turn(0,0,[(17.2,4.2),(18.8,3.9)],'brass',5,False)
    for x in (-4.65,4.65):
        gown.turn(x,0,[(20.5,1.42),(22.25,2.5),(24.8,1.5)],'silk',4)
    gown.turn(0,0,[(24.4,1.94),(27.5,1.65),(29.7,.58)],'brass',4)
    mirror=Surface(A+'_Mirror',True)
    for x in (-6,6):
        mirror.beam((x,-4.3,-.1),(x,5.7,-.1),3.2,1.8,'wood',axis=(1,0,0))
        post(mirror,x,0,1,17,1.45,'brass')
    def shape(w,d,z):
        return [(u,d+.14*(h-16),h) for u,h in [(-w,z),(w,z)]+[(w*cos(i*pi/4),27+w*sin(i*pi/4)) for i in range(5)]]
    for w,d,z,key,back in [(6,-.73,3,'brass',False),(6,.73,3,'panel',True),(4.97,-.9,4.6,'mirror',False)]:
        p=shape(w,d,z)
        if back:p.reverse()
        mirror.face(p,key,uv=[(.5+u/12,1-(h-3)/30) for u,v,h in p])
    mirror.strip(shape(6,-.73,3),shape(6,.73,3),'brass')
    screen=Surface(A+'_Screen',True)
    x=y=0
    for angle in (39,-7,34,8):
        screen.pose(x,y,0,angle)
        # Wrap front, top and back as a single panel between folds.
        screen.strip([(8,-.5,-1.2),(8,-.5,23.3),(8,.5,23.3),(8,.5,-1.2)],
                     [(0,-.5,-1.2),(0,-.5,23.3),(0,.5,23.3),(0,.5,-1.2)],'panel',closed=False)
        if angle in (39,8):
            xend=0 if angle==39 else 8
            end=[(xend,-.5,-1.2),(xend,-.5,23.3),(xend,.5,23.3),(xend,.5,-1.2)]
            screen.face(end if not xend else end[::-1],'panel')
        screen.panel(4,-.61,2.22,6.6,19.65,'silk')
        x+=8*cos(radians(angle))
        y+=8*sin(radians(angle))
    return [(gown,(28.2,-19.2,0),14),(mirror,(42.8,-8,0),7),(screen,(31.6,5,0),0)]

def register_pitch(c):
    # The bowed eaves and hip ends shorten some courses. Fit a shared
    # development to the individual triangle metrics and keep the original
    # direction of the courses. Never move a seam or cut the chart.
    from scipy.optimize import least_squares
    scale=np.array([99.,45.5])
    seed=c['uv']*scale
    xyz=c['xyz'][c['tri']]
    edges=xyz[:,1:]-xyz[:,:1]
    reference=np.linalg.cholesky(edges@edges.transpose(0,2,1))
    inverse=np.linalg.inv(reference)
    def residual(p):
        q=p.reshape(-1,2)[c['tri']]
        tangent=inverse@(q[:,1:]-q[:,:1])
        return np.r_[(tangent@tangent.transpose(0,2,1)-np.eye(2)).ravel(),(p-seed.ravel())*.0002]
    fitted=least_squares(residual,seed.ravel(),ftol=1.e-10).x.reshape(-1,2)
    uv=fitted/scale
    uv-=np.maximum(uv.max(0)-1,0)
    uv-=np.minimum(uv.min(0),0)
    c['uv']=uv

def build(out):
    from flue import stage
    stage(out,A,lambda x,y,z:origin+rot(yaw)@[x,y,z])
    s=Surface(A,True)
    for part in (house,gallery,arcade,lambda s:roof(s,True),lambda s:roof(s,False),flues):
        mark=len(s.charts)
        part(s)
        print(part.__name__,sum(len(c['xyz']) for c in s.charts[mark:]))
    from court import outfit, wardrobe, coach_sites
    coat=Surface(A+'_Coat',True)
    outfit(coat)
    trunk=Surface(A+'_Wardrobe',True)
    wardrobe(trunk)
    parts=[(s,(0,0,0),0)]+fitting()+[(coat,(-13.8,-36.4,0),49),(trunk,(0,0,0),0)]
    approved=json.loads((out/'approved.json').read_text()) if (out/'approved.json').exists() else None
    if approved:
        parts.insert(-1,(arbor(A+'_Arbor',approved['arbor']),(0,0,0),0))
    from shell import damage
    groups=damage(A,Surface,house,arcade,flues,post)
    parts.extend((g,(0,0,0),0) for g in groups)
    charts=[c for obj,_,_ in parts for c in obj.charts]
    RECT.update(cells)
    for c in charts:
        k=c['key']
        if 'room_uv' in c:
            assert (c['room_uv']>[256,128]).all() and (c['room_uv']<[384,256]).all(),c['room_uv']
        if k=='tile':
            register_pitch(c)
        # Use physical length for repeatable plaster, slate and timber.
        if k not in ('wood','plaster','render','stone','boards','brass','slate'):
            continue
        uv=c['uv']
        dim=c['dim'].copy()
        if len(uv)==4 and abs(uv[0,0]-uv[1,0])<.001:
            dim=dim[::-1]
        if k in ('wood','boards','slate','brass') and dim[1]>dim[0]:
            uv=uv[:,::-1]*[1,-1]+[0,1]
            dim=dim[::-1]
        x,y,u,v=cells[k]
        size=np.array([u-x-8,v-y-8])
        c['uv']=.5+(uv-.5)*dim*min(3.2,*(size/dim))/size
    layout(charts)
    models=[]
    pivots={}
    for obj,pos,theta in parts:
        if obj==s or obj in groups:
            for c in obj.charts:
                c['xyz']=origin+c['xyz']@rot(yaw).T
        elif obj==trunk:
            coach=coach_sites(out.parent)[1]
            pivots[obj.name]=[*[10*t for t in coach['position']],-np.degrees(coach['rotation'][2]),coach['scale']]
        elif approved:
            pivots[obj.name]=approved['arbor']['pose'] if obj.name.endswith('_Arbor') else approved['objects'][obj.name]['pose']
        else:
            pivots[obj.name]=[*list(origin+rot(yaw)@pos),yaw+theta]
        m=mesh(obj)
        assert np.isfinite(m['vertices']).all()
        models.append(dict(asset_id=obj.name,kind='model',meshes=[m]))
    (out/'models.json').write_text(json.dumps(models,allow_nan=False))
    (out/'placements.json').write_text(json.dumps(pivots,indent=2))
    shell=dict(asset_id=A+'_CON+PIL',kind='model',meshes=[g['meshes'][0] for g in models[-len(groups):]])
    (out/'shell.json').write_text(json.dumps(shell,allow_nan=False))
    models=models[:-len(groups)]
    for mode,group in [('Standard',models[:-1]),('Service',models)]:
        print(mode,'bespoke',sum(len(m['meshes'][0]['vertices']) for m in group))
        (out/mode/'models.json').write_text(json.dumps(group,allow_nan=False))
        (out/mode/'placements.json').write_text(json.dumps({k:v for k,v in pivots.items() if mode=='Service' or not k.endswith('_Wardrobe')},indent=2))

if __name__=='__main__':
    build(Path(sys.argv[1]))
