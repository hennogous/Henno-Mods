"""One atlas, six receivers. All coordinates in the original FGX instance frames."""
from pathlib import Path
import json
import numpy as np

HERE = Path(__file__).resolve().parent
FRAMES = json.loads((HERE/'frames.json').read_text())
ATLAS = 'CSC_ALL_Decals'
EDGE_SPLIT = 200  # Within slot 2, rectangular ends left, square ends right.
BAKERY = 'CSC_BAKERS_Bakery_Apron'
ORIGINAL = {
    'Bakery': 'CSC_ALL_Stage_3_Cobble_Decals',
    'Apothecary': 'CSC_APOTHECARIES_Apothecary_Cobbles',
    'Alchemist': 'CSC_APOTHECARIES_Alchemist_Cobbles',
    'Cafe': 'CSC_ALL_Stage_4_Cobble_Decals',
    'Fashion_House': 'CSC_ALL_Stage_4_Garden_Path_Decal',
    'Tailor': 'CSC_TAILORS_Tailor_Cobbles',
}
TAGS = {'Bakery':'BAKERS','Cafe':'BAKERS','Apothecary':'APOTHECARIES',
        'Alchemist':'APOTHECARIES','Fashion_House':'TAILORS','Tailor':'TAILORS'}


def asset(key):
    return BAKERY if key == 'Bakery' else FRAMES[key]['geometry']


