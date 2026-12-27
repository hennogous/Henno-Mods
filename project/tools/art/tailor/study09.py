"""Tailor studies 09 to 12. Use --street-ridge for 10, --align-wings for 11,
--front-gable for 12A or --shaped for 12B.
"""
from pathlib import Path
import json
import sys
import numpy as np
from model import A, Surface, beam, wall, roof, shop, shirt, mesh, register, layout, RECT, cells, rot

LEFT, RIGHT = -31, 18
CX = (LEFT + RIGHT) / 2
DEPTH = 44 * 43 * 1.25 / (RIGHT - LEFT)
FRONT = -18
BACK = FRONT + DEPTH


def casement(s, width, height, centre, depth, sill, angle, narrow=False):
    """Reuse the painted casement and its matching emission, including the centre bar."""
    x,y=centre
    s.pose(x,y,0,angle)
    s.panel(0,depth,sill,width,height,'window')
    c=s.charts[-1]
    if narrow:
        c['uv'][:,0]*=.50
    c['room_uv']=(c['uv']-.5)*[16.3*1.25,13*1.65]+[224,192]
    s.pose()


def bay(s,x,y,angle,z):
    # Three glazed faces, two independent corbels and a weathered timber hood.
    s.pose(x,y,0,angle)
    for i in [-1,1]:
        beam(s,(8*i,0,z-6),(8*i,-6,z-.1),1.6,'wood',True)
        beam(s,(9.1*i,-7,z),(9.1*i,-7,z+14),1.4)
        beam(s,(9.1*i,-.45,z),(9.1*i,-.45,z+14),1.25)
    for h in [z-.85,z+14.2]:
        s.box(0,-3.6,h,21,8.9,1.3,'wood')
        s.face([(-10.5,-8.05,h),(-10.5,.85,h),(10.5,.85,h),(10.5,-8.05,h)],'boards')
    # A shallow tiled drip cap under the main eaves.
    pts=[(-11,-9,z+15),(11,-9,z+15),(11,.3,z+18),(-11,.3,z+18)]
    s.face(pts,'tile',uv=[(.04,.26),(.44,.26),(.44,.025),(.04,.025)])
    beam(s,pts[0],pts[1],1.3,'wood',True)
    for a,b in [(0,3),(1,2)]:
        beam(s,pts[a],pts[b],1.25)
    sides=[s.point((9.12*i,-3.8,0)) for i in (-1,1)]
    casement(s,17.4,14,(x,y),-7.02,z+.3,angle)
    for pt,side in zip(sides,(-1,1)):
        casement(s,6.6,14,pt[:2],0,z+.3,angle+90*side,True)


def gable(s, half, detailed):
    s.face([(-half,0,66),(half,0,66),(0,0,89)],'plaster',uv=[(0,1),(1,1),(.5,0)])
    beam(s,(-half,-.35,66),(half,-.35,66),2.2)
    beam(s,(0,-.4,66),(0,-.4,88.8),2.2)
    for i in (-1,1):
        beam(s,(half*i,-.45,66),(0,-.45,89),2.05)
        if detailed:
            beam(s,(11*i,-.32,66),(11*i,-.32,66+23*(1-11/half)-.47),1.5)


