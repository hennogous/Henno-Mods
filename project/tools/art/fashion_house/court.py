"""Paired fittings and the Service coach load. All dimensions in native units."""
from math import cos, sin, pi
import numpy as np


def outfit(s):
    # A low plinth and turned support leave daylight below the cutaway coat.
    s.turn(0,0,[(-1.5,4.7),(1.6,4.4),(2.3,.96),(17.2,.87)],'wood',4,False)

    # The tailored front shares its edge positions with the plain back.
    # The shoulders are wider than the waist and the lapels meet at centre.
    profile=[(16,4.3,2.4),(24.8,6.1,3.55),(27.2,3.0,2.4)]
    rings=[[(x*w,y*d,z) for x,y in [(-1,0),(-.74,-.86),(0,-1),(.74,-.86),(1,0),(.72,.86),(-.72,.86)]]
           for z,w,d in profile]
    def cloth(rows,key,u,v):
        pts=[]
        uv=[]
        faces=[]
        width=len(u)
        for j,row in enumerate(rows):
            for i,p in enumerate(row):
                end=len(pts)
                pts.append(p)
                uv.append((u[i],v[j]))
                if i*j:
                    faces.extend([(end-width-1,end-width,end),(end-width-1,end,end-1)])
        s.chart(pts,faces,uv,key,dim=[13,12])
    cloth([row[:5] for row in rings],'lapel',[0,.12,.5,.88,1],[1,.24,0])
    cloth([row[4:]+row[:1] for row in rings],'velvet',[0,.27,.73,1],[.8,.29,.02])
    s.face(rings[-1],'velvet',uv=[(.5+x/6,.39-y/7) for x,y,z in rings[-1]])
    s.turn(0,0,[(27.1,2.3),(28.8,2.35)],'silk',4)
    s.turn(0,0,[(28.6,1.52),(31.1,.94)],'brass',4)
    # Flared coat tails and hanging sleeves each use the painted gold hem.
    for sign in (-1,1):
        sleeve=[[(sign*x+r*cos(i*2*pi/5),y+r*sin(i*2*pi/5),z) for i in range(5)]
                for z,x,y,r in [(12.7,7,-1.7,1.71),(25.4,5.25,.04,2.36)]]
        s.sweep(sleeve,'velvet',True)
        s.face(sleeve[0][::-1],'brass',uv=[(.5+.47*cos(i*2*pi/5),.5+.47*sin(i*2*pi/5)) for i in range(5)])
    # Cutaway, with a higher split in front and longer tails behind.
    rows=[]
    for w,d,z,spread in [(5.48,3.54,8.35,.46),(4.5,2.78,16.3,.01)]:
        row=[]
        for i in range(9):
            a=-pi/2+spread+i*(2*pi-2*spread)/8
            row.append((w*cos(a),d*sin(a),z-(2.84*sin(a) if z<10 else 0)))
        rows.append(row)
    cloth(rows,'velvet',[i/8 for i in range(9)],[1,.02])
    s.panel(0,-2.16,10.7,4.7,5.63,'velvet')


def wardrobe(s):
    # Local coordinates belong to the existing right-hand coach, including
    # its scale. The broad skid seats into the camber above the door.
    deck=[(-6.3,-3.6),(4.3,-3.6),(4.3,3.6),(-6.3,3.6)]
    s.strip([(x,y,16.76) for x,y in deck],[(x,y,17.8) for x,y in deck],'wood')
    s.face([(x,y,17.8) for x,y in deck],'boards')
    s.face([(x,y,16.76) for x,y in deck[::-1]],'wood')
    s.box(-1,0,17.79,9.52,6.65,4.58,'trunk',top=False)
    # The lid top carries the straps. Bind its thin rim to the trunk.
    s.box(-1,0,22.26,9.67,6.8,.72,'lid')
    # A bordered length of the client's fabric peeks out from the lid.
    s.pose(0,0,0,180)
    s.panel(.55,-3.38,18.34,6.1,4.0,'silk')
    s.panel(1.76,-3.398,18.05,1.58,4.3,'wine')
    # The upper edge meets the closed lid.


def coach_sites(root):
    import json
    job=json.loads((root/'bases.json').read_text())
    source=job['assets'][job['roots']['CSC_TAILORS_Fashion_House_2']]
    saved=[p for p in source['attachments'] if 'Fashion_Coach' in p['asset']]
    assert len(saved)==2
    left,right=sorted(saved,key=lambda p:p['position'][0])
    # Keep both AE originals on disk. Only this review moves the obstructing
    # carriage and its cargo together to the adjacent road.
    return left,dict(right,position=[19.5,-3.3,0],rotation=[0,0,np.deg2rad(152)])
