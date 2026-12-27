"""Production charts. Keep all hero geometry in the painted cell."""
import numpy as np
from surfaces import Surface, unit

class Compact(Surface):
    def beam(self,p,q,width,depth,key='wood',axis=(0,1,0),ends=True,*,buried_start=False):
        # Wrap small members and fold their end grain out from a long edge.
        # This leaves one seam along the span with two fewer splits per end.
        p,q=map(lambda x:np.asarray(x,float),(p,q))
        t=unit(q-p)
        u=unit(np.cross(t,axis))
        v=np.cross(t,u)
        if (self.name=='Scaffolding' and key=='wood') or (self.name.endswith('_Arbor') and width<1.7) or (not ends and width<3 and key=='wood'):
            cross=[(-.57,-.5),(.57,-.5),(0,.66)]
        else:
            cross=[(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]
        n=len(cross)
        ring=[x*width*u+y*depth*v for x,y in cross]
        ring.append(ring[0])
        length=np.linalg.norm(q-p)
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ring,axis=0),axis=1))]
        pts=[base+r for base in (p,q) for r in ring]
        uv=[(x,y) for x in (0,length) for y in dist]
        tri=[]
        for i in range(n):
            tri.extend([(i,i+1,i+n+2),(i,i+n+2,i+n+1)])
        if ends:
            for j in range(int(buried_start),2):
                start=j*(n+1)
                ids=[start,start+1]
                for k in range(2,n):
                    ids.append(len(pts))
                    pts.append((p,q)[j]+ring[k])
                    x,y=cross[k]
                    uv.append((j*length+(2*j-1)*(y+.5)*depth,(x-cross[0][0])*width))
                for i in range(1,n-1):
                    face=(start,ids[i],ids[i+1])
                    tri.append(face if j else face[::-1])
        uv=np.array(uv)
        uv[:,1]*=-1
        size=np.ptp(uv,axis=0)
        self.chart(pts,tri,(uv-uv.min(0))/size,key,dim=size)

    def box(self,x,y,z,w,d,h,key,*,sides=(0,1,2,3),top=True):
        # Narrow bands, stacked tile bundles, cuffs and trunk lid.
        if len(sides)==4 and (key in ('render','lid','slate','boards','wood','stone') or self.name.endswith('_Mirror')) and h<6:
            ring=[(x+w*i/2,y+d*j/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            self.strip([(*a,z) for a in ring],[(*a,z+h) for a in ring],key)
            if top:self.face([(*a,z+h) for a in ring],key)
            return
        super().box(x,y,z,w,d,h,key,sides=sides,top=top)

def arbor(name,record):
    s=Compact(name,True)
    p=np.asarray(record['points'])
    # Tie-backed cloth has two visible faces. Use the same wine painting
    # and warp direction as the gallery. Preserve the actual pinched outline.
    rows=[[0,1,4,6,8],[3,2,5,7,9],[11,10,12,13,14],[16,15,17,18,19]]
    index={v:(1-i/4,j/3) for j,row in enumerate(rows) for i,v in enumerate(row)}
    uv=[index[i] for i in range(20)]
    faces=np.array(record['tri'][:24])
    if np.cross(p[faces[0,1]]-p[faces[0,0]],p[faces[0,2]]-p[faces[0,0]])[1]>0:faces=faces[:,::-1]
    s.chart(p[:20],faces,uv,'wine',dim=[10,34])
    s.chart(p[:20]+[0,.13,0],faces[:,::-1],uv,'wine',dim=[10,34])
    for a,b,axis in [(20,36,0),(36,52,0),(52,72,2),(72,92,2),(92,112,2),
                     (112,128,1),(128,144,1),(144,160,1)]:
        v=p[a:b]
        c=(v.max(0)+v.min(0))/2
        w,d,h=np.ptp(v,axis=0)
        if axis==2:
            s.beam(c-[0,0,h/2],c+[0,0,h/2],w,d,ends=False)
        elif axis==0:
            s.beam(c-[w/2,0,0],c+[w/2,0,0],h,d,buried_start=True)
        else:
            s.beam(c-[0,d/2,0],c+[0,d/2,0],h,w,axis=(1,0,0))
    return s
