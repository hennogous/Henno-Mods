"""Register existing painted originals, then derive companion maps per island."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur

# Four edge texels inside each allocation. Sources are the approved Tailor
# registration, Workshop lattice variants from 04 and the new ImageGen paint.
cells = dict(tile=(0,0,192,176), ridge=(0,176,192,216), wood=(0,216,192,272),
             plaster=(192,0,320,160), stone=(320,0,432,112),
             lapel=(432,0,512,80), velvet=(432,80,512,160),
             trunk=(320,112,376,160), lid=(376,112,432,160),
             Sun=(192,160,320,200), Shade=(192,200,320,240), brass=(192,240,320,272),
             boards=(320,160,512,220), foliage=(320,220,416,272), slate=(416,220,512,272),
             window=(0,272,128,400), portal=(128,272,256,400),
             wine=(256,272,384,400), silk=(384,272,512,400),
             shelf=(0,400,128,512), pane=(128,400,224,512), mirror=(224,400,272,512),
             render=(272,400,384,512), panel=(384,400,512,512))

def build(out):
    src=out/'Source'
    reg=json.loads((src/'registration.json').read_text())['regions']
    # Retain grain direction and restore correct tile and rail pitch in UV1.
    regions={k:reg[k][1:] for k in ('tile','wood','ridge','plaster','foliage','shelf','boards','brass')}
    regions['ridge'][2]=[150,98,152]
    regions.update({
        'lapel':('Court-Coat',(5,4,621,621),None,1.04),
        'velvet':('Court-Coat',(632,6,1249,624),(29,102,108),1.04),
        'trunk':('Court-Coat',(4,633,622,1249),None,1),
        'lid':('Court-Coat',(632,633,1249,1249),None,1),
        'stone':('Sun',(385,2,510,126),(188,158,121),.74),
        'Sun':('Sun',(132,224,252,256),None,1),
        'Shade':('Shade',(132,224,252,256),None,1),
        'window':('Atelier',(6,6,621,609),None,.91),
        'portal':('Atelier',(632,2,1251,622),None,.94),
        'wine':('Atelier',(4,633,622,1251),(163,43,65),.81),
        'silk':('Atelier',(633,632,1251,1251),(241,222,184),1.1),
        'pane':reg['window'][1:],
        'slate':('Workshop',(333,415,362,450),(114,68,112),.34),
        'mirror':('CSC_Props_Shared_01_B',(132,772,252,892),None,1),
        'render':('Tailor-paint',(640,10,1240,612),(205,174,128),1.18),
        'panel':reg['counter'][1:]})
    maps=out/'maps'
    maps.mkdir(exist_ok=True)
    master=Image.new('RGB',(2048,2048))
    # Reverse the relative values of tile and trim using the existing
    # Tailor Service paint. Preserve all painted joints and relief.
    service=master.copy()
    retint={'tile':(189,107,187),'ridge':(98,70,112),'slate':(87,57,99)}
    tech={k:Image.new(mode,(512,512)) for k,mode in [('N','RGB'),('N_before','RGB'),('G','L'),('M','L'),('H','L')]}
    used=np.zeros((512,512),bool)
    def padded(a,n):
        return Image.fromarray(np.pad(np.array(a),[(n,n),(n,n)]+([(0,0)] if np.ndim(a)==3 else []),mode='edge'))
    manifest={}
    for k,(x,y,r,b) in cells.items():
        assert not used[y:b,x:r].any()
        used[y:b,x:r]=True
        name,crop,tone,contrast=regions[k]
        if k=='mirror':
            # The original fixed fitting's pane (mesh 01_1) has a silver
            # finish and a perfectly flat normal. Copy all four donor maps
            # from that UV island, including the finish in the new gutters.
            textures=Path(__file__).resolve().parents[4]/'Civ Supply Chains'/'Textures'
            for slot in ('B','N','G','M'):
                path=textures/f'CSC_Props_Shared_01_{slot}.dds'
                manifest[path.stem]=hashlib.sha256(path.read_bytes()).hexdigest()
                with Image.open(path) as sheet:
                    donor=sheet.crop(crop)
                donor=donor.getchannel('R') if slot in ('G','M') else donor.convert('RGB')
                if slot=='B':
                    silver=donor.resize(((r-x)*4,(b-y)*4))
                else:
                    tech[slot].paste(donor.resize((r-x,b-y)),(x,y))
            tech['N_before'].paste(tech['N'].crop(cells[k]),(x,y))
            # Keep Pair 10's underpainting during the whole-sheet reduction:
            # the filter also reads this island for three neighbouring gutters.
            # Replace the full pane at both resolutions after reduction.
            under=np.asarray(Image.open(src/'Atelier.png').convert('RGB').crop((101,148,159,270)),float)
            under=(under-under.mean((0,1)))*1.25+[146,193,204]
            patch=Image.fromarray(np.rint(under).clip(0,255).astype('uint8'))
            patch=patch.resize(((r-x-8)*4,(b-y-8)*4),Image.Resampling.LANCZOS)
            for canvas in (master,service):
                canvas.paste(padded(patch,16),(x*4,y*4))
            continue
        path=src/(name+'.png')
        manifest[name]=hashlib.sha256(path.read_bytes()).hexdigest()
        pix=np.array(Image.open(path).convert('RGB').crop(crop),float)
        mean=pix.mean((0,1))
        pix=(pix-mean)*contrast+(tone or mean)
        if k=='window':
            # Reduce cobalt saturation so glass matches the other heroes.
            blue=pix[:,:,2]>pix[:,:,0]*1.3
            pix[blue]=pix[blue]*[.78,.74,.38]+[18,12,10]
        w,h=r-x-8,b-y-8
        patch=Image.fromarray(np.rint(pix).clip(0,255).astype('uint8')).resize((w*4,h*4),Image.Resampling.LANCZOS)
        master.paste(padded(patch,16),(x*4,y*4))
        alt=patch
        if k in retint:
            colour=np.asarray(patch,float)
            colour+=np.array(retint[k])-colour.mean((0,1))
            alt=Image.fromarray(colour.round().clip(0,255).astype('uint8'))
        service.paste(padded(alt,16),(x*4,y*4))
        rgb=np.array(patch.resize((w,h),Image.Resampling.LANCZOS),float)/255
        lr=rgb@[.299,.587,.114]
        # Relief comes only from the registered paint, measured per patch
        # so the eaves cannot borrow highlights from neighbouring masonry.
        strength={'tile':5.2,'ridge':4,'stone':2.8,'plaster':.92,'render':.75,
                  'wood':1.4,'silk':1.35,'wine':1.28}.get(k,2.1)
        height=blur(lr,.55)-.68*blur(lr,3.8)
        dy,dx=np.gradient(height*strength)
        n=np.stack((-dx,dy,np.ones_like(dx)),axis=2)
        n=n/np.linalg.norm(n,axis=2,keepdims=True)
        if k in ('Sun','Shade'):
            n=np.asarray(Image.open(src/'N.png').convert('RGB').crop(crop))/127.5-1
        before=n.copy()
        # Boost slopes in tangent space. Limit only the steepest slopes so
        # grazing light still describes the timber, seams and glass edges.
        gain={'ridge':2.05,'tile':2.95,'stone':1.7,'plaster':4.8,'render':5.4,
              'wood':2.53,'silk':1.9,'wine':2.16,'slate':3.7,'lid':2.15,
              'Sun':1.48,'Shade':1.48,'window':1.48,'portal':1.5}.get(k,1.72)
        slope=n[:,:,:2]/np.maximum(.05,n[:,:,2:])
        length=np.linalg.norm(slope,axis=2,keepdims=True)
        slope*=1+(gain-1)/(1+(length/.85)**2)
        n=np.concatenate((slope,np.ones_like(length)),axis=2)
        n/=np.linalg.norm(n,axis=2,keepdims=True)
        g=np.full_like(lr,{'tile':.48,'slate':.47,'ridge':.54,'brass':.73,'wine':.34,
                          'silk':.38,'wood':.21,'panel':.3}.get(k,.14))
        m=np.full_like(lr,.86 if k=='brass' else 0)
        if k in ('window','pane'):
            g[rgb[:,:,2]>rgb[:,:,0]]=.56
        if k in ('lapel','trunk','velvet'):
            r0,g0,b0=rgb.transpose(2,0,1)
            if k=='velvet':
                # The gilt braid is confined to the painted hem.
                metal=(r0>.55)&(g0>.4)&(b0<.56)&(r0>g0*1.03)&(np.arange(h)[:,None]>.81*h)
            else:
                metal=(r0>(.72 if k=='lapel' else .54))&(g0>.32)&(b0<.51)&(r0>g0*1.18)
            m[metal]=.72 if k=='trunk' else .45
            g[metal]=.64
        if k=='portal':
            # Gold hardware only, excluding the similarly bright stone arch.
            yy,xx=np.mgrid[:h,:w]/np.array([h,w])[:,None,None]
            metal=((xx>.22)&(xx<.74)&(yy>.12)&(yy<.38)|((xx>.41)&(xx<.59)&(yy>.50)&(yy<.77)))&(rgb[:,:,0]>.64)&(rgb[:,:,1]>.32)&(rgb[:,:,2]<.47)
            m[metal]=.75
            g[metal]=.71
        for key,data in [('H',height+.35),('N',.5+.5*n),('N_before',.5+.5*before),('G',g+.12*(lr-lr.mean())),('M',m)]:
            tech[key].paste(padded(np.round(255*data.clip(0,1)).astype('uint8'),4),(x,y))
    assert used.all()
    x,y,r,b=cells['mirror']
    for label,canvas in [('B',master),('B_2',service)]:
        small=canvas.resize((512,512),Image.Resampling.LANCZOS)
        canvas.paste(silver,(x*4,y*4))
        canvas.save(maps/(label+'_source.png'))
        small.paste(silver.resize((r-x,b-y)),(x,y))
        small.save(maps/(label+'.png'))
    for key,im in tech.items():
        im.save(maps/(key+'.png'))
    (maps/'registration.json').write_text(json.dumps(dict(sources=manifest,cells=cells,regions=regions,service=retint),indent=2))

if __name__=='__main__':
    build(Path(sys.argv[1]))
