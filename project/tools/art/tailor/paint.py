"""Register intact hand-painted islands for the Standard Tailor's upper-right cell."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
from PIL import Image

# Target boxes include four replicated pixels per edge. Source boxes exclude
# adjacent panels. Keep the two front-facing tool paintings square in the model.
regions = {}
def region(key, box, sheet, source, tone=None, contrast=1.):
    regions[key]=(box,sheet,source,tone,contrast)

P='Tailor-paint'
Q='Workshop'
D='Shop'
region('tile',(0,0,192,176),'Flat-Tiles',(2,2,1252,1176),(95,69,111),1.92)
region('stone',(192,0,352,160),P,(4,4,621,621),(149,128,107))
region('frame',(352,0,512,160),D,(839,839,1251,1251),None,.88)
region('ridge',(0,176,192,216),Q,(318,410,620,458),(134,88,133),.72)
region('wood',(0,216,192,280),P,(8,654,618,1230),(122,74,45),1.14)
region('plaster',(192,160,304,272),P,(640,10,1240,612),(225,202,166),1.28)
region('window',(304,160,400,256),D,(839,3,1251,415),None,.84)
region('counter',(400,160,512,232),D,(840,423,1250,831),(126,74,39),.86)
region('boards',(400,232,512,288),D,(421,840,832,1248),(139,86,49))
region('beam',(304,256,400,288),D,(421,921,833,991),(128,76,45))
region('iron',(192,272,304,304),D,(466,63,652,101),(49,39,39),.47)
region('door',(0,280,80,400),D,(421,4,832,414),(109,65,37),.85)
region('shutter',(80,280,144,400),D,(3,421,414,832),(140,83,44),.88)
region('brass',(144,280,192,320),D,(374,138,382,274),(213,152,66))
region('shelf',(144,320,232,400),D,(3,840,414,1250),None,.86)
region('teal',(232,304,304,400),P,(640,640,1242,1242),(55,141,139))
region('sign',(304,288,400,400),D,(33,3,385,414))
region('cut',(400,288,512,400),D,(421,421,832,832),(59,130,128),.97)
for i,key in enumerate(('plum','green','saffron','linen')):
    x,y=(i%2)*627,(i//2)*627
    region(key,(i*96,400,i*96+96,512),'Garments',(x+5,y+4,x+622,y+619),
           [(118,36,79),(32,118,111),(212,139,41),(232,212,177)][i],.98)
region('folds',(384,400,512,464),D,(211,1033,406,1109),(151,64,69))
region('cream',(384,464,512,512),D,(21,906,200,970))
cells={k:v[0] for k,v in regions.items()}

def flower_cell():
    # Pair 16 uses the former spare beam slot. All structural timber uses wood.
    # Crop the row of ivory and gold flowers in the existing ImageGen painting.
    if 'beam' in cells:
        rect=cells.pop('beam')
        del regions['beam']
        region('foliage',rect,'Foliage_Generated',(5,296,882,548))
        cells['foliage']=rect

def build(out):
    dest=out/'maps'
    dest.mkdir(exist_ok=True)
    master=Image.new('RGB',(2048,2048))
    mask=np.zeros((512,512),bool)
    images={}
    manifest={}
    for key,(box,name,source,tone,contrast) in regions.items():
        path=out/'Source'/(name+'.png')
        if name not in images:
            images[name]=Image.open(path).convert('RGB')
            assert images[name].size==((1774,887) if name=='Foliage_Generated' else (1254,1254))
            manifest[name]=hashlib.sha256(path.read_bytes()).hexdigest()
        a,b,c,d=box
        assert not mask[b:d,a:c].any(),key
        mask[b:d,a:c]=True
        patch=images[name].crop(source)
        rgb=np.asarray(patch,float)
        mean=rgb.mean((0,1))
        if tone is not None or contrast!=1:
            painted=(rgb-mean)*contrast+(tone if tone else mean)
            patch=Image.fromarray(np.rint(painted).clip(0,255).astype('uint8'))
        patch=patch.resize(((c-a-8)*4,(d-b-8)*4),Image.Resampling.LANCZOS)
        pad=np.pad(np.asarray(patch),((16,16),(16,16),(0,0)),mode='edge')
        master.paste(Image.fromarray(pad),(a*4,b*4))
    master.save(dest/'B_source.png')
    master.resize((512,512),Image.Resampling.LANCZOS).save(dest/'B.png')
    (dest/'registration.json').write_text(json.dumps(dict(sources=manifest,regions=regions),indent=2))

if __name__=='__main__':
    build(Path(sys.argv[1]))
