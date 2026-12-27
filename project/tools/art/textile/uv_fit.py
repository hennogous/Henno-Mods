"""Unwrap painted swatches at physical scale. UV2 gets independent, padded islands."""
import numpy as np
from prepare import layout


def metric(chart):
    """Return coordinates along and across the chosen painting, in model units."""
    xyz,uv,key=chart["xyz"],chart["uv"],chart["key"]
    if (key=="char" and len(xyz)==22) or "dipped" in chart or "drying" in chart:
        return uv*chart["dim"]
    if key=="weft":
        # The strip generator walks over the beam first, then across the loom.
        run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xyz[:4],axis=0),axis=1))]
        return np.array([(u,run[-1]-v) for u in (0,22.3) for v in run])
    if len(xyz)==8 and key=="wood":
        return uv*chart["dim"]
    if len(xyz)==10 and key in ("wood","ridge","dyed"):
        # Lengthwise grain, including mitred end cuts. Preserve the true
        # cross section by measuring perpendicular to the long axis.
        along=xyz[5]-xyz[0]
        along/=np.linalg.norm(along)
        edges=np.diff(xyz[:5],axis=0)
        across=np.r_[0,np.cumsum(np.linalg.norm(np.cross(edges,along),axis=1))]
        return np.column_stack([xyz@along,np.tile(across,2)])
    if key in ("clay","ridge","flax") and len(xyz)>10:
        return uv*chart["dim"]
    if key in ("stone","plaster","sandstone","yarn") and len(xyz)==10:
        return uv*chart["dim"]
    # Flatten planar faces isometrically, preserving the original U axis
    # (including the sloped lining, triangle fans and reversed cloth).
    a,b,c=chart["tri"][0]
    pair=xyz[[b,c]]-xyz[a]
    unit=np.linalg.solve(uv[[b,c]]-uv[a],pair)
    unit[0]/=np.linalg.norm(unit[0])
    unit[1]-=unit[0]*np.dot(unit[0],unit[1])
    unit[1]/=np.linalg.norm(unit[1])
    return xyz@unit.T


def unwrap(charts,cells):
    for c in charts:
        if c["key"]=="ridge" and len(c["xyz"])==10:
            # Put the seam underneath, leaving a continuous crown across
            # the two exposed edges of every cap.
            c["xyz"]=c["xyz"][[3,0,1,2,3,8,5,6,7,8]]
        uv=metric(c)
        c["physical"]=uv-uv.min(0)
        c["dim"]=np.ptp(uv,axis=0)
        c["source_uv"]=c["uv"]
        c["uv"]=c["physical"]/c["dim"]
    layout(charts)
    for c in charts:
        if c["key"]=="wood" and c["dim"][0]>=40:
            c["key"]="timber"
        key=c["key"]
        # The shared allocator chose a padded chart rectangle. Refit the
        # physical UVs into it without equalising the height of curved rings.
        lo,hi=c["ao"].min(0),c["ao"].max(0)
        fit=c["uv"][:,::-1] if c["size"][0]>c["size"][1] else c["uv"]
        c["ao"]=lo+fit*(hi-lo)
        a,b,r,d=cells[key]
        available=np.array([r-a-8,d-b-8])
        span=c["dim"]
        # Map thin faces into a corresponding strip instead of squeezing
        # the entire texture onto narrow joists, edges and footings.
        factor=min(available/span)
        centre=np.array([.5,.5])
        if key=="fascia":
            # Keep both painted rails and a constant diamond pitch, inside
            # and out. Shorter bays lose columns behind the corner posts.
            c["uv"]=centre+(c["physical"]-span/2)*[120/49.25,30/12]/available
            continue
        if "drying" in c:
            # Pick the corresponding strand colour on the painted loom or
            # madder length. Both faces and the bend share one registration.
            centre[0],factor=c["drying"]
        elif key in ("wood","timber"):
            factor=min(factor,4.6)
            # Sample different parts of the lengthwise grain for adjacent
            # timbers. All sides of a single timber keep the same phase.
            p=c["xyz"].mean(axis=0)
            band=(round(p[0]+2*p[1]+p[2])%5)/4
            centre[1]+=(band-.5)*max(0,.96-span[1]*factor/available[1])
        elif key=="ridge":
            if len(c["xyz"])==10:
                factor=2.27
                centre[1]=.5+factor*c["physical"][1,1]/112
                centre[0]+=(c.get("ridge_offset",-span[0]/2)+span[0]/2)*factor/120
            else:
                factor=min(2.4,factor)
                centre[0]=.35
                factor=min(1.7,factor)
        elif key=="tile":
            c["uv"]=c["source_uv"]
            continue
        elif key=="board" and len(c["xyz"])<=4 and np.ptp(c["xyz"][:,2])>4 and span[0]>18:
            # Same unfolded slope on the lining and the roof above it.
            c["uv"]=.5+(c["source_uv"]-.5)*[1,136/248*136/104]
            continue
        elif key in ("stone","plaster"):
            factor=min(1.72,factor)
            if np.ptp(c["xyz"][:,2])>1:
                centre[1]=span[1]*factor/(2*available[1])
        elif key=="brick":
            factor=min(factor,2.25)
        elif key=="sandstone":
            factor=min(factor,3.5)
        elif key=="warp":
            # Use six adjacent lengths of the painted warp, in order.
            centre[0]=(c["band"]+.5)/6
        elif key=="dyed" and not c.get("dipped"):
            factor=min(factor,5)
        elif "cloth_offset" in c:
            # Mirror at the front crease, joining both edges exactly.
            c["uv"]=centre+c["cloth_offset"]*4.35/available
            continue
        c["uv"]=centre+(c["physical"]-span/2)*factor/available

