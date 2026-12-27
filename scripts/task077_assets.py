"""Read-only Task077 sample. Run in a fresh process after verifying the six file hashes."""
import hashlib
import json
from pathlib import Path
import struct

if not __debug__:
    raise RuntimeError("Task077 resource verification requires assertions")


def verify(directory: Path) -> dict:
    """Decode only the three named serialized files and their three local streams."""
    folder = directory.resolve(strict=True)
    reports = Path("reports/task076")

    def checked(path, sha):
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == sha, path
        return data

    resume = json.loads(checked(reports / "resume.json",
                                "6935dd9b91a291b7ad28a62f72d29002c37171031f71f952ad5e66fb7c0638e8"))
    evidence = resume["evidence"]

    def report(name):
        path = reports / (name + ".json")
        return json.loads(checked(path, evidence[str(path)]))

    plan = report("plan")
    for path in ("scripts/task073.py", "scripts/task024_assemble.py"):
        checked(Path(path), evidence[str(Path(path))])
    for path in ("reports/task072/inventory.json", "reports/task072/consumers.json"):
        checked(Path(path), plan["dependencies"][str(Path(path))])

    # Task073 imports only the sprite function from 024, avoiding its save bootstrap.
    import task073 as t
    from PIL import ImageChops, ImageOps

    audit, controls, fp = report("audit"), report("controls"), report("fingerprints")
    weapons = report("weapons")
    assert audit["candidate"] == weapons["candidate"] == resume["latestVerified"]
    t.load(folder)
    assert set(t.files) == set(t.streams) == {"R", "S1", "S2"}
    assert all(p.parent == folder for p in t.streams.values())
    aliases = {p.name.removesuffix(".resS"): k for k, p in t.streams.items()}

    def pointer(key, file_id, path_id):
        if not path_id:
            return None
        index = key.split(":")[0]
        if file_id:
            index = aliases[Path(t.o(key).assets_file.externals[file_id - 1].path).name]
        return f"{index}:{path_id}"

    def link(key, pos):
        return pointer(key, *struct.unpack_from("<iq", t.o(key).get_raw_data(), pos))

    renderers = {}

    def renderer(key, sprite):
        ref = t.o(key).read().m_Sprite
        assert pointer(key, ref.m_FileID, ref.m_PathID) == sprite, key
        renderers[key] = sprite

    groups = {slot: controls["P0"][slot][2] for slot in ("MF01", "FF02", "MB09", "FH36", "MH18")}
    groups["alternateBald"] = controls["bald"]
    assert link("S2:8022", -12) == "S2:7526" and t.o("S2:7526").get_raw_data().endswith(b"Bald")
    portrait_ui = ["S2:11439", "S2:11459", "S2:11523", "S2:11605", "S2:11695"]
    for ui in portrait_ui:
        assert [link(ui, offset) for offset in (696, 672, 684)] == groups["alternateBald"]
    p0 = set(sum(groups.values(), []))

    samples = {
        "064 Mage B F": ("S1:44428", "F"), "073 Bishop F": ("S1:44440", "F"),
        "074-R1 Saint C F": ("S1:44492", "F"), "075 Spearman F": ("S1:43919", "F"),
        "075 Ranger M": ("S1:44469", "M"), "076 Stormpiercer M": ("S1:43922", "M"),
        "076 HighMage F": ("S1:44452", "F"), "076 TowerKnight F": ("S1:44505", "F"),
    }
    for label, (key, sex) in samples.items():
        row = t.data[key]
        assert [link(key, row["offset"] + 12*i) for i in range(13)] == (
            row["roots"] + [row["helmet"]] + row["M"] + row["F"] + row["icons"])
        groups[label] = list(filter(None, row[sex]))
    # Main garment, separate front, skin base and shade in that order.
    high_mage = groups["076 HighMage F"]
    assert high_mage == ["R:2868", "R:3523", "R:2894", "R:3280"]
    for offset, image, _, _, sprite in plan["portraitUI"]["S2:11439"]:
        assert link("S2:11439", offset) == image and link(image, 88) == sprite
    changed = {"R:2868", "R:3523", "S1:2097", "R:2732"}
    for unit, sprite in (("08M", "S1:1357"), ("17F", "R:3842"), ("26F", "R:1641")):
        groups[unit + " battle"] = [sprite]
        changed.add(sprite)
        ids = plan["battleRenderers"][unit][sprite]
        assert ids
        for key in ids:
            renderer(key, sprite)

    for hat in t.j("reports/task072/inventory.json")["attachments"].values():
        parts = hat["M"] + hat["F"]
        for refs in hat["battle"].values():
            for key, sprite in refs.items():
                renderer(key, sprite)
                parts.append(sprite)
        groups[hat["name"]] = sorted(set(parts))
    for item in controls["attachments"].values():
        for sprite, refs in item["consumers"].items():
            for key, kind, pos in refs:
                if key.split(":")[0] in t.files and kind in ("FaceExtra", "Image"):
                    assert link(key, pos) == sprite
    groups["narrative"] = audit["controls"]["narrative"]
    groups["defaults"] = audit["controls"]["defaults"]
    for unit in ("08M", "17F", "26F"):
        poses = weapons["classes"][unit]["poses"]
        idle, = (parts for name, parts in poses.items() if name.endswith("Idle"))
        for key, (_, index, slot, sprite, _) in idle.items():
            assert link(slot, 36 + 12*index) == key and sprite in groups["defaults"]
            renderer(key, sprite)
    for key in ("S2:8965", "S2:8969", "S1:44050", "R:18681", "R:19856"):
        item = weapons["items"][key]
        assert t.sha(t.o(key).get_raw_data()) == item["rawSha"]
        parts = item["main"] + item["off"]
        assert set(parts).isdisjoint(groups["defaults"])
        groups[item["name"]] = [k for k in parts if k != "R:2900"]

    # R:2900 uses RGBA32 instead of BC3. Match both its object and complete texture.
    texture = t.o("R:545").read()
    sd = texture.m_StreamData
    assert sd.path == t.streams["R"].name
    with t.streams["R"].open("rb") as stream:
        stream.seek(sd.offset)
        separate = dict(texture="R:545", stream=sd.path, offset=sd.offset, size=sd.size,
                        format=texture.m_TextureFormat, sha=t.sha(stream.read(sd.size)),
                        sprite=t.sha(t.o("R:2900").get_raw_data()), mage=t.sha(t.o("R:3001").get_raw_data()))
    assert separate == audit["controls"]["separateStream"]["candidate"]
    assert separate == audit["controls"]["separateStream"]["parent"]

    verified = {}
    keys = set(sum(groups.values(), []))
    assert keys.intersection(audit["actual"]) == changed
    for key in sorted(keys, key=lambda k: (t.cons["sprites"].get(k, {}).get("texture", k), k)):
        if len(t.textures) > 3:
            t.textures.clear()
        alias, pid = key.split(":")
        image, sprite, mesh = t.sprite(alias, int(pid))
        if key == "R:3001":
            assert len(mesh.m_Vertices) == 178
        if key in groups["alternateBald"]:
            assert sprite.m_Name.endswith("Bald") and len(list(mesh.get_triangles())[0]) == 2
        pair = [t.sha(image.tobytes()), t.sha(t.channel(image).tobytes())]
        if key in p0:
            assert pair == controls["cp017ParentCandidate"][key], key
        if key in fp["after"] or key not in p0:
            assert pair == fp["after"][key], key
            assert (pair != fp["before"][key]) == (key in changed), key
        verified[key] = pair

    main, front, base, shade = [t.channel(t.tile(k)) for k in high_mage]
    mask = ImageChops.lighter(base, shade)
    for layer in (main, front):
        mask = ImageChops.multiply(mask, ImageOps.invert(layer))
    exposure = dict(bounds=list(base.getbbox()), samples=sum(mask.histogram()[1:]))
    assert exposure == controls["masks"]["17F"]
    return dict(folder=str(folder), count=len(verified), groups=groups, verified=verified,
                changedFrom075=sorted(changed), renderers=renderers, baldPortraitUI=portrait_ui,
                mageVertices=178, separateStream2900=separate, skinMask17F=exposure,
                method="Task076 cropped mesh RGBA and alpha SHA256; separate R:2900 object and stream")
