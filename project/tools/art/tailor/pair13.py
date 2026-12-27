"""Pair 13. Build the approved 12B in district space and pack its three UV sets."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from model import A, Surface, rot, ROOT, RECT, cells, mesh, layout, register, cutting, shirt, beam, shop, wall
import study09 as plan
import study12 as profile
from sacristan import CART, cart
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'textile'))
from scan_visibility import scan

YAW=15
SHELL=A+'_CON+PIL'
SHIFT=plan.BACK-26
TABLE=(15,-49,.22)
PIVOTS={A+'_Fitting':((-25,-43,0),24), A+'_Cutting':(TABLE,-3)}
CART_POSITION=[-100,-72,0,42]


def wing(s,storefront,broken=False):
    """Two gently easing pitches with a shallow sweep, subordinate to the steep house."""
    if storefront:
        left,right,mid,half,seat,peak=16.95,54.95,17,17,32,44
        outside,face,material=1,53,'plaster'
    else:
        left,right,mid,half,seat,peak=-61.15,-30.99,7,19,34,45
        outside,face,material=-1,-59,'stone'
    # Keep one continuous tile island around the change of pitch.
    width=right-left
    section=np.array([[0,peak],[half*.64,seat+3.05],[half+2.7,seat-.9]])
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(section,axis=0),axis=1))]
    rise=1.1 if storefront else .92
    for side in (-1,1):
        vv=[];uv=[];ff=[]
        for j,(d,z) in enumerate(section):
            for i in range(3):
                vv.append((left+i*width/2,mid+side*d,z+rise*abs(i-1)))
                uv.append((i*width/100,lengths[j]/46))
            if j:
                for k in (3*j-3,3*j-2):
                    ff.extend([(k,k+1,k+4),(k,k+4,k+3)])
        if side<0:ff=[tri[::-1] for tri in ff]
        if broken and side==-1:
            for i in (0,2):
                for j in (0,3):
                    beam(s,vv[i+j],vv[i+j+3],1.7)
            beam(s,vv[6],vv[7],1.8)
            beam(s,vv[7],vv[8],1.8)
            continue
        top=[(x,y,z+1.5) for x,y,z in vv]
        size=[width,lengths[-1]]
        s.chart(top,ff,uv,'tile',dim=size)
        s.chart(vv,[t[::-1] for t in ff],uv,'boards',dim=size)
        rake=top[(2 if outside>0 else 0)::3]
        if side*outside<0:rake.reverse()
        edge=top[-3:]
        if side>0:edge.reverse()
        for points in (edge,rake):
            s.strip([(x,y,z-1.85) for x,y,z in points],points,'wood',closed=False)
    # Close and line the free end. Its centre sits directly under the ridge.
    z_end=rise*abs(2*(face-left)/width-1)
    gable=[(face,mid-half,seat-.4),(face,mid+half,seat-.4),
           (face,mid+half*.64,seat+3.05+z_end),(face,mid,peak+z_end),
           (face,mid-half*.64,seat+3.05+z_end)]
    if outside<0:gable.reverse()
    uv=[(.5+(y-mid)/(half*2),1-(z-seat+.4)/(peak-seat+2)) for _,y,z in gable]
    s.face(gable,material,uv=uv)
    if storefront or broken:
        s.face([(x-outside*.17,y,z) for x,y,z in gable[::-1]],'plaster' if storefront else 'boards',uv=uv[::-1])
    # Low rolled cap with a continuous seam. Both ends of the ridge are higher.
    cap=[(-1.6,-.25),(-1.18,2.1),(1.18,2.1),(1.6,-.25)]
    pp=[(left+i*width/2,mid+y,peak+z+rise*abs(i-1)) for i in range(3) for y,z in cap]
    faces=[]
    for base in (0,4):
        for k in range(base,base+3):faces.extend([(k,k+4,k+5),(k,k+5,k+1)])
    s.chart(pp,faces,[(i/2,j/3) for i in range(3) for j in range(4)],'ridge',dim=[width,7])
    s.face(pp[-4:][::-1] if outside>0 else pp[:4],'ridge')


def table():
    # Keep the existing painting intact and register the entire tool panel to
    # a folded piece of fabric on the spread cloth. The metal and relief follow
    # the same UVs. No change to the scissors on the projecting shop sign.
    s=Surface('Cutting',local=True)
    cutting(s)
    panel=next(c for c in s.charts if c['key']=='cut')
    panel['key']='teal'
    s.pose(.65,-1.05,15.92,-9)
    s.face([(-3.75,-4.35,0),(3.75,-4.35,0),(3.75,4.35,0),(-3.75,4.35,0)],'cut')
    s.pose()
    return s


def loft_wall(c):
    p=c['xyz']
    if c['key'] in ('plaster','frame') and len(p)==4 and np.allclose([p[:,2].min(),p[:,2].max()],[37,66]):
        if np.allclose(p[:,1],plan.FRONT):return 1
        if np.allclose(p[:,0],plan.LEFT):return 2
        return 3
    return 0


def shell():
    from copy import deepcopy
    s=Surface(A+'_Shell',local=True)
    plan.home(s,False,True)
    kept=[]
    for c in s.charts:
        p=c['xyz']
        # Retain both projecting frames, removing every pane and the west slope.
        if c['key']=='window' or (len(p)==15 and p[:,0].min()<-31 and p[:,2].max()>85):continue
        # Strip the exposed rake and remove the loose diagonal braces
        # beside the broken windows. Retain the hood supports.
        if c['key']=='wood' and len(p)==10:
            if p[:,0].max()<-6 and np.ptp(p[:,0])>28 and p[:,2].min()>62:continue
            if p[:,2].min()>37 and p[:,2].max()<55 and np.ptp(p[:,0])>10:continue
        side=loft_wall(c)
        if side in (1,2):continue
        if side==3 or (len(p)==14 and c['key']=='plaster'):
            inside=deepcopy(c)
            inside['tri']=inside['tri'][:,::-1]
            axis=np.argmin(np.ptp(p,axis=0))
            inside['xyz'][:,axis]+=-.18 if p[0,axis]>0 else .18
            kept.append(inside)
        kept.append(c)
    s.charts=kept
    # Openings through the wall behind the oriels, including the inward returns.
    for x,y,angle,lo,hi,z in [(plan.CX,-18,0,-24.5,24.5,48.4),(-31,6,-90,6-plan.BACK,24,48.9)]:
        s.pose(x,y,0,angle)
        for a,b,h,t in [(lo,-8.5,37,66),(8.5,hi,37,66),(-8.5,8.5,37,z),(-8.5,8.5,z+13.6,66)]:
            wall(s,a,b,0,h,t,'plaster' if not angle else 'frame')
            wall(s,a,b,.18,h,t,'plaster',True)
    s.pose()
    s.face([(-31,-18,37),(18,-18,37),(18,plan.BACK,37),(-31,plan.BACK,37)],'boards')
    for y in (-8,19):
        lift=abs(y-6.13)*profile.LIFT/(plan.DEPTH/2+3.45)
        pts=[(plan.CX-x,y,z+lift) for x,z in profile.PROFILE[[0,1,2,4]]]
        for a,b in zip(pts,pts[1:]):beam(s,a,b,2.1)
    start=len(s.charts)
    plan.stores(s,wing)
    s.charts[start:]=[c for c in s.charts[start:] if c['key'] not in ('shutter','shelf') and
                      not (c['key']=='wood' and c['xyz'][:,2].min()>=9 and 9<c['xyz'][:,2].max()<=26.51)]
    wall(s,-54.4,-35.6,-5.75,8,27,'stone')
    for c in s.charts[start:]:c['xyz'][:,1]+=SHIFT
    start=len(s.charts)
    shop(s,True,plastered=True)
    profile.shop_bearings(s,start)
    wing(s,True,broken=True)
    for c in s.charts[start:]:c['xyz']+=[1,-15,0]
    return s


def salvage():
    stock=Surface('TailorStock',local=True)
    for j in range(3):
        beam(stock,(-39,-35+3*j,1.35),(-17,-35+3*j,1.35),2.65,'wood',True)
    stock.box(-24,-32,2.7,9,7,3.8,'tile')
    broken=Surface('TailorBreakage',local=True)
    for x,y,a,length in [(-43,-19,-32,8),(32,-25,16,10),(-27,-26,-57,8)]:
        broken.pose(x,y,0,a)
        beam(broken,(-length,0,1.1),(length,0,2.3),2.2,'wood',True)
        broken.pose(x+2,y-2,0,a+27)
        broken.box(1,-.3,.05,5,4,1.1,'tile')
    broken.pose(-19,3,37,21)
    beam(broken,(-8,-9,1.2),(8,9,1.5),2.3,'wood',True)
    return {stock.name:stock,broken.name:broken}



def raw_parts():
    standing,_,_=plan.surface(shaped=True,wing=wing,plastered=True)
    standing.name='Standing'
    for c in standing.charts:
        side=loft_wall(c)
        if side in (1,2):
            x,y,z=c['xyz'].T
            u,h=(x-plan.CX,55.3) if side==1 else (6-y,55.8)
            c['room_uv']=np.column_stack((224+1.25*u,192-1.65*(z-h)))
    fit=Surface('Fitting',local=True)
    shirt(fit,0,0,12.5,'linen',0,True)
    return {A:standing,SHELL:shell(),A+'_Fitting':fit,A+'_Cutting':table(),CART:cart(),**salvage()}


def compact(s,folder):
    # Check every source triangle above the horizon in the original local frame.
    # Cache only identical geometry. A fresh scan is mandatory after modelling.
    points=[];faces=[]
    for c in s.charts:
        faces.extend(c['tri']+len(points))
        points.extend(c['xyz'])
    v=np.asarray(points);f=np.asarray(faces)
    key=hashlib.sha256(v.tobytes()+f.tobytes()).hexdigest()[:20]
    path=folder/(s.name+'-'+key+'.npy')
    if not path.exists():
        np.save(path,scan(v,f))
    hits=np.load(path)
    start=0
    kept=[]
    for c in s.charts:
        n=len(c['tri'])
        live=hits[start:start+n]>0
        start+=n
        xyz=c['xyz']
        # Protect exposed foundations, glass, doorways and downward returns.
        if c.get('protect') or (xyz[:,2].min()<0 and xyz[:,2].max()>0) or c['key'] in ('window','door'):
            live[:]=True
        if not live.any():
            continue
        ids=np.unique(c['tri'][live])
        if len(ids)<len(xyz):
            use=np.isin(c['tri'],ids).all(1)
            c['tri']=np.searchsorted(ids,c['tri'][use])
            for k in ('xyz','uv','room_uv'):
                if k in c:c[k]=c[k][ids]
        kept.append(c)
    s.charts=kept
    print(s.name,'input',len(v),'kept',sum(len(c['xyz']) for c in kept),'tris',len(f),flush=True)


def tile_uv(s):
    """Unroll each half across its changing pitches at the same physical tile size."""
    span=158*np.array([184,168])/512
    for c in s.charts:
        if c['key']!='tile' or c['xyz'][:,2].max()<10:continue
        if len(c['xyz'])==4:
            c['uv']=.5+(c['uv']-[.24,.1425])/[.4,.235]*c['dim']/span
            continue
        p=c['xyz'].reshape(-1,3,3)
        # Each half is a ruled surface. In its developed plane the straight
        # cross members stay parallel. Only their offset changes with pitch.
        points=[];uv=[];tri=[]
        for i in [0,1]:
            axis=p[0,i+1]-p[0,i]
            width=np.linalg.norm(axis)
            delta=np.diff(p[:,1],axis=0)
            shift=delta@(axis/width)
            run=np.sqrt((delta**2).sum(1)-shift**2)
            offset=np.r_[0,np.cumsum(shift)]
            offset-=offset[-1]/2
            distance=np.r_[0,np.cumsum(run)]
            base=len(points)
            for row in range(len(p)):
                for col in [i,i+1]:
                    points.append(p[row,col])
                    uv.append([.5+((col-1)*width+offset[row])/span[0],.025+distance[row]/span[1]])
            for face in c['tri']:
                if min(face%3)==i:tri.append(base+(face//3)*2+face%3-i)
        c.update(xyz=np.array(points),uv=np.array(uv),tri=np.array(tri))



def emit(out,parts):
    (out/'bake').mkdir(exist_ok=True)
    layout([c for s in parts.values() for c in s.charts])
    RECT.update(cells)
    results=[];placements={CART:CART_POSITION}
    for name,s in parts.items():
        for c in s.charts:register(c)
        if name in PIVOTS:
            point,yaw=PIVOTS[name]
            placements[name]=[*list(ROOT+rot(YAW)@point),YAW+yaw]
        elif name!=CART:
            for c in s.charts:c['xyz']=ROOT+c['xyz']@rot(YAW).T
        m=mesh(s)
        assert np.isfinite(m['vertices']).all()
        results.append(dict(asset_id=name,kind='model',meshes=[m]))
    (out/'bake/models.json').write_text(json.dumps(results,allow_nan=False))
    for model in results:
        for v in model['meshes'][0]['vertices']:
            v[12]+=.5;v[13]-=.5;v[14]+=.5;v[15]-=.5
    (out/'models.json').write_text(json.dumps(results,allow_nan=False))
    (out/'placements.json').write_text(json.dumps(placements,indent=2))
    (out/'counts.json').write_text(json.dumps({m['asset_id']:len(m['meshes'][0]['vertices']) for m in results},indent=2))
    (out/'site.json').write_text(json.dumps(dict(origin=ROOT.tolist(),yaw=YAW,storage_shift=SHIFT)))
    (out/'study.json').write_text(json.dumps(dict(results[0]['meshes'][0],storage_shift=SHIFT)))


if __name__=='__main__':
    out=Path(sys.argv[1])
    if '--paint' in sys.argv:
        import paint, sacristan
        # Match the Workshop swatches measured in the approved study.
        box,source,crop,_,contrast=paint.regions['ridge']
        paint.region('ridge',box,source,crop,(175,118,173),contrast)
        paint.build(out)
        sacristan.alternate(out,[('tile',(190,107,188)),('ridge',(98,70,112))])
        sys.exit(0)
    parts=raw_parts()
    for key in [A,SHELL]:tile_uv(parts[key])
    compact(parts[A],out)
    compact(parts[SHELL],out)
    emit(out,parts)
