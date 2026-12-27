"""Derive technical maps only after inspecting the mapped ImageGen base paint."""
from io import BytesIO
from pathlib import Path
import sys
import json
import zipfile
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image
from scipy import ndimage as nd

from paint import cells as CELLS,flower_cell
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'textile'))
from companions import relief,byte,RESAMPLE

def window(dest):
    # Trace the pane boundaries in the painted casement, preserving the
    # centre bars. Spill continues outside its perimeter on the wall.
    e=Image.new("RGB",(512,512))
    for center,w,h in [(148,10,12),(224,16.3,13)]:
        y,x=np.mgrid[-24:24:.125,-24:24:.125]+.0625
        u,v=x/(1.25*w)+.5,y/(1.65*h)+.5
        panes=np.zeros_like(u)
        for i,(l,r) in enumerate([(883,1030),(1058,1206)]):
            for j,(a,b) in enumerate([(52,186),(213,358)]):
                mask=(839+412*u>l)&(839+412*u<r)&(3+412*v>a)&(3+412*v<b)
                panes[mask]=[169,155,177,163][i+2*j]
        d=np.hypot(np.maximum(abs(x)-w*.625,0),np.maximum(abs(y)-h*.825,0))
        light=panes+np.where(d>0,100*np.maximum(0,1-d/8)**1.55,0.)
        glow=Image.fromarray(byte(light[:,:,None]*[1,.57,.21]))
        e.paste(glow.resize((48,48),RESAMPLE),(center-24,168))
    e.save(dest/'E.png')

def editable(master, out):
    # Individual lossless islands in an OpenRaster document, including bleed.
    root=ET.Element("image",w="2048",h="2048",name="Standard Tailor",version="0.0.3")
    stack=ET.SubElement(root,"stack")
    paths=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="2048",height="2048")
    with zipfile.ZipFile(out/"Source/Standard.ora","w") as archive:
        archive.writestr("mimetype","image/openraster")
        def store(path,im):
            data=BytesIO()
            im.save(data,"PNG")
            archive.writestr(path,data.getvalue())
        for name,box in CELLS.items():
            x,y,r,b=[v*4 for v in box]
            path="data/"+name+".png"
            store(path,master.crop((x,y,r,b)).convert("RGBA"))
            ET.SubElement(stack,"layer",name=name,x=str(x),y=str(y),src=path)
            ET.SubElement(paths,"path",id=name,d=f"M{x},{y} H{r} V{b} H{x} Z")
        archive.writestr("stack.xml",ET.tostring(root))
        store("mergedimage.png",master)
        store("Thumbnails/thumbnail.png",master.resize((256,256),RESAMPLE))
    ET.ElementTree(paths).write(out/"Source/Retint.svg")


def build(out):
    if (out/'Source/Foliage_Generated.png').exists():flower_cell()
    dest=out/"maps"
    master=Image.open(dest/"B_source.png")
    editable(master,out)
    profile=dict(regions={},gloss_pairs=[["iron","wood",28],["tile","stone",28]])
    h=Image.new("L",(512,512))
    n=Image.new("RGB",(512,512),(128,128,255))
    g=Image.new("L",(512,512))
    metal=Image.new("L",(512,512))
    for key,(a,b,u,v) in CELLS.items():
        role={"tile":"roof","wood":"timber","timber":"timber","stone":"masonry","brick":"masonry",
              "window":"joinery","fascia":"joinery","plaster":"quiet","char":"quiet",
              "red":"quiet"}.get(key,"standard")
        profile["regions"][key]=[role,[(a+4)/512,(b+4)/512,(u-4)/512,(v-4)/512]]
        patch=master.crop(tuple(x*4 for x in (a+4,b+4,u-4,v-4)))
        depth,gloss={
            'stone':(1.65,33),'tile':(1.65,94),'ridge':(1.85,100),
            'plaster':(.38,29),'window':(1.45,62),'iron':(.58,85),'brass':(.42,136),
            'teal':(.87,39),'sign':(.72,73),'cut':(.58,41),'frame':(1.05,43),
            'door':(1.1,52),'shutter':(1.13,49),'counter':(1.05,52),
            'boards':(.9,47),'beam':(.9,51),'wood':(.88,53),'foliage':(.65,22)
        }.get(key,(.57,39))
        z=nd.gaussian_filter(relief({'boards':'board','beam':'wood'}.get(key,key),patch),1.6)
        if key=='ridge' and (out/'site.json').exists() and 'CSC_TAILORS_Tailor_Kiosk' in json.loads((out/'placements.json').read_text()):
            # Read the four painted collar shadows across the cap. A broad
            # shoulder in the normal survives downsampling at play distance.
            luma=np.asarray(patch,float).mean(axis=2)
            band=nd.gaussian_filter(luma,(13,3))
            hollow=nd.gaussian_filter1d(band,26,axis=1)-band
            z=.18*z+.82*np.clip(1-hollow/34,0,1)
            depth=4.8
        if key=='tile':
            # Narrow laps on flat slates. Leave the broad painted faces flat.
            luma=np.mean(np.asarray(patch,float),axis=2)
            joints=luma<np.percentile(luma,12)
            z=nd.gaussian_filter(np.minimum(nd.distance_transform_edt(~joints)/6,1),1.6)
        dy,dx=np.gradient(z*4*depth)
        normal=np.stack([-dx,dy,np.ones_like(dx)],axis=-1)
        normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
        r,g0,b0=np.asarray(patch,dtype=float).transpose(2,0,1)
        m=np.zeros_like(z)
        if key in ('iron','brass'):m[:]=90
        if key=='sign':m[(r>165)&(g0>90)&(b0<100)]=110
        if key=='cut':m[(abs(r-g0)<28)&(abs(b0-g0)<26)]=120
        if key in ('door','shutter'):m[(abs(r-g0)<16)&(abs(g0-b0)<13)]=62
        for target,values in [(metal,m),(h,z*255),(g,gloss+(z-.5)*16+m*.39),(n,(1+normal)*127.5)]:
            img=Image.fromarray(byte(values)).resize((u-a-8,v-b-8),RESAMPLE)
            pad=((4,4),(4,4))+(((0,0),) if values.ndim==3 else ())
            target.paste(Image.fromarray(np.pad(np.asarray(img),pad,"edge")),(a,b))
    for name,img in [("N",n),("H",h),("G",g),("M",metal)]:
        img.save(dest/(name+".png"))
    ao=np.load(out/"bake/bake.npy")
    ao=ao[tuple(nd.distance_transform_edt(np.isnan(ao),return_distances=False,return_indices=True))]
    Image.fromarray(byte(255*ao)).resize((512,512),RESAMPLE).save(dest/"AO.png")
    window(dest)
    (dest/"regions.json").write_text(json.dumps(profile,indent=2))


if __name__=="__main__":
    build(Path(sys.argv[1]))
