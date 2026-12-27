"""Sacristan handcart and alternate painted cell. Keep one set of UVs across both appearances."""
from pathlib import Path
import sys,shutil,json
from math import pi,cos,sin
import numpy as np
from model import A, Surface, beam
import paint

CART=A+'_Cart'
POS=[-120,-92,0,42]

def cart():
    s=Surface(CART+'_Mesh',local=True)
    # The handles face along the bend. The parcel bed is short enough
    # to leave the wheel rims legible from the gameplay camera.
    for sign in (-1,1):
        y=sign*7.25
        # A continuous bent island around the octagonal felloe. Local U
        # follows the grain around the rim, preserving the open spokes.
        loops=[]
        for r,v in [(3.9,-.73),(5.4,-.73),(5.4,.73),(3.9,.73),(3.9,-.73)]:
            loops.append([(r*cos(i*pi/4),y+v,5.4+r*sin(i*pi/4)) for i in range(9)])
        points=sum(loops,[])
        uv=[(i/8,h) for h in (0,.25,.5,.75,1) for i in range(9)]
        tris=[]
        for j in range(4):
            for i in range(8):
                k=j*9+i
                tris.extend([(k,k+9,k+10),(k,k+10,k+1)])
        s.chart(points,tris,uv,'wood',dim=[30,6])
        for angle in (.25*pi,.75*pi):
            x,z=4.5*cos(angle),4.5*sin(angle)
            beam(s,(-x,y,5.4-z),(x,y,5.4+z),1.05)
    beam(s,(0,-8.65,5.4),(0,8.65,5.4),1.9,'iron',True)
    s.box(0,0,6.15,20,12.1,1.3,'boards')
    for y in (-5.45,5.45):
        beam(s,(-10,y,8.1),(10,y,8.1),1.35)
        s.beam((7.7,y,6.55),(18,y,9.3),1.28,1.28,'wood',axis=(0,0,1),buried_start=True)
    # The two original counter patches are replaced by paintings of the
    # tied orders. The sides sample only the fabric outside the centre knot.
    for x,h,key in [(-4.83,6.5,'folds'),(4.83,4.2,'cream')]:
        rect=[(x+u,v,7.45) for u,v in [(-4.72,-4.75),(4.72,-4.75),(4.72,4.75),(-4.72,4.75)]]
        top=[(x,y,z+h) for x,y,z in rect]
        s.strip(rect,top,key)
        c=s.charts[-1]
        c['uv']=c['uv']*[.92,.17]+[.04,.69]
        s.face(top,key)
    return s

def alternate(out, tones=None):
    service=out/'Service'
    (service/'Source').mkdir(parents=True,exist_ok=True)
    for p in (out/'Source').glob('*.png'):
        shutil.copy2(p,service/'Source')
    for key,tone in (tones or [('tile',(161,112,162)),('ridge',(80,49,98))]):
        rect,src,crop,_,contrast=paint.regions[key]
        paint.region(key,rect,src,crop,tone,contrast)
    for key,crop in [('plum',(5,4,622,619)),('folds',(644,16,1231,607)),('cream',(18,645,609,1230))]:
        paint.region(key,paint.cells[key],'Sacristan',crop)
    paint.build(service)
    from finish import editable
    from PIL import Image
    editable(Image.open(service/'maps/B_source.png'),service)
    shutil.copy2(service/'maps/B.png',out/'maps/B_2.png')

if __name__=='__main__':alternate(Path(sys.argv[1]))
