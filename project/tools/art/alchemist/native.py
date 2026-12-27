"""Generate initial native assemblies. Never overwrite later AE placement changes."""

import sys
import json
from copy import deepcopy
from pathlib import Path
from math import radians
import paving as cobbles
from scaffold import TOWER_FRAME, TOWER_SCALE, staging
from building import BENCH_CENTRE, BENCH_YAW, CHIMNEY
from surfaces import A, PAINT, rot, world

tools = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(tools / "art"),
    str(tools / "blender/scene_export"),
    str(tools / "blender"),
    str(tools / "art/apothecaries_delivery"),
]
import export_scene as ex  # noqa: E402
from models import convert  # noqa: E402

m = Path("Civ Supply Chains")
old = "CSC_APOTHECARIES_Apothecary"
shell = A + "_CON+PIL"
bench = A + "_Bench"
cart = A + "_Pharmacologist"
wear = A + "_Apron"
worked = ["Worked", "Unworked"]


def read(name):
    return ex.read_xml(m / "Assets" / (name + ".ast"))


def save(root, name):
    ex.set_text(root, "m_Name", name)
    path = m / "Assets" / (name + ".ast")
    if path.exists():
        raise FileExistsError(path)
    ex.write_xml(path, root)


def point(donor, name, owner, pos, yaw=0, scale=1, asset=None):
    e = deepcopy(donor)
    for k, v in zip("xyz", pos):
        e.find("m_position/" + k).text = f"{v / 10:.8f}"
    e.find("m_orientation/z").text = f"{-radians(yaw):.8f}"
    e.find("m_scale").text = str(scale)
    for key in ("m_ModelInstanceName", "m_BoneName"):
        ex.set_text(e, key, owner)
    ex.set_text(e, "m_Name", name)
    if asset:
        for t in e.iter("m_EntryName"):
            t.set("text", asset)
    return e


def scaffolds(donor):
    # Firaxis owns the ladder, scaffold materials and Construction-only
    # state. Place both frames on grade, with their long sides along the walls.
    for face, anchor, scale in (
        ("Wing", (-86, -14, 0), 0.76),
        ("Tower", TOWER_FRAME, TOWER_SCALE),
    ):
        p = point(
            donor,
            "Scaffold_" + face,
            A,
            world(anchor),
            -29,
            scale,
            "PROP_Scaffold_A",
        )
        for field, value in [
            ("m_XLPPath", "tilebases.xlp"),
            ("m_BLPPackage", "landmarks/tilebases"),
        ]:
            p.find(".//" + field).set("text", value)
        yield p


def paving():
    verts = []
    for px, py in cobbles.OUTLINE:
        u, v = cobbles.uv(px, py)
        x, y, _ = world([px, py, 0])
        verts.append(
            [x, y, 24.15, 0, 0, 1, *rot(-29)[:, 0], *rot(-29)[:, 1], *([u, v] * 3)]
        )
    return dict(
        asset_id=wear,
        kind="decal",
        meshes=[
            dict(
                name="Apron",
                materials=[dict(name="Surface")],
                vertices=verts,
                triangles=[[0, i, i + 1, 0] for i in range(1, len(verts) - 1)],
            )
        ],
    )


