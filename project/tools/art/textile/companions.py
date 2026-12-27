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

from register_paint import CELLS, CROPS, RESAMPLE

# Depth in local map texels and gloss for the painted materials.
PROPERTIES = dict(tile=(2.7,94), ridge=(1.9,100), fan=(1.7,93), stone=(1.65,33),
                  brick=(1.4,39), plaster=(.43,29), sandstone=(1.25,43),
                  timber=(.93,53), wood=(.98,53), board=(1.25,49), fascia=(1.25,45), window=(1.5,50),
                  clay=(.69,73), char=(.6,22), madder=(1.05,36), flax=(.85,43),
                  cloth=(.6,35), weft=(.65,40), yarn=(.63,39), warp=(.67,43),
                  red=(.48,181), dyed=(.58,47))


def byte(v):
    return np.rint(v).clip(0,255).astype("uint8")


def relief(key, patch):
    # Find the painted joints within each material. The distance from the
    # joints controls the crown of the tile or bevel on a block.
    rgb=np.asarray(patch,dtype=float)
    red,green,blue=rgb.transpose(2,0,1)
    if key=="ridge":
        # The dark vertical edges of the painted collars interrupt an
        # otherwise continuous crown. Compare along U so that the painted
        # falloff and dark padding do not hide those joints.
        line=red-nd.gaussian_filter1d(red,6,axis=1)
        joints=nd.gaussian_filter1d(line,2,axis=0)<-11
        lap=np.clip(nd.distance_transform_edt(~joints)/8,0,1)
        crown=np.clip(nd.distance_transform_edt(red>np.percentile(red,44))/54,0,1)
        return .65*lap+.35*crown
    if key in {"tile","fan","stone","sandstone","brick","board","window","fascia","madder"}:
        channel=blue if key in ("tile","fan") else red
        cutoff={"window":85,"fascia":64}.get(key,np.percentile(channel,17))
        joint=channel<cutoff
        width=dict(tile=19,stone=8,brick=5,window=5).get(key,6)
        height=np.minimum(nd.distance_transform_edt(~joint)/width,1)
        return np.sin(height*np.pi/2)
    if key=="red":
        crest=red
        return nd.gaussian_filter((crest>np.percentile(crest,65)).astype(float),3)
    # Isolate short marks within each colour band. Avoid embossing dye changes.
    sigma=dict(timber=(3,1),wood=(3,1),flax=(1,3),warp=(1,3),clay=(3,1)).get(key,2.4)
    signal=(green+red+blue)/3
    detail=signal-nd.gaussian_filter(signal,sigma)
    return nd.gaussian_filter((detail>np.percentile(detail,37)).astype(float),.8)


def window(dest):
    # UV1 covers the middle two thirds of the square painted window.
    # Trace the six new openings in the source, excluding bars and frame.
    x0,y0,x1,y1=CROPS["window"]
    y,x=np.mgrid[y0+(y1-y0)/6:y1-(y1-y0)/6, x0:x1]
    panes=np.zeros(x.shape,bool)
    for left,right in [(1033,1068),(1081,1116),(1129,1163)]:
        for top,bottom in [(416,461),(472,515)]:
            panes|=(x>=left)&(x<right)&(y>=top)&(y<bottom)
    external=nd.distance_transform_edt((x<1006)|(x>1191)|(y<387)|(y>542))
    intensity=nd.gaussian_filter(panes.astype(float),1.25)*169
    intensity+=np.where(external>0,100*np.maximum(0,1-external/60)**1.55,0)
    Image.fromarray(byte(panes*255)).save(dest/"panes.png")
    glow=Image.fromarray(byte(intensity[:,:,None]*[1,.57,.21]))
    e=Image.new("RGB",(512,512))
    e.paste(glow.resize((118,78),RESAMPLE),(5,133))
    e.save(dest/"E.png")


def editable(master, out):
    # Individual lossless islands in an OpenRaster document, including bleed.
    root=ET.Element("image",w="2048",h="2048",name="Textile Workshop",version="0.0.3")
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
    dest=out/"maps"
    master=Image.open(dest/"B_source.png")
    editable(master,out)
    profile=dict(regions={},gloss_pairs=[["red","wood",80],["tile","stone",28]])
    h=Image.new("L",(512,512))
    n=Image.new("RGB",(512,512),(128,128,255))
    g=Image.new("L",(512,512))
    for key,(a,b,u,v) in CELLS.items():
        role={"tile":"roof","wood":"timber","timber":"timber","stone":"masonry","brick":"masonry",
              "window":"joinery","fascia":"joinery","plaster":"quiet","char":"quiet",
              "red":"quiet"}.get(key,"standard")
        profile["regions"][key]=[role,[(a+4)/512,(b+4)/512,(u-4)/512,(v-4)/512]]
        patch=master.crop(tuple(x*4 for x in (a+4,b+4,u-4,v-4)))
        depth,gloss=PROPERTIES[key]
        z=nd.gaussian_filter(relief(key,patch),1.6)
        dy,dx=np.gradient(z*4*depth)
        normal=np.stack([-dx,dy,np.ones_like(dx)],axis=-1)
        normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
        for target,values in [(h,z*255),(g,gloss+(z-.5)*16),(n,(1+normal)*127.5)]:
            img=Image.fromarray(byte(values)).resize((u-a-8,v-b-8),RESAMPLE)
            pad=((4,4),(4,4))+(((0,0),) if values.ndim==3 else ())
            target.paste(Image.fromarray(np.pad(np.asarray(img),pad,"edge")),(a,b))
    for name,img in [("N",n),("H",h),("G",g),("M",Image.new("L",(512,512)))]:
        img.save(dest/(name+".png"))
    ao=np.load(out/"bake/bake.npy")
    ao=ao[tuple(nd.distance_transform_edt(np.isnan(ao),return_distances=False,return_indices=True))]
    Image.fromarray(byte(255*ao)).resize((512,512),RESAMPLE).save(dest/"AO.png")
    window(dest)
    (dest/"regions.json").write_text(json.dumps(profile,indent=2))


if __name__=="__main__":
    build(Path(sys.argv[1]))