def home(s, street_ridge, shaped=False):
    if shaped:
        import study12 as profile
    # Ground floor entry sits directly below the large projecting front window.
    s.box(CX,(BACK+FRONT)/2,-30,49,DEPTH,30,'stone',top=False)
    for i in (0,1):
        for j in (0,1):
            s.box(CX+(i-.5)*24.5,(BACK+FRONT)/2+(j-.5)*DEPTH/2,0,24.5,DEPTH/2,37,
                  'stone',sides=(0 if j==0 else 2,1 if i else 3),top=False)
    if shaped:
        profile.door(s,CX,FRONT)
    else:
        s.panel(CX,FRONT-.2,1,16.3,25.9,'door')
        for x in (CX-8.8,CX+8.8):
            beam(s,(x,FRONT-.45,-.5),(x,FRONT-.45,27),1.8)
        beam(s,(CX-11,FRONT-.6,27.2),(CX+11,FRONT-.6,27.2),2.6,'wood',True)
    s.box(CX,FRONT-1.6,-7,19,4,8,'stone',sides=(0,1,3))
    # Keep the window lintel, floor break and braces fixed in either study.
    for y,angle in [(FRONT,0),(BACK,180)]:
        s.pose(CX,y,0,angle)
        s.panel(0,0,37,49,29,'plaster' if not angle else 'frame')
        if shaped:
            profile.end_frame(s,not angle)
        elif not street_ridge:
            gable(s,24.5,not angle)
        for i in (-1,1):
            if not angle:
                if shaped:
                    profile.post(s,24*i,-.55,37,66.5)
                else:
                    beam(s,(24*i,-.48,37),(24*i,-.48,66.1),2.4)
                beam(s,(13*i,-.45,37),(13*i,-.45,66),1.85)
                beam(s,(24*i,-.42,39),(13*i,-.42,53),1.85)
        if not angle:
            beam(s,(-25,-.6,37),(25,-.6,37),2.6,'wood',True)
    for i,angle in [(-1,-90),(1,90)]:
        s.pose(CX+24.5*i,(BACK+FRONT)/2,0,angle)
        s.panel(0,0,37,DEPTH,29,'frame')
        if street_ridge:
            gable(s,DEPTH/2,i==-1)
    s.pose()
    start=len(s.charts)
    bay(s,CX,FRONT,0,48)
    for chart in s.charts[start:]:
        chart['front_bay']=True
    bay(s,LEFT,6,-90,48.5)
    if shaped:
        profile.house_roof(s,CX,(BACK+FRONT)/2,DEPTH/2)
        return
    # Refit the eaves to the slightly rectangular plan after the quarter turn.
    s.pose(CX,(BACK+FRONT)/2,0,0 if street_ridge else -90)
    half=DEPTH/2 if street_ridge else 24.5
    length=(24.5 if street_ridge else DEPTH/2)+3.1
    for side in (-1,1):
        edge=(half+3)*side
        low=89-(half+3)*23/half
        pts=[(-length,0,89),(length,0,89),(length,edge,low),(-length,edge,low)]
        tex=[(0,0),(1,0),(1,.805),(0,.805)]
        if side<0:pts.reverse();tex.reverse()
        top=[(x,y,z+1.4) for x,y,z in pts]
        s.face(top,'tile',uv=tex)
        s.face(pts[::-1],'boards')
        for n in range(4):
            k=(n+1)%4
            if pts[n][1] or pts[k][1]:s.face([pts[n],pts[k],top[k],top[n]],'beam')
        beam(s,(-length,edge,low),(length,edge,low),1.75,'wood',True)
    beam(s,(-length-.45,0,90),(length+.45,0,90),3,'ridge',True)
    s.pose()
    for z,h in ((-30,65),(35,35),(70,23)):
        s.box(7,19,z,8,8,h,'stone',top=False)
    s.box(7,19,92.9,10.4,10.4,2.4,'stone')
    s.face([(4,16,95.38),(10,16,95.38),(10,22,95.38),(4,22,95.38)],'iron')


def stores(s, wing=None):
    # A real opening. Shelves sit close to the shutters to keep the folded stock
    # visible from the high camera. A return, floor and lid enclose the recess.
    s.box(-45,7,-30,28,38,30,'stone',top=False)
    s.box(-45,7,0,28,38,34,'stone',sides=(2,3),top=False)
    for a,b,lo,hi in [(-59,-54,0,34),(-36,-31,0,34),(-54,-36,0,8),(-54,-36,27,34)]:
        wall(s,a,b,-12,lo,hi,'stone')
    for x in (-54,-36):
        s.box(x,-8.9,8,.95,6.4,19,'wood',sides=(1,3),top=False)
    for z in (7.4,26.8):
        s.box(-45,-9.6,z,21,8.7,1.6,'wood')
        s.face([(-55.5,-13.95,z),(-55.5,-5.25,z),(-34.5,-5.25,z),(-34.5,-13.95,z)],'wood')
    s.panel(-45,-6,8.2,18.5,19,'shelf')
    for x,angle,i in [(-54,24,-1),(-36,-48,1)]:
        s.pose(x,-12.52,0,angle)
        s.box(i*4,0,9,8,1.25,17.5,'wood')
        s.panel(i*4,-.66,9,8,17.5,'shutter')
    s.pose()
    # Folded stock is cut from the shelf painting so Service orders only appear
    # at the counter and on the cart. Wrap the folds onto the exposed ends.
    for x,y,w,h,uv in [(-49.35,-10.65,7.4,4.4,(.11,.18,.47,.42)),(-40.8,-10,7.15,3.8,(.56,.54,.91,.79))]:
        start=len(s.charts)
        s.box(x,y,9,w,5.25,h,'shelf',sides=(0,1,3))
        u,v,r,b=uv
        for c in s.charts[start:]:
            c['uv']=c['uv']*[r-u,b-v]+[u,v]
    if wing:
        wing(s,False)
        return
    s.face([(-59,26,34),(-59,-12,34),(-59,7,45)],'stone',uv=[(0,1),(1,1),(.5,0)])
    start=len(s.charts)
    roof(s,-59,-31,7,19,34,45,False)
    for c in s.charts[start:]:
        c['xyz'][c['xyz'][:,0]<-59.1,0]-=1.6
    for end in (-14.1,28.1):
        beam(s,(-60.7,7,45.55),(-60.7,end,33.3),1.7,'wood',True)
    beam(s,(-59,-14,33),(-31,-14,33),1.65,'wood',True)


