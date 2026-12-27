"""14D production pair. Author in house space and preserve the saved district pivots.
Both variants share a kiosk and the same painted cobble apron.
"""
import json,sys
from pathlib import Path
from math import sin,cos,pi
import numpy as np
from model import A,Surface,beam,rot,cells,ROOT
import pair13 as old
from pair13 import SHELL,CART
KIOSK=A+'_Kiosk'
CX=-6.5
BACK=old.plan.BACK
SPAN=158*np.array([184,168])/512


def sweep(s,rows,key='wood',grain=True,close=False):
    """Wrap one UV strip around a bent section. First axis follows grain."""
    a=np.asarray(rows,float)
    if close:a=np.concatenate([a,a[:,:1]],1)
    n,m=a.shape[:2]
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=2).mean(1))]
    widths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=1),axis=2).mean(0))]
    uv=[(v/lengths[-1],u/widths[-1]) for v in lengths for u in widths]
    dim=[lengths[-1],widths[-1]]
    if not grain:
        uv=[(v,1-u) for u,v in uv]
        dim.reverse()
    f=[]
    for i in range(n-1):
        for j in range(m-1):
            k=i*m+j
            f.extend([(k,k+1,k+m+1),(k,k+m+1,k+m)])
    s.chart(a.reshape(-1,3),f,uv,key,dim=dim)


def finial(s,x,y,z,k):
    # A single turned timber blank, including the point. No metal slot.
    rows=[[(x+k*r*cos(i*pi/2),y+k*r*sin(i*pi/2),z+k*h) for i in range(4)]
          for r,h in [(2.3,0),(1.7,2.5),(2.55,4.4)]]
    sweep(s,rows,close=True)
    points=rows[-1]+[(x,y,z+8.7*k)]
    # Cap the turned shoulder with a pointed end, avoiding a tiny horizontal lid.
    s.chart(points,[(i,(i+1)%4,4) for i in range(4)],
            [(1,.5),(.5,0),(0,.5),(.5,1),(.5,.5)],'wood',dim=[5,5])


def board(s,edge,out,thickness,height,extra,cut=False):
    # The *actual* free end row includes the upward sweep of the wing,
    # including the rise at the right corner. Both tile skins enter the timber.
    pts=np.array(edge,float)
    tip=pts[-1].copy()
    tip[:2]+=extra*(pts[-1,:2]-pts[-2,:2])/np.linalg.norm(pts[-1,:2]-pts[-2,:2])
    tip[2]+=.43
    pts[-1]=tip
    height=height[:-2]+height[-1:]
    out=np.asarray(out)
    up=np.array([0,0,1.])
    # Walk out from the ridge. Facing depends on which rake we are making.
    rows=[]
    for p,h in zip(pts,height):
        crown=p+up*(1.55 if thickness<3 else 1.14)
        a,b=crown+out*thickness*.55,crown-out*thickness*.45
        assert min(a[2],b[2])-p[2]>1.1
        rows.append([a-up*h,a,b,b-up*h])
    if np.dot(np.cross(rows[0][1]-rows[0][0],rows[0][2]-rows[0][0]),tip-pts[0])<0:
        rows=[r[::-1] for r in rows]
    sweep(s,rows,close=True)
    s.face(rows[-1],'wood')
    if cut:s.face(rows[0][::-1],'wood')