def assembly(models):
    root = read(old)
    refs = list(root.find(ex.POINTS))
    for prop in (bench, cart):
        r = read(old + "_Bench")
        r.find(ex.POINTS).clear()
        if prop == bench:
            r.find(ex.POINTS).append(
                point(refs[3], "Debris_Bench", prop, [0, 0, 0], 0, 0.42)
            )
        r.find(ex.MODELS).clear()
        r.find(ex.MODELS).append(
            ex.model_instance(models[prop], {"Surface": PAINT}, worked)
        )
        save(r, prop)
    for suffix in ("", "_2"):
        mat = PAINT + suffix
        donor = m / "Materials" / (old + "_Paint" + suffix + ".mtl")
        material = ex.read_xml(donor)
        ex.set_text(material, "m_Name", mat)
        opacity = next(
            e
            for e in material.find("m_CookParams/m_Values")
            if ex.txt(e, "m_ParamName") == "Opacity"
        )
        ex.set_text(opacity, "m_ObjectName", "CSC_APOTHECARIES_O")
        ex.write_xml(donor.with_name(mat + ".mtl"), material)
        r = deepcopy(root)
        for fx in r.iter("m_FXName"):
            if fx.get("text") == "FXm_Chimney_Smoke_Sml_01":
                fx.set("text", "FireFX_Chimney_Smoke_Dark")
        pts = r.find(ex.POINTS)
        pts.clear()
        pts.append(point(refs[0], "CSC_Chimney", A, world(CHIMNEY)))
        pts.append(point(refs[2], "newAttachmentPoint_1", shell, world([58, 1, 97])))
        for name, x, y, scale, yaw in [
            ("FrontRoof", -42, -86, 1.01, 154),
            ("TowerRoof", 65, -38, 0.98, -50),
            ("Still", 16, -86, 0.66, 9),
        ]:
            pts.append(
                point(refs[3], "Debris_" + name, shell, world([x, y, 0]), yaw, scale)
            )
        pts.append(
            point(
                refs[7],
                "CSC_Attach_" + bench,
                A,
                world(BENCH_CENTRE) - rot(BENCH_YAW) @ [4, 0, 0],
                BENCH_YAW,
                1,
                bench,
            )
        )
        if suffix:
            pts.append(
                point(refs[7], "CSC_Attach_" + cart, A, [159, -14, 0], 10, 1, cart)
            )
        pts.extend(scaffolds(refs[7]))
        model = r.find(ex.MODELS)
        model.clear()
        model.append(ex.model_instance(models[A], {"Surface": mat}, worked))
        model.append(
            ex.model_instance(models[wear], {"Surface": cobbles.MATERIAL}, ex.STATES)
        )
        models[shell]["meshes"][0]["materials"][0]["state_parameters"] = {
            "Pillaged": {"BurnMaterial": "DefaultBurnMaterial"}
        }
        model.append(
            ex.model_instance(
                models[shell],
                {"Surface": mat, ("Scaffolding", "Surface"): "Pillage_Construction_01"},
                {
                    A + "_Shell": ["Construction", "Pillaged"],
                    "Scaffolding": ["Construction"],
                },
            )
        )
        save(r, A + suffix)


def bases():
    stem = "CSC_APOTHECARIES_Classical_Base_0"
    third = read(stem + "3").find(ex.POINTS)
    # Keep the approved Quarter paving when reseeding either late layout.
    # The complete building set adds the caduceus even without active Services.
    full = read(stem + "5")
    court = next(e for e in full.find(ex.MODELS)
                 if ex.txt(e, "m_GeoName") == "CSC_APOTHECARIES_Caduceus_Court")
    for n in (4, 5):
        root = read(stem + str(n - 2))
        donor = read("CSC_BAKERS_Classical_Base_0" + str(n))
        models = root.find(ex.MODELS)
        models[:] = [
            models[0],
            next(
                e
                for e in donor.find(ex.MODELS)
                if ex.txt(e, "m_GeoName") == f"CSC_ALL_Classical_Base_0{n}_Road_Decals"
            ),
        ]
        models.append(deepcopy(court))
        pts = root.find(ex.POINTS)
        drop = (
            {
                8,
                33,
                34,
                35,
                36,
                37,
                38,
                39,
                41,
                55,
                61,
                71,
                72,
                73,
                1,
                10,
                11,
                12,
                14,
                15,
                16,
                18,
                19,
                26,
                65,
                69,
            }
            if n == 4
            else {7, 11, 12, 13, 14, 15, 16, 17, 19, 34, 36, 37, 38, 58}
        )
        water = "CSC_ALL_Fountain" if n == 4 else "CSC_APOTHECARIES_Caduceus_Fountain"
        pts[0] = next(
            e
            for e in (donor if n == 4 else full).find(ex.POINTS)
            if any(
                water == t.get("text") for t in e.iter("m_EntryName")
            )
        )
        # Avoid collisions with donor point names. The old well bench cuts the basin.
        ex.set_text(pts[0], "m_Name", "Plaza_Fountain")
        pts[:] = [
            p
            for i, p in enumerate(pts)
            if i not in drop and ex.txt(p, "m_Name") != "Well_03"
        ]
        if n == 4:
            for i in [*range(40, 49), 61]:
                p = deepcopy(third[i])
                ex.set_text(p, "m_Name", "Store_" + str(i))
                pts.append(p)
        assert len({ex.txt(p, "m_Name") for p in pts}) == len(pts)
        save(root, stem + str(n))


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    data = json.loads((out / "models.json").read_text()) + [paving()]
    # Append Market staging after AO packing. The native construction
    # material owns its UVs and must never cast shadows onto Pillaged.
    next(model for model in data if model["asset_id"] == shell)["meshes"].append(
        staging(out)
    )
    template = ex.read_xml(m / "Geometries/CSC_APOTHECARIES_Herbalist.geo")
    for model in data:
        n = model["asset_id"]
        path = m / "Geometries" / (n + ".fgx")
        cn = out / "CN6" / (n + ".cn6")
        ex.write_cn6(cn, model)
        if "--convert" in sys.argv:
            convert(cn, path.resolve())
            ex.write_xml(path.with_suffix(".geo"), ex.geometry(model, template))
    if "--seed" in sys.argv:
        assembly({v["asset_id"]: v for v in data})
        bases()