def corner(cell):
    # Same 320 px live area and 340 px pitch as CSC_ALL_Court.
    return np.array([12+340*(cell%3),12+340*(cell//3)])


class Receiver:
    def __init__(self, key):
        self.frame = np.array(FRAMES[key].get('frame', []))
        self.verts = []
        self.faces = []
        self.lookup = {}
        self.mesh = dict(name=FRAMES[key]['mesh'], vertices=self.verts, triangles=self.faces,
                         materials=[dict(name=FRAMES[key]['group'])])
        self.model = dict(asset_id=BAKERY if key=='Bakery' else FRAMES[key]['model'],
                          kind='decal', meshes=[self.mesh])

    def patch(self, points, uv, cell):
        xyz = np.asarray(points, float)
        uv = np.asarray(uv, float)
        assert uv.min() >= -1e-6 and uv.max() <= 1.000001
        # Derive the frame from the actual projected plane, including rotated patches.
        axes = np.linalg.lstsq(np.c_[uv, np.ones(len(uv))], xyz, rcond=None)[0][:2]
        t, b = axes / np.linalg.norm(axes,axis=1)[:,None]
        assert abs(t@b)<.0001
        ids = []
        for v, st in zip(xyz, (corner(cell)+320*uv)/1024):
            k = tuple(np.round([*v,*st],6))
            if k not in self.lookup:
                self.lookup[k] = len(self.verts)
                self.verts.append([*v,0,0,1,*t,*-b,*st,*st,*st])
            ids.append(self.lookup[k])
        for j in range(1,len(ids)-1):
            area=np.cross(xyz[j]-xyz[0],xyz[j+1]-xyz[0])[2]
            if abs(area)<1e-6:
                continue
            tri = [ids[0],ids[j],ids[j+1]]
            self.faces.append((tri if area>0 else tri[::-1])+[0])

    def project(self, xy, dims):
        return np.c_[np.array(xy)/dims,np.ones(len(xy))]@self.frame


def box(x0,y0,x1,y1):
    return np.array([(x0,y1),(x1,y1),(x1,y0),(x0,y0)],float)


def bakery_courses():
    # Surveyed courses in the prior projection. x extents are the old mask edges.
    # Snap to the closest mortar joint so the road-facing ends use whole stones.
    limits=[(584,1214),(539,1349),(494,1394),(449,1439),(404,1484),(359,1529),
            (224,1574),(179,1619),(224,1664),(179,1709),(134,1754),(179,1799),
            (224,1844),(179,1889),(224,1934),(269,1889),(314,1934),(359,1889),
            (404,1934),(449,1889),(494,1934),(629,1889),(674,1844),(809,1889),
            (854,1844),(1079,1709),(1214,1484)]
    # 24 courses of square setts in the former 27-course rectangular footprint.
    return (2048,2048),(25,457),(52,52),(12,12),[limits[int((i+.5)*27/24)] for i in range(24)]


def apron(key, rec):
    # The road turns use the alpha edges of two existing ten-course
    # paintings. Reuse the right corner at both sites and lay the rest in
    # smaller repeating courses. All dimensions below are original UV pixels.
    def field(cell, extent, portion=None):
        xy=box(*extent)
        if key=='Alchemist':
            # Both sites use the same painted 45 by 23 pixel sett. The
            # legacy planes differ in scale. Keep the centre of the road
            # edge fixed and adjust every course about that common point.
            origin=np.array([517.5,667])
            xy=origin+(xy-origin)*scale
        uv=box(0,0,1,1) if portion is None else box(*portion)
        rec.patch(rec.project(xy,dims),uv,cell)

    def edge(extent, first, left=False):
        # Nine stones across and ten courses high, including the soil.
        # Crop at the inner joint. Never scale the painted edge to fit.
        x,y,r,b=extent
        dx,dy=(45,23) if key=='Alchemist' else (90,46)
        u=EDGE_SPLIT/320
        a=u*(1-(r-x)/(9*dx))
        lo,hi=first/10,(first+(b-y)/dy)/10
        field(2,extent,(u,hi,a,lo) if left else (a,lo,u,hi))

    if key=='Alchemist':
        dims=(1024,1024)
        other=np.array(FRAMES['Apothecary']['frame'])
        scale=np.linalg.norm(other[0])/np.linalg.norm(rec.frame[0])
        # Reuse the same aligned courses across the terrace and copper still.
        field(7,(22.5,437,472.5,667))
        field(1,(472.5,437,540,667),(0,0,.1875,1))
        field(8,(540,437,990,667))
        field(1,(45,391,315,437),(.0625,0,.8125,.2))
        # Carry the middle field under the bellows up to the tower. The
        # diagonal foundation exposes soil here if only two rows are laid.
        field(1,(315,207,630,437),(.0625,0,.9375,1))
        # One continuous exposed edge between the door and the bench.
        # Turn a shorter run under the glass receiver on the opposite side.
        edge((630,207,1035,437),0)
        edge((0,299,202.5,391),6,left=True)
        # Turn the painted left return 180 degrees at the tower door.
        # Seven courses ease into the straight field with the same pitch.
        field(7,(742.5,46,1012.5,207),(.6,.7,0,0))
    else:
        dims=(2048,1024)
        field(8,(942,533,1842,993))
        field(1,(222,533,942,993))
        field(1,(492,303,1212,533),(0,.1,1,.6))
        edge((1212,303,1842,533),3)
        edge((1482,73,1842,303),0)
        edge((-3,579,222,947),0,left=True)


def rectangles(mask):
    """Cover each clipped patch with disjoint quads. Prefer tall interior spans."""
    while mask.any():
        best = (0,)
        for y in range(len(mask)):
            cols = mask[y].copy()
            for end in range(y+1,len(mask)+1):
                cols &= mask[end-1]
                if not cols.any():
                    break
                edges = np.flatnonzero(np.diff(np.r_[False,cols,False]))
                for x,r in edges.reshape(-1,2):
                    best=max(best,((r-x)*(end-y),x,y,r,end))
        _,x,y,r,end=best
        mask[y:end,x:r]=False
        yield box(x,y,r,end)


def bakery(rec):
    dims, origin, step, (nx,ny), courses = bakery_courses()
    # Half-brick offsets, full painted units. No drawn lines or shader pattern.
    grid=np.zeros((len(courses), 2*nx*4),bool)
    for j,(left,right) in enumerate(courses):
        extent=(np.array([left,right])-origin[0])/step[0]
        a,b=(2*np.rint(extent-(j%2)*.5)+(j%2)).astype(int)
        assert 0<=a<b<=grid.shape[1]
        grid[j,a:b]=True
    # Replace the two long stair-stepped sides, including the soil margin.
    # The square sub-strip has five stone widths and ten courses. Turn the
    # second run end for end so both full-opacity edges meet the interior.
    # Continue around the table with shorter sections from the same
    # painting. End each crop beside a shorter course or at the gutter so
    # filtering cannot pull a sliver of the next stone into the soil.
    for left,top,bottom,turn,first in [(2.5,5,12,False,0),
                                       (3,12,14,False,8),
                                       (5.5,14,17,False,3),
                                       (7.5,17,19,False,8),
                                       (32,12,21,True,1)]:
        part=box(left,top,left+5,bottom)
        local=(part-[left,top-first])/[5,10]
        if turn:
            grid[top:bottom,int(2*left):]=False
            local=1-local
        else:
            grid[top:bottom,:int(2*(left+5))]=False
        local[:,0]=(EDGE_SPLIT+local[:,0]*(320-EDGE_SPLIT))/320
        rec.patch(rec.project(origin+part*step,dims),local,2)
    for j in range(0,len(grid),ny):
        for i in range(0,grid.shape[1],2*nx):
            for part in rectangles(grid[j:j+ny,i:i+2*nx].copy()):
                xy=origin+(part+[i,j])*[step[0]/2,step[1]]
                rec.patch(rec.project(xy,dims),part/[2*nx,ny],0)


def clip(poly,axis,k,side):
    result=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if side*(a[axis]-k)>=0:
            result.append(a)
        if (a[axis]-k)*(b[axis]-k)<0:
            result.append(a+(b-a)*((k-a[axis])/(b[axis]-a[axis])))
    return result


def cafe(rec):
    # Work in the shop's street-aligned frame. The first row supports the
    # steps and the counter. Let the road and the garden show between fans.
    # Finish with one intact circle beneath each table and at the door.
    thresholds = [(70,115,8), (95,116,-23), (120,117,5), (144,117,-13)]
    returns = [(53,87,13), (77,84,-21), (116,83,18), (155,103,6),
               (84,100,17), (133,103,-7)]
    seats = [(62,101,11), (94,80,-6), (139,91,14), (112,101,28)]
    uv = box(0,0,1,1)
    def turn(deg):
        c,s = np.cos(np.radians(deg)),np.sin(np.radians(deg))
        return np.array([[c,s],[-s,c]])
    for i,(x,y,angle) in enumerate(thresholds + returns + seats):
        # Match the Café's shift away from the road in Quarter space.
        xy = ((uv - .5) * [44,-44] @ turn(angle) + [x,y]) @ turn(-30) + [10,1]
        rec.patch(np.c_[xy,np.full(4,24.15 + .02*i)],uv,3)


def path(rec):
    # Two distinct runs of painted stones. Reverse the second pair to keep the
    # endpoints and rhythm of the original path without a 72-unit-long card.
    # The source crops are 148 and 138 pixels high. Use the same scale for
    # both, reversing each run around the midpoint without stretching it.
    a,b=148*.905,138*.905
    # Offset the centre join slightly to keep a gap at both angled ends.
    mid=254.5
    for cell,x,start,end,turn in [(5,234,1,1+a,False),(6,271,mid-b,mid,False),
                                  (6,258,mid,mid+b,True),(5,258,512-a,512,True)]:
        xy=box(x-88,start,x+88,end)
        uv=box(0,0,1,1)
        rec.patch(rec.project(xy,512),1-uv if turn else uv,cell)


def build(key):
    rec=Receiver(key)
    if key=='Tailor':
        # Keep the original three top circles, five road fans and four returns.
        from court13 import fan_apron
        def rot(degrees):
            a=np.radians(degrees)
            return np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
        for i,(x,y,width,angle) in enumerate(fan_apron()):
            uv=box(0,0,1,1)
            xy=((uv-.5)*[width,-width]@rot(angle)+[x,y])@rot(15)+[-160,-37]
            rec.patch(np.c_[xy,np.full(4,24.15+.02*i)],uv,3)
    elif key in ('Apothecary','Alchemist'):
        apron(key,rec)
    elif key=='Cafe':
        cafe(rec)
    elif key=='Fashion_House':
        path(rec)
    else:
        bakery(rec)
    return rec.model