def stack(s):
    def ring(r,z):return [(7+i*r,19+j*r,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    rows=[ring(r,z) for r,z in [(4,70),(6.22,71.2),(6.22,82.6),(4.36,88.4),(6.12,90),(6.12,92.4)]]
    # Keep mortar courses horizontal on the shoulder. Separate the lip for a sharp rim.
    sweep(s,rows,'stone',False,True)
    inner=ring(3.85,92.4)
    s.strip(rows[-1],inner,'stone')
    s.strip(inner,ring(3.85,90.2),'iron')
    s.face(ring(3.85,90.2),'iron')


def dormer(s):
    s.pose(CX-25,3,0,-90)
    # Painted framing and a small lit window. Share the existing small E mask.
    s.panel(0,0,69.65,10.8,10.2,'window')
    s.charts[-1]['room_uv']=(s.charts[-1]['uv']-.5)*[12.5,19.8]+[148,192]
    s.face([(-5.4,0,79.85),(5.4,0,79.85),(0,0,85.6)],'plaster',uv=[(0,1),(1,1),(.5,0)])
    s.charts[-1]['room_uv']=np.array([[141.75,182.1],[154.25,182.1],[148,173]])
    for i in [-1,1]:
        x=i*5.4
        s.face([(x,0,68),(x,12,68),(x,12,80),(x,0,80)][::i],'frame')
        # Distance down the slope sets the vertical UV, the valley buries into the main roof.
        xyz=[(0,-1.02,87),(i*7.9,-1.02,79.25),(i*7.9,13,79.25),(0,19.5,87)][::i]
        uv=[(.18+(y+1.02)/SPAN[0],.024+np.hypot(x,87-z)/SPAN[1]) for x,y,z in xyz]
        s.face(xyz,'tile',uv=uv)
        beam(s,(0,-1.08,86.4),(7.98*i,-1.08,78.55),2.02)
        s.face([(i*7.9,-1.02,77.86),(i*7.9,13,77.86),(i*7.9,13,79.25),(i*7.9,-1.02,79.25)][::i],'wood')
    for start,end in [(-1.8,8.8),(8.8,19.4)]:
        beam(s,(0,start,86.86),(0,end,86.86),1.62,'ridge')
        c=s.charts[-1]
        c['uv'][:,0]=(18+c['uv'][:,0]*122.25)/184
        c['painted_caps']=True
    s.face([(-.81,-1.8,86.05),(.81,-1.8,86.05),(.81,-1.8,87.67),(-.81,-1.8,87.67)],'wood')
    s.panel(0,-.12,68.6,11.2,1.35,'wood')
    s.pose()


def silk(s,points):
    # Purple ground between the painted gold rim and the scissors.
    s.face(points,'sign',uv=[(.1,.555),(.2,.555),(.2,.35),(.1,.35)])


def fringe(s,l,r,y,z,count):
    silk(s,[(l,y,z-2),(r,y,z-2),(r,y,z),(l,y,z)])
    for x in np.linspace(l,r,count*2+1)[1::2]:
        s.face([(x-.95,y-.12,z-1.42),(x,y-.17,z-3.98),(x+.95,y-.12,z-1.42)],'brass',uv=[(0,0),(.5,1),(1,0)])


def shopfront(s):
    ring=[(7.05*cos(i*pi/3+pi/2),7.05*sin(i*pi/3+pi/2)) for i in range(6)]
    face=[(CX+x,-21.45,75.45+z) for x,z in ring]
    s.face(face,'sign',uv=[(.5+x/12.44,.5-z/14.23) for x,z in ring])
    s.strip([(x,-18.95,z) for x,y,z in face],face,'brass')
    for x in [21.5,52.4]:beam(s,(x,-14,23.3),(x,-22.28,30.25),1.32)
    path=[(-16,32.45),(-19.1,31.25),(-22.68,30.92)]
    for underside in [False,True]:
        p=[(x,y,z-(.14 if underside else 0)) for y,z in path for x in [20,54.6]]
        f=[(0,2,3),(0,3,1),(2,4,5),(2,5,3)]
        if underside:f=[tri[::-1] for tri in f]
        s.chart(p,f,[(u,v) for v in [.35,.45,.555] for u in [.1,.2]],'sign',dim=[34.6,7])
    fringe(s,20,54.6,-22.68,30.93,5)
    s.panel(37.3,-22.78,29.03,34.6,.68,'brass')



def package(s,x,y,z,w,d,h,key):
    a=[(x+i*w/2,y+j*d/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    b=[(u,v,z+h) for u,v,_ in a]
    s.strip(a,b,key)
    s.charts[-1]['uv']=s.charts[-1]['uv']*[.92,.17]+[.04,.69]
    s.face(b,key)


def kiosk():
    s=Surface(KIOSK+'_Mesh',local=True)
    for i in range(4):
        s.pose(0,0,0,i*90)
        beam(s,(-9.8,-9.8,-2),(-9.8,-9.8,25),2.1)
        if i!=2:
            s.panel(0,-9.65,-2,19.6,11.3,'frame')
            s.face([(9.8,-9.55,-2),(-9.8,-9.55,-2),(-9.8,-9.55,9.3),(9.8,-9.55,9.3)],'boards')
            a=-4.76 if i==1 else -11.4
            b=4.76 if i==3 else 11.4
            s.beam((a,-8.25,9.22),(b,-8.25,9.22),6.95,1.55,axis=(0,0,1),ends=False)
        fringe(s,-13.6,13.6,-13.6,25.24,3 if i==0 else 1)
        rows=[(13.61,25.24),(7.23,29.3),(.75,39.52)]
        points=[(x,-r,z) for r,z in rows for x in (-r,r)]
        run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(rows,axis=0),axis=1))]
        uv=[(.5+x/SPAN[0],.47-run[j//2]/SPAN[1]) for j,(x,_,_) in enumerate(points)]
        s.chart(points,[(0,1,3),(0,3,2),(2,3,5),(2,5,4)],uv,'tile',dim=[27.22,20])
    s.pose()
    s.face([(-13.61,13.61,25.2),(13.61,13.61,25.2),(13.61,-13.61,25.2),(-13.61,-13.61,25.2)],'boards')
    s.face([(-10,-10,.38),(10,-10,.38),(10,10,.38),(-10,10,.38)],'boards')
    # Bury the foot in the tile pyramid and cover the square opening.
    finial(s,0,0,38.68,.74)
    package(s,-4.35,-8,10,7.8,5.6,5.6,'folds')
    package(s,7.9,0,10,5.4,8,3.55,'cream')
    s.face([(1,-11.96,4.4),(7.8,-11.96,4.4),(7.8,-11.96,10.4),(1,-11.96,10.4)],'folds')
    s.face([(1,-11.96,10.4),(7.8,-11.96,10.4),(7.8,-5,10.4),(1,-5,10.4)],'folds')
    # Gilded eaves and contrasting timber brackets on the four posts.
    rim=[(x*13.7,y*13.7,24.45) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    s.strip(rim,[(x,y,z+.86) for x,y,z in rim],'brass')
    for i in range(4):
        s.pose(0,0,0,i*90)
        beam(s,(-9.8,-9.8,17.2),(-3.2,-9.8,25.35),1.5)
        slim(s.charts[-1])
    s.pose()
    return s

def economical(c):
    p=c['xyz'];x,y,z=p.T;k=c['key']
    # Braces bedded into plaster only need the painted front. Keep the corner
    # pillars, gable joinery, plates and projecting corbels in the round.
    if (k=='wood' and len(p)==10 and 36.9<=z.min()<65 and np.ptp(z)>12
        and np.ptp(y)<2.6 and (abs(y.mean()+18.5)<.5 or abs(y.mean()-30.8)<.4)):
        front=y.mean()<0
        target=np.min(y) if front else np.max(y)
        for i in range(4):
            ids=[i,i+1,i+6,i+5]
            if np.allclose(y[ids],target):
                c['xyz']=p[ids].copy()
                c['xyz'][:,1]=-18.16 if front else BACK+.16
                c['tri']=np.array([(0,1,2),(0,2,3)])
                c['uv']=np.array([[0,0],[0,1],[1,1],[1,0]],float)
                c['dim']=c['dim']*[1,.25]
                return True
    # Gable plaster reaches the underside of the roof. Both bottom corners
    # suffice for the straight wall head, even when it is open to view.
    if k=='plaster' and len(p)==14 and z.min()>65:
        ids=[0,1,2,3,4,5,6,13,10,7]
        c['xyz']=p[ids]
        c['uv']=c['uv'][ids]
        tri=np.array([(8,9,0),(8,6,7)]+[(8,i,i+1) for i in range(6)])
        def normal(pts):return np.cross(pts[1]-pts[0],pts[2]-pts[0])
        if normal(p[c['tri'][0]])@normal(c['xyz'][tri[0]])<0:tri=tri[:,::-1]
        c['tri']=tri
    return True


def cap_sections(c):
    """Continuous round main ridge. Read the collars from the painting and
    its normal map. Split at the low point and midway up each run so all
    four painted joints repeat four times without a step in the silhouette.
    """
    p=c['xyz']
    main=p[:,2].min()>85
    width=6 if main else 4
    if len(p)==width:
        return []  # close the new section at its actual ends
    if main:
        # Rounded clay crown with short skirts that enter both pitches.
        # The rows share the roof's longitudinal sweep.
        axis=p.reshape(3,width,3)[:,0,:]
        angle=np.linspace(-pi/2,pi/2,9)
        x=np.r_[-2.06,2.06*np.sin(angle),2.06]
        z=np.r_[-.25,1.08+2.06*np.cos(angle),-.25]
        p=np.array([np.column_stack([CX+x,np.full_like(x,y),base+.75+z])
                    for _,y,base in axis])
        groups=2
    else:
        mid=2 if p[:,0].mean()>0 else 7+old.SHIFT
        p[:,1]=mid+(p[:,1]-mid)*.78
        p=p.reshape(3,width,3)
        groups=2 if mid==2 else 1
    segments=[]
    for a,b in zip(p,p[1:]):
        arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
        k=len(a)
        for group in range(groups):
            n=4 if main or groups==1 else 3
            # Start and end inside a painted cap, away from the seam shadow.
            rows=[a+(b-a)*t/groups for t in (group,group+1)]
            uv=[((18+i*n*40.75)/184,.035+.93*v/arc[-1]) for i in [0,1] for v in arc]
            tris=[face for t in range(k-1) for face in [(t,t+k,t+k+1),(t,t+k+1,t+1)]]
            run=np.linalg.norm(b[0]-a[0])/groups
            segments.append(dict(c,xyz=np.vstack(rows),uv=np.array(uv),tri=np.array(tris),
                                 dim=np.array([run,arc[-1]]),painted_caps=True))
    if main:
        for row in [p[0,::-1],p[-1]]:
            uv=np.column_stack([.32+(row[:,0]-CX)*.038,.94-(row[:,2]-row[0,2])*.23])
            segments.append(dict(c,xyz=row.copy(),tri=np.array([(0,i,i+1) for i in range(1,len(row)-1)]),
                                 uv=uv,dim=np.array([4.12,3.39]),painted_caps=True))
    return segments


def line_shell(s):
    """Return all visible breaks into the room, including the oriel opening.
    The exterior remains on the standing walls. Move the lining inboard and
    close each exposed cut with the same depth as its supporting plate.
    """
    depth=3.0
    for c in s.charts:
        p=c['xyz'];x,y,z=p.T
        if c['key'] not in ('frame','plaster'):continue
        if z.min()>=37:
            for a,edge,sign in [(x,-31,1),(x,18,-1),(y,-18,1),(y,BACK,-1)]:
                if np.allclose(a,edge+sign*.18):
                    a[:]=edge+sign*depth
                    c['protect']=True
        if np.allclose(x,53.83):x[:]=54-depth
    # Close the daylight slot between the raised soffit and the east wall.
    # Run the plate up inside the roof, with a square lower edge in the room.
    for x,h in [(14.85,67.77),(18,66.24)]:
        row=[(x,y,h+abs(y-(BACK-18)/2)*1.65/27.58) for y in (-18,(BACK-18)/2,BACK)]
        if x<16:row.reverse()
        s.strip([(u,v,65.7) for u,v,z in row],row,'wood',closed=False)
        s.charts[-1]['protect']=True
    # End the exposed rake rafters in solid timber.
    for c in list(s.charts):
        p=c['xyz']
        if (c['key']=='wood' and len(p)==10 and p[:,0].min()<-36
                and p[:,2].min()>62 and np.ptp(p[:,1])<2.2):
            s.face(p[5:9],'wood')
    # Cut gables and exposed wall head. Order each pair toward the sky.
    for y,dy in [(-18,depth),(BACK,-depth)]:
        outer=next(c['xyz'][:7] for c in s.charts if c['key']=='plaster'
                   and len(c['xyz'])==10 and np.allclose(c['xyz'][:,1],y))
        edge=outer[:4] if y<0 else outer[3:]
        s.strip(edge.tolist(),(edge+[0,dy,0]).tolist(),'wood',closed=False)
    s.face([(-31,-18,66),(-28,-18,66),(-28,BACK,66),(-31,BACK,66)],'wood')
    # The rear face of the open shop gable was a paper-thin duplicate.
    gable=next(c['xyz'] for c in s.charts if len(c['xyz'])==5 and np.allclose(c['xyz'][:,0],54))
    edge=gable[[0,4,3]]
    s.strip(edge.tolist(),(edge+[-depth,0,0]).tolist(),'wood',closed=False)
    # A boxed sill, head and two jambs. Keep a clear view through the bay.
    loop=[(-15,48.4),(2,48.4),(2,62),(-15,62)]
    s.strip([(x,-18,z) for x,z in loop],[(x,-18+depth,z) for x,z in loop],'wood')
    s.charts[-1]['protect']=True
    # The surviving slope needs a solid cheek beneath its open ridge.
    line=[(CX,BACK+3.45,91.25),(CX,(BACK-18)/2,89.6),(CX,-21.45,91.25)]
    s.strip([(x,y,z-1.6) for x,y,z in line],[(x,y,z+1.7) for x,y,z in line],'wood',closed=False)
    beam(s,(-31,-18,65.35),(-31,BACK,65.35),2.25)
    for c in s.charts:
        if c['key'] in ('plaster','frame','boards') and c['xyz'][:,2].max()>31:
            c['protect']=True


def flower_box(s):
    # Match the awning's violet ground and pick out the top bead in gold.
    # Embed the back lip in the sill so this never has a terrain pivot.
    def rim(w,y,z):
        return [(CX+x,v,z) for x,v in [(-w,y),(w,y),(w,-24.86),(-w,-24.86)]]
    foot=rim(8.15,-28.76,44.88)
    top=rim(8.95,-29.65,47.87)
    lip=rim(9.14,-29.85,48.42)
    s.strip(foot,top,'sign')
    s.charts[-1]['uv']=s.charts[-1]['uv']*[.107,.19]+[.096,.35]
    s.face(foot[::-1],'wood')
    s.strip(top,lip,'brass')
    # Carry one painting around the folded foliage, keeping each blossom
    # continuous across the front and crown. The ends slope into the rim.
    rows=[(-9.14,48.42),(-6.3,50.9),(-3.1,50.35),(.8,51.48),
          (4.15,50.16),(6.16,50.74),(9.14,48.42)]
    pts=[];uv=[];tri=[]
    for i,(x,h) in enumerate(rows):
        u=(x+9.14)/18.28
        pts.extend([(CX+x,-29.85,48.42),(CX+x,-27.91,h),(CX+x,-24.86,48.42)])
        uv.extend([(u,1),(u,.58),(u,0)])
        if i:
            for k in (3*i-3,3*i-2):
                tri.extend([(k,k+3,k+4),(k,k+4,k+1)])
    s.chart(pts,tri,uv,'foliage',dim=[18.28,5.9])


def canted_bay(s,broken):
    # The front light is centred on the opening. The returns travel an
    # equal distance outward and back to the wall, including the sill.
    half,depth=7.6,6.2
    rear=half+depth
    front=-18-depth
    s.pose(CX,-18,0,0)
    for sign in (-1,1):
        beam(s,(sign*half,-depth,47.6),(sign*half,-depth,63),1.42)
        beam(s,(sign*rear,-.1,47.6),(sign*rear,-.1,63),1.48)
        beam(s,(sign*6.8,0,40.5),(sign*6.8,-6.5,46.94),2.02)
    # Carry the angled outlines into the soffit, sill and lintel.
    outline=[(-8.04,-7.03),(8.04,-7.03),(15.34,.27),(-15.34,.27)]
    for z,h in [(46.75,1.74),(62.05,1.34)]:
        lo=[(x,y,z) for x,y in outline]
        hi=[(x,y,z+h) for x,y in outline]
        s.strip(lo,hi,'wood',closed=True)
        s.face(hi,'boards',uv=[(.5+x/31,.05-y/8) for x,y in outline])
        s.face(lo[::-1],'boards',uv=[(.5+x/31,.05-y/8) for x,y in outline[::-1]])
    # One trapezoid on a true sloped plane, preserving the main tile scale.
    hood=[(-8.44,-7.9,63.26),(8.44,-7.9,63.26),(16.64,.3,66.1),(-16.64,.3,66.1)]
    s.face(hood,'tile',uv=[(.5+x/SPAN[0],.025+np.hypot(y-.3,z-66.1)/SPAN[1]) for x,y,z in hood])
    # Mitre the front rail into both cheeks. A continuous section closes
    # the small end-grain holes left by three separate open beams.
    rows=[]
    for i in [3,0,1,2]:
        sign=-1 if i in (0,3) else 1
        x,y,z=hood[i]
        run=.73*(np.sqrt(2)-1) if i in (0,1) else .73*np.sqrt(2)
        edge=.73 if i in (0,1) else 0
        rows.append([(x+sign*run*a,y-edge*a,z+.73*b)
                     for a,b in [(1,1),(1,-1),(-1,-1),(-1,1)]])
    sweep(s,rows,close=True)
    s.pose()
    if not broken:
        flower_box(s)
        old.plan.casement(s,half*2,14,(CX,front),0,48.3,0)
        for side in (-1,1):
            centre=(CX+side*(half+depth/2),front+depth/2)
            old.plan.casement(s,depth*np.sqrt(2),14,centre,0,48.3,45*side,True)


def shop_sign(s):
    # Turn the arm, brace and both faces together about the corner post.
    from model import prism
    s.pose(52.5,-13.5,0,-45)
    beam(s,(0,0,29.3),(19.5,0,29.3),1.36,'iron',True)
    beam(s,(.5,0,23.6),(8,0,29.3),1.08,'iron')
    beam(s,(12.9,0,29.35),(12.9,0,26.1),1.22,'brass')
    s.pose(*s.point((12.9,0,19.65)),-45)
    ring=[(7.12*cos(i*pi/3+pi/2),7.12*sin(i*pi/3+pi/2)) for i in range(6)]
    uv=[(.5+x/12.44,.5-z/14.42) for x,z in ring]
    prism(s,[(x,-.75,z) for x,z in ring],[(x,.75,z) for x,z in ring],'sign','brass',uv)
    s.pose()


def architecture(s,broken):
    keep=[]
    main=[]
    wing=[]
    for c in s.charts:
        p=c['xyz'];x,y,z=p.T;k=c['key']
        if c.get('front_bay'):continue
        # The old glazed bay, its canopy and both corbels go as a unit.
        if (p>=[-40.68,-5.65,41.9]).all() and (p<=[-30.12,17.65,67.13]).all():continue
        if broken and k in ('plaster','frame') and np.ptp(x)<.01 and -31.01<x[0]<-30.7 and z.min()>=37 and z.max()<=66:continue
        if not economical(c):continue
        if broken and k=='wood' and x.max()<-33 and z.min()>62 and np.ptp(y)>50:continue
        if k=='ridge':
            # Seat ridge ends behind the rake faces, including the raised shop end.
            if z.min()>85:
                y[y<-21]+=2.7
                y[y>33]-=2.7
            else:
                x[x>55.9]-=1.0
                x[x<-61]+=1.0
            # Both wing end caps now terminate entirely behind the outer oak.
            if len(p)==4 and z.max()<50:continue
            keep.extend(cap_sections(c))
            continue
        if old.loft_wall(c)==2:c.pop('room_uv',None)
        if z.min()>69.9 and (np.abs(p[:,:2]-[7,19])<5.85).all():continue
        if x.min()>47 and y.min()<-26 and k in ('iron','brass','sign'):continue
        # The front display moves to the lip of the canopy.
        sample=(x>25)&(x<41)&(y>-23)&(y<-16.45)&(z>15.55)&(z<30.7)
        if sample.any():p[sample]+=[0,-2.08,-1.38]
        if k=='wood' and len(p)==10 and np.ptp(x)>28 and z.min()>61 and np.ptp(y)<2.5:continue
        if k=='tile' and len(p)==15:
            for index,side in [(2,-1),(0,1)]:
                main.append((p[index::3].copy(),(0,side,0)))
        if k=='tile' and len(p)==9:
            outer=1 if x.mean()>0 else -1
            wing.append((p[(2 if outer>0 else 0)::3].copy(),(outer,0,0)))
        if k=='wood' and len(p)==6 and np.ptp(x)<.01 and abs(x[0])>55.9 and np.ptp(y)>19:continue
        keep.append(c)
    s.charts=keep
    # Seat the garment rail in the two shop posts. Match their axes.
    if not broken:
        anchors=[]
        for c in s.charts:
            p=c['xyz']; x,y,z=p.T
            if c['key']=='wood' and 52.38<x.min() and x.max()<53.24 and z.min()>27 and z.max()<=31 and np.ptp(z)>2.9:
                anchors.append(c)
            if c['key']=='wood' and np.ptp(y)>29 and np.ptp(x)<1.02 and 27<z.min()<28.1 and x.min()>52:
                p[y<-8,1]=-13.55
                p[y>10,1]=17.45
        s.charts=[c for c in s.charts if not any(c is a for a in anchors)]
    # Each straight masonry run uses one continuous painted panel. The paired
    # packages, floor shoes and cut ends share their perimeter UVs.
    joined=[]
    for c in s.charts:
        p=c['xyz'];x,y,z=p.T;k=c['key']
        if k=='stone' and z.min()==0 and z.max()==37:
            continue
        if k in ('cream','folds') and z.min()>=12 and z.max()<16:continue
        if k=='plaster' and z.min()==-19:continue
        if not broken and k in ('wood','boards') and len(p)==4 and x.min()>=-55.6 and x.max()<=-34.4 and 7<=z.min()<=28.5 and np.ptp(x)<=21.01 and y.min()>=-9.7 and y.max()<=-.95:
            if z.min()>=7.39 and (z.max()<=9.01 or z.min()>=26.79):continue
        joined.append(c)
    s.charts=joined
    s.box(CX,(BACK-18)*.5,0,49,BACK+18,37,'stone',top=False)
    for x,y in [(52.5,-13.5),(52.5,17.5),(19,-13.5)]:
        s.box(x,y,-19,4,4,26.6,'plaster')
    if not broken:
        for x,key,h in [(33.3,'folds',3.3),(43,'cream',2.2)]:
            package(s,x,-12,12.25,9,5.5,h,key)
        for z in [7.4,26.8]:
            s.box(-45,-6.39,z,21,6.6,1.6,'wood')
            # Exposed underside of the stockroom lintel.
            if z>10:s.face([(-55.5,-9.69,z),(-55.5,-3.09,z),(-34.5,-3.09,z),(-34.5,-9.69,z)],'boards')
    old.tile_uv(s)
    canted_bay(s,broken)
    if broken:
        s.face([(-31,BACK,37),(-31,-18,37),(-31,-18,66),(-31,BACK,66)],'frame')
        s.face([(-30.82,-18,37),(-30.82,BACK,37),(-30.82,BACK,66),(-30.82,-18,66)],'plaster')
    for edge,out in main:board(s,edge,out,3.54,[5.75,5.62,4.87,4.25,4.55,5.42],2.3,broken)
    for edge,out in wing:board(s,edge,out,2.52,[3.46,3.25,3.2,3.45],1.12,broken and out[0]>0)
    assert len(wing)==(3 if broken else 4) and len(main)==(2 if broken else 4)
    stack(s)
    if broken:
        line_shell(s)
    else:
        shop_sign(s)
        finial(s,CX,-21.45,92.9,1)
        finial(s,CX,BACK+3.45,92.9,.83)
        # Each wing has two rakes meeting at one exposed ridge end.
        # Seat a smaller turned blank in the oak, clear of the main walls.
        peaks={out[0]:edge[0] for edge,out in wing}
        assert set(peaks)=={-1,1}
        for x,y,z in peaks.values():
            finial(s,x,y,z+.5,.70)
        dormer(s)
        shopfront(s)



def lighter(s):
    """Keep the sewn silhouette but meet the two fabric faces at the silhouette.
    The two waist vertices still give the cloth a rounded, readable volume.
    """
    keep=[]
    for c in s.charts:
        p=c['xyz']; k=c['key']
        if k in ('plum','green','saffron','linen'):
            if len(p)==22:continue
            if len(p)==11:
                # The two sets of sleeve vertices are paired by their common outline.
                if keep and keep[-1]['key']==k and len(keep[-1]['xyz'])==11:
                    a=keep[-1]['xyz']
                    p[:10]=a[:10]=(p[:10]+a[:10])*.5
        if k=='brass' and len(p)==10 and np.ptp(p[:,0])<20:
            # Thin hanging hook in a triangular section.
            slim(c)
        if k=='wood' and len(p)==20 and np.ptp(p[:,2])>22 and np.ptp(p[:,0])<5:
            # Keep the flared shoulder, let the shaft land directly in the stone shoe.
            idx=np.r_[0:5,10:20]
            c['xyz']=p[idx]
            c['uv']=c['uv'][idx]
            c['tri']=c['tri'][:16]

        keep.append(c)
    s.charts=keep


def slim(c):
    p=c['xyz'].reshape(2,5,3)
    # Triangle with the same bearing and axis. Preserve the existing seam.
    q=p[:,:4].mean(1)
    u=p[:,1]-p[:,0];v=p[:,3]-p[:,0]
    c['xyz']=np.stack([q+.63*(cos(t)*u+sin(t)*v) for t in np.arange(4)*2*pi/3],1).reshape(8,3)
    c['tri']=np.array([(j,j+1,j+5) if i==0 else (j,j+5,j+4) for j in range(3) for i in range(2)])
    c['uv']=np.array([(i,j/3) for i in range(2) for j in range(4)])


def lightcart():
    s=Surface(CART+'_Mesh',local=True)
    for sign in (-1,1):
        y=7.25*sign
        # A bevelled tyre and an open hub. Both faces remain visible at grazing angles.
        rings=[(3.9,-.72),(5.4,0),(3.9,.72),(3.9,-.72)]
        pts=[(r*cos(i*pi/4),y+d,5.4+r*sin(i*pi/4)) for r,d in rings for i in range(9)]
        faces=[t for j in range(3) for k in range(j*9,j*9+8) for t in ((k,k+9,k+10),(k,k+10,k+1))]
        s.chart(pts,faces,[(i/8,j/3) for j in range(4) for i in range(9)],'wood',dim=[30,5])
        for angle in (.25*pi,.75*pi):
            x,z=4.5*cos(angle),4.5*sin(angle)
            beam(s,(-x,y,5.4-z),(x,y,5.4+z),1.1)
            slim(s.charts[-1])
    # Recess both ends inside the crossing spokes, without exposed axle caps.
    beam(s,(0,-7.25,5.4),(0,7.25,5.4),1.08,'iron')
    # Raise the bed edge to form the rail. Join it to both sloping handles.
    lo=[(i*10,j*6.05,6.15) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    hi=[(x,y,7.46) for x,y,z in lo]
    s.strip(lo,hi,'boards')
    s.face(hi,'boards')
    for y in (-5.45,5.45):
        s.beam((7.7,y,6.55),(18,y,9.3),1.28,1.28,'wood',axis=(0,0,1),buried_start=True)
    for x,h,key in [(-4.83,6.5,'folds'),(4.83,4.2,'cream')]:
        package(s,x,0,7.45,9.44,9.5,h,key)
    return s


def make(out):
    import paint
    paint.flower_cell()
    if '--paint' in sys.argv:
        from sacristan import alternate
        box,source,crop,_,contrast=paint.regions['ridge']
        paint.region('ridge',box,source,crop,(175,118,173),contrast)
        paint.build(out)
        alternate(out,[('tile',(190,107,188)),('ridge',(98,70,112))])
    parts=old.raw_parts()
    parts[KIOSK]=kiosk()
    parts[CART]=lightcart()
    # The tabletop carries the cloth. Keep the top painting, tool panel and
    # the hanging cloth with both faces, removing the wafer at the three edges.
    table=parts[A+'_Cutting']
    table.charts=[c for c in table.charts if c['xyz'][:,2].max()>15.765 or c['xyz'][:,2].min()<10]
    for c in parts[A+'_Fitting'].charts:
        if c['key']=='wood' and len(c['xyz'])==10 and c['xyz'][:,2].max()<7:slim(c)
    for key in [A,SHELL,A+'_Fitting',KIOSK]:lighter(parts[key])
    old.PIVOTS[KIOSK]=((69,-78,0),-32)
    for name in (A,SHELL):architecture(parts[name],name==SHELL)
    for name,s in parts.items():
        old.compact(s,out)
        from collections import Counter
        dist=Counter()
        for c in s.charts:dist[c['key']]+=len(c['xyz'])
        print(name,dist,flush=True)
    old.emit(out,parts)
    site=out/'site.json'
    data=json.loads(site.read_text())
    data['canted_bay']=True
    data['fan_apron']='--fan-apron' in sys.argv
    site.write_text(json.dumps(data))
    from court13 import layout
    layout(out)


if __name__=='__main__':make(Path(sys.argv[1]))
