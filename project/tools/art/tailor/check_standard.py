"""Stage the Standard DDS only, preserving neighbours at every separable mip."""
import sys,json
from pathlib import Path
import numpy as np
from PIL import Image
from native import ex
import window_calibration
from shutil import copy2
from audit_hero import inside, falloff_issues, spill_issues, Surface, architecture_issues, roof_issues, state_ao_issues, texture_check

MOD=Path("Civ Supply Chains").resolve()
A="CSC_TAILORS_Tailor"

def patch(out, key, src, dest):
    # All donors use the 128-byte legacy DDS header with R8 or RGBA8 surfaces.
    donor=MOD/"Textures"/(src+".dds")
    raw=bytearray(donor.read_bytes())
    original=bytes(raw)
    channels=raw[88]//8
    width=512 if key=="E" else 1024
    assert raw[:4]==b"DDS " and raw[84:88]==bytes(4) and channels in (1,4)
    img=Image.open(out/"maps"/(key+".png"))
    if key=="E":
        img=img.crop((128,128,256,256))
        # A first promotion requires an unused cell. Rebuilds can update
        # the same slot once the named Tailor material owns that binding.
        occupied=np.frombuffer(original,dtype="uint8",count=512*512*4,offset=128).reshape(512,512,4)[128:256,128:256,:3].any()
        if occupied:
            mat=MOD/'Materials'/(A+'_Paint.mtl')
            assert mat.is_file() and src in mat.read_text(encoding="utf-8-sig")
    level=width
    offset=128
    previous=None
    while level:
        size=level*level*channels
        region=np.frombuffer(raw,"uint8",size,offset).reshape(level,level,channels)
        old=np.frombuffer(original,"uint8",size,offset).reshape(region.shape)
        extent=level//(4 if key=="E" else 2)
        if extent:
            y=extent if key=="E" else 0
            sl=np.s_[y:y+extent,extent:2*extent]
            new=img.resize((extent,extent),Image.Resampling.LANCZOS)
            region[sl]=np.array(new.convert("RGBA" if channels==4 else "L")).reshape(extent,extent,channels)
            mask=np.ones((level,level),bool)
            mask[sl]=False
            assert np.array_equal(old[mask],region[mask])
        else:
            region[:]=np.rint(previous.reshape(level,2,level,2,channels).mean((1,3)))
        offset+=size
        previous=region
        level//=2
    assert offset==len(raw)
    (out/"Textures"/(dest+".dds")).write_bytes(raw)
    descriptor=ex.read_xml(MOD/"Textures"/(src+".tex"))
    for t in descriptor.iter():
        if "text" in t.attrib:
            t.set("text",t.get("text").replace(src,dest))
    ex.set_text(descriptor,"m_SourceFilePath",dest+".dds")
    ex.write_xml(out/"Textures"/(dest+".tex"),descriptor)



def main(out):
    data=json.loads((out/'native.json').read_text())
    spec=json.loads(Path(__file__).with_name('profile.json').read_text())
    if (out/'site.json').exists():
        probes='probes15.json' if A+'_Kiosk' in data else 'probes13.json'
        if json.loads((out/'site.json').read_text()).get('canted_bay'):probes='probes16.json'
        spec.update(json.loads(Path(__file__).with_name(probes).read_text()))
    profile=json.loads((out/'maps/regions.json').read_text())
    (out/'Textures').mkdir(exist_ok=True)
    structure={k:data[k] for k in (A,A+'_CON+PIL')}
    standing,shell=[Surface(m,spec) for m in structure.values()]
    issues=list(architecture_issues(standing,shell,spec))
    issues.extend(roof_issues(standing,shell,spec))
    report=[]
    for slot in ('B','G','M','N','E','AO'):
        name='CSC_Quarter_Windows_E' if slot=='E' else 'CSC_Atlas_'+('AO2' if slot=='AO' else slot)+'_TAILORS'
        patch(out,slot,name,name)
        dds=out/'Textures'/(name+'.dds')
        image=Image.open(dds)
        if slot=='E':
            lit=inside(standing.uv3,spec['light_rect'])
            glass=inside(standing.uv,spec['window_paint_rects'][0])
            assert lit[glass].all() and not inside(shell.uv3,spec['light_rect']).any()
            issues.extend(spill_issues(standing,spec['spill_probes'],lit&~glass))
            issues.extend(falloff_issues(np.array(image.convert('RGB')),spec['spill_probes']))
        if slot=='AO':
            issues.extend(state_ao_issues(structure,np.asarray(image.getchannel('R')),spec['atlas_rect']))
        if slot in ('B','G','N'):
            for path,rect in [(out/'maps'/(slot+'.png'),(0,0,1,1)),(dds,spec['atlas_rect'])]:
                result=texture_check.audit(path,slot,profile,rect)
                report.append(result)
                issues.extend(result['findings'])
    # Keep the calibration control out of the publishable texture set.
    control=out/'controls'
    (control/'Textures').mkdir(parents=True,exist_ok=True)
    for src in [MOD/'Textures/CSC_Atlas_E_BAKERS.dds',out/'Textures/CSC_Quarter_Windows_E.dds']:
        copy2(src,control/'Textures'/src.name)
    issues.extend(window_calibration.audit(control,None,A,spec,out))
    (out/'native-review.json').write_text(json.dumps(dict(issues=issues,textures=report),indent=2))
    print(len(issues),'findings',*issues,sep='\n')
    if issues:raise SystemExit(1)

if __name__=='__main__':main(Path(sys.argv[1]))

