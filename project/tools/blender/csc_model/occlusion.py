"""Local AO for independent all-quad panel patches. Deterministic UV2 packing for independent panel grids. No repacking of hand-made assets."""

import json
import math

import bpy
import numpy as np


def unwrap(objects, out, size=1024, pad=5):
    patches = []
    for o in objects:
        m = o.data
        if len(m.uv_layers) != 1 or any(len(f.vertices) != 4 for f in m.polygons):
            raise ValueError(f"{o.name}: expected panel quads with UV1 only")
        uv = m.uv_layers[0]
        # Panel grids have one UV1 per vertex. A connected component is one patch.
        par = list(range(len(m.vertices)))

        def root(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i

        for e in m.edges:
            a, b = e.vertices
            par[root(a)] = root(b)
        islands = {}
        for loop in m.loops:
            islands.setdefault(root(loop.vertex_index), []).append(loop.index)
        for indices in islands.values():
            coords = np.array([uv.data[i].uv for i in indices], dtype=float)
            dims = np.ptp(coords, axis=0)
            if min(dims) <= 1e-6:
                raise ValueError(f"{o.name}: zero-area UV1")
            pts = (coords - coords.min(0)) / dims
            # Estimate each patch aspect from its longitudinal UV derivatives.
            deriv = []
            for i in range(0, len(indices), 4):
                p = np.array([m.vertices[m.loops[l].vertex_index].co for l in indices[i : i + 4]])
                a = np.column_stack([pts[i : i + 4], np.ones(4)])
                deriv.append(np.linalg.norm(np.linalg.lstsq(a, p, rcond=None)[0][:2], axis=1))
            w, h = np.mean(deriv, axis=0)
            if w < h:
                pts = np.column_stack((pts[:, 1], 1 - pts[:, 0]))
                w, h = h, w
            patches.append((float(w), float(h), o, indices, pts))
    pack_patches(patches, objects, out, size, pad)


def pack_patches(patches, objects, out, size=1024, pad=5):
    """Pack (width, height, object, loops, unit UVs[, minimum side in pixels])."""
    # Keep authored insertion order for equal extents. Changing this would
    # reshuffle the Stonecutter reference even if no coordinates changed.
    patches.sort(key=lambda t: (-t[1], -t[0]))

    def pack(scale):
        x = y = row = 0
        result = []
        for w, h, o, idx, pts, *limits in patches:
            minimum = max(5, limits[0]) if limits else 5
            w, h = [max(minimum, math.ceil(t * scale)) for t in (w, h)]
            if x + w + 2 * pad > size:
                y += row
                row = x = 0
            if y + h + 2 * pad > size or w + 2 * pad > size:
                return None
            result.append((x + pad, y + pad, w, h))
            row = max(row, h + 2 * pad)
            x += w + 2 * pad
        return result

    texels = next((i / 20 for i in range(120, 1, -1) if pack(i / 20)), None)
    if not texels:
        raise ValueError("AO sheet too small for these patches and padding")
    rects = pack(texels)
    for o in objects:
        m = o.data
        m.uv_layers.new(name="UV2", do_init=False)
        m.uv_layers.new(name="UV3", do_init=False)
    for (x, y, w, h), (_, _, o, idx, pts, *_) in zip(rects, patches):
        for i, (u, v) in zip(idx, pts):
            o.data.uv_layers["UV2"].data[i].uv = ((x + u * w) / size, (y + v * h) / size)
            # No emissive contribution is proposed for this study.
            o.data.uv_layers["UV3"].data[i].uv = (0.01 + u * 0.002, 0.01 + v * 0.002)
    (out / "islands.json").write_text(
        json.dumps(dict(rects=rects, texels_per_unit=texels, dimension=size, pad=pad))
    )
    print("UV2", len(patches), "patches", texels, "pixels/unit", flush=True)


def bake(sc, objects, mat, out, name, *, white_gutters=False, layout=unwrap, seed=None):
    layout(objects, out)
    nt = mat.node_tree

    def uv(label, x, y):
        node = nt.nodes.new("ShaderNodeUVMap")
        node.uv_map = label
        node.location = (x, y)
        return node.outputs[0]

    uv1 = uv("UV1", -900, 0)
    for n in list(nt.nodes):
        if n.type == "TEX_IMAGE":
            nt.links.new(uv1, n.inputs["Vector"])
        if n.type == "NORMAL_MAP":
            n.uv_map = "UV1"
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 6
    sc.cycles.use_denoising = False
    for o in objects:
        o.select_set(True)
        o.data.uv_layers.active_index = 1
        o.data.uv_layers["UV2"].active_render = True
    bpy.context.view_layer.objects.active = objects[0]
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 20
    ao.samples = 12
    ao.only_local = True
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(ao.outputs["AO"], em.inputs["Color"])
    sink = nt.nodes["Material Output"].inputs["Surface"]
    bs = nt.nodes["Principled BSDF"]
    nt.links.new(em.outputs[0], sink)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.location = (-600, 520)
    im = bpy.data.images.new(name + " • local occlusion", 1024, 1024, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    # A packed state atlas is reduced to half size before mip generation.
    # Uncovered texels should contribute neutral AO when distant mips mix islands.
    if seed is not None:
        # Append to unoccupied padded slots without rebaking existing states.
        original = bpy.data.images.load(str(seed), check_existing=False)
        original.colorspace_settings.name = "Non-Color"
        if tuple(original.size) != (1024, 1024):
            raise ValueError("Expected a 1024² state bake")
        im.pixels[:] = original.pixels[:]
    elif white_gutters:
        im.generated_color = (1, 1, 1, 1)
    tex.image = im
    nt.nodes.active = tex
    bpy.ops.object.bake(type="EMIT", margin=4, margin_type="EXTEND",
                        use_clear=not white_gutters and seed is None, uv_layer="UV2")
    im.filepath_raw = str(out / (name + "_A.png"))
    im.file_format = "PNG"
    im.save()
    im.pack()
    nt.nodes.remove(ao)
    nt.nodes.remove(em)
    nt.links.new(bs.outputs[0], sink)
    nt.links.new(uv("UV2", -900, 530), tex.inputs["Vector"])
    blend = nt.nodes.new("ShaderNodeMixRGB")
    blend.location = (-240, 330)
    blend.blend_type = "MULTIPLY"
    blend.inputs[0].default_value = 0.5
    nt.links.new(bs.inputs["Base Color"].links[0].from_socket, blend.inputs[1])
    nt.links.new(tex.outputs[0], blend.inputs[2])
    nt.links.new(blend.outputs[0], bs.inputs["Base Color"])
    for o in objects:
        o.select_set(False)
        o.data.uv_layers.active_index = 0
        o.data.uv_layers["UV1"].active_render = True