def surface(street_ridge=False, align_wings=False, front_gable=False, shaped=False, wing=None, plastered=False):
    name='Tailor 10 - street ridge' if street_ridge else 'Tailor 09 - gabled house and stores'
    if align_wings:
        name='Tailor 11 - forward shop'
        street_ridge=True
    if front_gable or shaped:
        street_ridge=False
        align_wings=True
        name='Tailor 12B - shaped gable' if shaped else 'Tailor 12A - front gable'
    s=Surface(name,local=True)
    home(s,street_ridge,shaped)
    # Measure at the wall faces. Keep the overhangs, stock and fittings with
    # their wing. Pass the same shift to the separate yard attachments.
    storage_shift=BACK-26 if align_wings else 0
    shop_shift=FRONT+3 if align_wings else 0
    first=len(s.charts)
    stores(s,wing)
    for c in s.charts[first:]:
        c['xyz'][:,1]+=storage_shift
    first=len(s.charts)
    shop(s,False,plastered=plastered)
    if shaped:
        from study12 import shop_bearings
        shop_bearings(s,first)
    # Swing just the hex about its hanger so the blades remain readable.
    hinge=np.array([51.5,-13,20.8])
    for c in s.charts[first:]:
        if c['key'] in ('sign','brass'):
            c['xyz']=(c['xyz']-hinge)@rot(-37).T+hinge
    if wing:
        wing(s,True)
    else:
        roof(s,17,53,17,17,32,44,False)
    if plastered:
        # Hang the sample over the counter, clear of the entrance.
        beam(s,(32,1.5,30.5),(32,-4.1,29.9),1.05,'wood',True)
        shirt(s,32,-4.1,15.4,'plum',-10)
    else:
        beam(s,(24.8,1.5,29.8),(24.8,-2,28.1),1.05,'wood',True)
        shirt(s,24.8,-2,13.55,'plum',-10)
    shirt(s,51.8,24,13.55,'green',75)
    for c in s.charts[first:]:
        c['xyz'][:,0]+=1
        c['xyz'][:,1]+=shop_shift
    # The saffron piece moves from the lost rail to a peg outside the fitting room.
    beam(s,(10,-18,31),(10,-22,31),1.22,'wood',True)
    shirt(s,10,-21.65,16.45,'saffron',-7)
    return s,storage_shift,shop_shift


def build(dest, street_ridge=False, align_wings=False, front_gable=False, shaped=False):
    s,storage_shift,shop_shift=surface(street_ridge,align_wings,front_gable,shaped)
    layout(s.charts)
    RECT.update(cells)
    for c in s.charts:
        register(c)
    raw=mesh(s)
    raw['storage_shift']=storage_shift
    raw['shop_shift']=shop_shift
    assert np.isfinite(raw['vertices']).all()
    for v in raw['vertices']:
        v[12]+=.5;v[13]-=.5;v[14]+=.5;v[15]-=.5
    (dest/'study.json').write_text(json.dumps(raw))
    print(len(raw['vertices']), 'house vertices. Floor area',49*DEPTH, 'previous',44*43)


if __name__=='__main__':
    build(Path(sys.argv[1]), '--street-ridge' in sys.argv, '--align-wings' in sys.argv,
          '--front-gable' in sys.argv, '--shaped' in sys.argv)
