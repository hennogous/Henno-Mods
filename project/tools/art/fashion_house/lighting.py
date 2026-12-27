"""Mask the painted glass into the Tailors 128px E cell. Read-only shared donor."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import window_calibration as calibration

def mask(out,kind):
    rgb=np.array(Image.open(out/'maps'/'B_source.png'))
    # Both glass paintings have blue-green reflections against warm jambs.
    x,y,w,h=(4,276,120,120) if kind=='pair' else (132,404,88,104)
    r,g,b=rgb[y*4:(y+h)*4,x*4:(x+w)*4].astype(float).transpose(2,0,1)
    return (b>r*1.04)&(g>r*.89)

def build(out):
    spec=json.loads((here/'profile.json').read_text())
    tex=here.parents[3]/'Civ Supply Chains/Textures'
    original=np.asarray(Image.open(tex/'CSC_Quarter_Windows_E.dds').convert('RGB'))
    assert original[128:256,256:384].max()==0
    im=original.copy()
    cell=im[128:256,256:384]
    exposures=[]
    for name,x,y,w,h,gain in [('rear',303,150,28,23,1),('rear',350,150,28,23,1),
                               ('upper',308,191,28,23,1),('lower',340,233,28,23,.32),
                               ('gallery',343,191,16,21,.85),('gallery',359,191,16,21,.85)]:
        pane=mask(out,'gallery' if name=='gallery' else 'pair')
        coverage=np.array(Image.fromarray(pane.astype('float32')).resize((w,h),Image.Resampling.BOX))
        alpha=np.zeros((128,128))
        i,j=y-128-h//2,x-256-w//2
        alpha[i:i+h,j:j+w]=np.clip((coverage-.13)/.69,0,1)
        # Diffuse glow on the surrounding plaster. Cut it back on the
        # wood dividers to retain the crossed frame even at the first mip.
        halo=gaussian_filter(alpha,2.65)*1.12
        inner=halo[i+1:i+h-2,j+2:j+w-2]
        inner*=.22
        light=np.maximum(halo,alpha)
        light=(light[:,:,None]*[203,100,34]*gain).round().astype('uint8')
        cell[:]=np.maximum(cell,light)
        exposures.append((name,calibration.measure(light)))
    shops=calibration.reference(calibration.DEFAULT_PANTRY/'Textures/DIS_COM_Base_E.dds',(512,512),calibration.SHOP_ROWS)
    bakers=calibration.reference(tex/'CSC_Atlas_E_BAKERS.dds',(256,256),calibration.BAKERS_ROWS)
    result,issues=calibration.compare(im,spec,shops)
    report=dict(stage='Standard uncompressed',window=result,exposures=exposures,DIS_COM_Base_E=shops,CSC_Atlas_E_BAKERS=bakers,findings=issues)
    print(result,issues,exposures)
    (out/'CSC_TAILORS_Fashion_House-window-calibration.json').write_text(json.dumps(report,indent=2))
    Image.fromarray(im).save(out/'maps/E.png')
    Image.fromarray(cell).resize((512,512),Image.Resampling.NEAREST).save(out/'Light-detail.png')
    assert not issues

if __name__=='__main__':
    build(Path(sys.argv[1]))
