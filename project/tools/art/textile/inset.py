"""Option 05. Production conversion of the two painted Workshop appearances."""
from pathlib import Path
import sys
import json
from copy import deepcopy
import numpy as np
from workshop import A,ROOT,ANGLE,LOOM,RACK,rot,Surface,rail,tenter,drape,CELLS,unwrap,RECT,mesh
from terrace import terrace

ROOT=np.asarray(json.loads(Path(__file__).with_name('profile.json').read_text())['origin'])

# Keep the atlas and light channel identical between the two assemblies.
DYES=["ef8ce6","84389f","983fc3","e5a8fa","d94cbc"]


def cut_windows(s):
    # Shell openings replace the two panels and their plaster, on both sides.
    s.charts=[c for i,c in enumerate(s.charts) if i not in (12,13,23,24,25,26)]
    for west in [False,True]:
        s.pose(-1,0,0,-90) if west else s.pose(0,27.5,0,0)
        x,width,lo,hi,z0,z1,depth=(13.7,16.2,-3,27,43.8,54.6,2.8) if west else (9,18,-1,19,43,55,3.2)
        a,b=x-width/2,x+width/2
        for u,v in [(lo,a),(b,hi)]:
            if v-u>.1:s.box((u+v)/2,0,37,v-u,depth,23,"plaster",sides=(0,2),top=False)
        for z,h in [(37,z0-37),(z1,60-z1)]:
            s.box(x,0,z,width,depth,h,"plaster",sides=(0,2),top=False)
        for u in (a+1,b-1):
            rail(s,(u,0,z0),(u,0,z1),2.1,3.8)
        for z in (z0+.94,z1-.94):
            rail(s,(a,0,z),(b,0,z),3.8,1.9)
        s.pose()


def compact(parts,shell):
    hall,canopy,room,hip,flue,deck,steps=parts[:7]
    # Remove enclosed end grain, duplicated faces along wall joins, caps
    # buried against the lintel and coplanar faces at the floor seam.
    def drop(s,ids):
        s.charts=[c for i,c in enumerate(s.charts) if i not in ids]
    # Keep the covered ridge supports on the exposed construction shell.
    drop(hall,{42,43,48,51,54,57,60,64,70,78,80,93}|(set() if shell else {73,74}))
    if shell:
        cut_windows(room)
    else:
        # Keep the inward-facing lower hall. Only the closed, intact upper
        # room can omit its invisible backs and the ends of the jambs.
        drop(room,{9,11,12,14,19,21,23,31,33,34})
    # Hip undersides and joists retained wherever visible through damage.
    # The upper ceiling closes the room in the occupied state.
    if not shell:
        drop(hip,{1,2,5,7,8,13,14,17,19,20,25,26,29,31,32,37,38,41,43,44,53,54})
        hip.face([(-4,33,64),(39,33,64),(39,-33,64),(-4,-33,64)],"board")
    else:
        # Open the two adjoining roof bays above the entrance. Keep corner
        # timbers, rear hips and knee beams around the broken sections.
        drop(hip,set(range(0,12))|set(range(36,48)))
        for y in (-10,10):
            rail(hip,(-2,y,64),(17.5,y,80),2.5)
        rail(hip,(17.5,-31,64),(17.5,-17,80),2.8)
        # Expose the canopy toward the loom and leave the far bay roofed.
        canopy.charts=[c for c in canopy.charts if not
             (c["key"] in ("tile","board","ridge","fan") and
              (c["xyz"][:,0].mean()<17 or c["xyz"][:,1].mean()<-64))]
        for y in (-58,-43):
            rail(canopy,(-3,y,44),(17.5,y,60),2.45)
    # Continuous planks on the deck. The bottom rail and the floor framing
    # are coincident along the perimeter. Keep the floor and upper handrail.
    drop(deck,{1,12,13,15,17,18,19,20,26,29,32,35})
    drop(steps,{0,1,4,5,31,36})
    for c in steps.charts:
        c["xyz"][:,1]=-c["xyz"][:,1]-13.9
        c["tri"]=c["tri"][:,::-1]
        if c["key"]=="stone" and np.ptp(c["xyz"][:,0])<.001 and np.isclose(np.ptp(c["xyz"][:,2]),4.7):
            c["uv"]=np.array([(0,1),(0,0),(1,0),(1,1)],float)
    if not shell:
        # A single painted face on each side of the folded cloth, with
        # the same free hems and return. Buried lower pole caps are culled.
        poles=parts[7]
        poles.charts=[c for c in poles.charts if not
                      (len(c["xyz"]) in (3,4) and c["xyz"][:,2].max()<38)]
        for idx,s in enumerate(parts[8:11]):
            for j,c in enumerate(s.charts):
                pick=[0,2,3,5,9,11,12,14]
                for k in ("xyz","uv"):c[k]=c[k][pick]
                tri=np.array([t for i in (0,2,4) for t in ((i,i+1,i+2),(i+1,i+3,i+2))])
                c["tri"]=tri[:,::-1] if j%2 else tri
                c["drying"]=((idx*2+j//2+.5)/5,1.07)
        rug=parts[11]
        rug.charts.clear()
        drape(rug,-39.9,6.6,47.65,13,26,"cloth")
    body=Surface(A+("_Shell" if shell else "_Mesh"),local=True)
    for s in parts[:7 if shell else 12]:
        body.charts.extend(s.charts)
    return body


def sail_cart():
    """Open 28 x 19 bed. The saved CSC three-roll stack spans 25.34 x 16.23."""
    cart=Surface(A+"_Cart",local=True)
    # Continuous planks over two long bearers that project as shafts.
    rail(cart,(0,-14,8),(0,14,8),19,1.8,caps=True)
    for x in (-5.85,5.85):
        rail(cart,(x,-13,6.35),(x,29,6.35),1.55,1.6,caps=True)
    rail(cart,(-12.7,0,5),(12.7,0,5),2,2,caps=True)
    for sign in (-1,1):
        x=sign*9
        for y in (-10,10):
            rail(cart,(x,y,8.85),(x,y,11.8),1.15)
        rail(cart,(x,-13.7,12.2),(x,13.7,12.2),1.35,1.55,caps=True)
        # Solid plank wheels with a dark iron tyre and through axle.
        n=10
        a=np.arange(n+1)*2*np.pi/n
        yz=np.stack((np.sin(a),-np.cos(a)),1)
        ring=yz*5+[0,5]
        for offset in (-1,1):
            edge=np.column_stack((np.full(n,sign*10.86+offset),ring[:-1]))
            faces=[(0,i,i+1)[::offset] for i in range(1,n-1)]
            cart.chart(edge,faces,.5+yz[:-1]*[.5,-.5],"board")
        strip=[(x,y,z) for x in (sign*10.86-1,sign*10.86+1) for y,z in ring]
        tri=[t for i in range(n) for t in ((i,i+1,i+n+1),(i+1,i+n+2,i+n+1))]
        cart.chart(strip,tri,[(i/n,j) for j in (0,1) for i in range(n+1)],"char",
                   dim=[n*np.linalg.norm(ring[1]-ring[0]),2])
    return cart


def shell_props():
    stock=Surface("WorkshopStock",local=True)
    debris=Surface("WorkshopBreakage",local=True)
    def beam(s,x,y,u,v,z,d=3.3):
        rail(s,(x,y,z+d/2),(u,v,z+d/2),d,caps=True)
    # Stacked joists on the exposed deck, leaving the stair landing
    # and room doorway free. Two stacks of matching terracotta caps.
    for y in (-22,-17,-12):
        beam(stock,-33,y,-6,y,37.6,4)
    for y in (-19.5,-14.5):
        beam(stock,-31,y,-7,y,41.6,4)
    for x,count in [(-30,3),(-22,2)]:
        for i in range(count):
            stock.box(x,0,37.6+i*2.35,6.6,11,2.35,"ridge")
    # Two snapped rafters and scattered cap tiles below the missing hip.
    beam(debris,-34,-19,-9,-7,37.6,3.8)
    beam(debris,-19,-24,-27,1,41.4,3.1)
    beam(debris,-15,-21,-7,-25,37.6)
    for x,y,a in [(-27,6,31),(-12,-16,48),(-16,1,-17),(-31,-7,33)]:
        debris.pose(x,y,0,a)
        debris.box(0,0,37.6,5.5,4.6,2.6,"ridge")
    debris.pose()
    # Broken low-roof framing under the exposed loom bay.
    beam(debris,-18,-46,-6,-68,0,3.8)
    beam(debris,-21,-67,-13,-57,0,3.1)
    return stock,debris


def build(out):
    parts=terrace([],True,True,True,True)
    shell=compact(deepcopy(parts),True)
    worked=compact(parts,False)
    loom=parts[-1]
    loom.name=A+"_Loom"
    rack=Surface(A+"_Rack",local=True)
    tenter(rack)
    objs={A:worked,A+"_CON+PIL":shell,loom.name:loom,rack.name:rack}
    cart=sail_cart()
    objs[cart.name]=cart
    for group in shell_props():objs[group.name]=group
    charts=[c for s in objs.values() for c in s.charts]
    unwrap(charts,CELLS)
    for c in charts:
        # Narrow deck edges and broken plaster strips are less than one
        # model unit thick. Centre the short axis within its two-texel slot.
        # This leaves extra gutter without stretching the AO bake.
        if c["key"] in ("board","plaster") and min(c["dim"])<=1.01:
            axis=int(c["dim"].argmin())
            if c["size"][0]>c["size"][1]:axis=1-axis
            u=c["ao"][:,axis]
            u[:]=u.mean()+(u-u.mean())*.48
        if "step" in c:c["uv"][:,0]+=(c["step"]%5-2)*.094
        if "cloth_offset" in c:
            # Preserve the complete painted border in the narrower hanging.
            c["uv"][:,0]=.5+(c["uv"][:,0]-.5)*15.2/13
    saved=RECT.copy()
    result=[]
    pivots={}
    try:
        RECT.update(CELLS)
        for name,s in objs.items():
            pivot={loom.name:LOOM,rack.name:RACK}.get(name)
            for c in s.charts:
                if name==cart.name:continue
                if pivot is None:c["xyz"]=ROOT+c["xyz"]@rot(ANGLE).T
                elif name==loom.name:c["xyz"]-=pivot
            if pivot is not None:pivots[name]=[*list(ROOT+rot(ANGLE)@pivot),ANGLE]
            result.append(dict(asset_id=name,kind="model",meshes=[mesh(s)]))
    finally:
        RECT.clear()
        RECT.update(saved)
    print("Worked total",sum(len(m["meshes"][0]["vertices"]) for m in result if m["asset_id"] in (A,loom.name,rack.name)))
    assert sum(len(m["meshes"][0]["vertices"]) for m in result if m["asset_id"] in (A,loom.name,rack.name))<=2200
    (out/"bake").mkdir(exist_ok=True)
    (out/"bake/models.json").write_text(json.dumps(result,allow_nan=False))
    for model in result:
        for v in model["meshes"][0]["vertices"]:
            v[13]-=.5
            v[15]-=.5
    (out/"models.json").write_text(json.dumps(result,allow_nan=False))
    (out/"placements.json").write_text(json.dumps(pivots,indent=2))


if __name__=="__main__":
    build(Path(sys.argv[1]))
