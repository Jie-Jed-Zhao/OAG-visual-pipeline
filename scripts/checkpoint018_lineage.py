"""Read-only CP018 delta checks. Replay stream blocks in memory, never rebuild files."""
import hashlib
import json
from pathlib import Path
import re
import struct
import zlib

if not __debug__:
    raise RuntimeError("CP018 checks require assertions")

RES = "resources.assets.resS"
STREAMS = {"R": RES, "S1": "sharedassets1.assets.resS"}


def identity(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def replay(path, edits, expected, restored):
    """Edits are (offset, old, new). Undo-only formats supply None for new."""
    forward, reverse = hashlib.sha256(), hashlib.sha256()
    cursor = count = 0
    edits = iter(edits)
    item = next(edits, None)
    with path.open("rb") as source:
        while raw := source.read(2**20):
            buf = bytearray(raw)
            end = cursor + len(buf)
            undo = []
            while item and item[0] < end:
                offset, old, new = item
                pos = offset - cursor
                stop = pos + len(old)
                assert pos >= 0 and stop <= len(buf) and pos % len(old) == 0, path
                if new is not None:
                    assert buf[pos:stop] == old and old != new, (path, offset)
                    buf[pos:stop] = new
                else:
                    assert buf[pos:stop] != old, (path, offset)
                undo.append((pos, stop, old))
                count += 1
                item = next(edits, None)
                assert item is None or item[0] >= offset + len(old), path
            forward.update(buf)
            for start, stop, old in undo:
                buf[start:stop] = old
            reverse.update(buf)
            cursor = end
    assert item is None and forward.hexdigest() == expected and reverse.hexdigest() == restored, path
    return count


def verify(packages):
    """Caller independently hashes the six files in each of the six named packages."""
    tasks = ("070", "073", "074", "074-r1", "075", "076")
    assert set(packages) == set(tasks)
    patches, steps = {}, {}

    def delta(path, pin, fmt):
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == pin, path
        patches[path.as_posix()] = pin
        return struct.iter_unpack(fmt, zlib.decompress(data))

    for parent, task in zip(tasks, tasks[1:]):
        src, dst = packages[parent], packages[task]
        before, after = identity(src), identity(dst)
        root, reports = Path("artifacts/task"+task), Path("reports/task"+task)
        plan, build, audit, resume = [read(reports/(n+".json")) for n in ("plan", "build", "audit", "resume")]
        assert build["files"] == dst and build["identity"] == audit["candidate"] == after, task
        assert resume["parent"] == before and not audit["unexpected"], task
        changed = {k for k in src if src[k] != dst[k]}
        if task in ("073", "074", "074-r1"):
            assert plan["parent"] == src and changed == {RES} and audit["status"] == "OFFLINE_VERIFIED"
            if task == "073":
                assert set(plan["allow"]) == set(audit["actual"]) == {"R:2826", "R:2761", "R:3656"}
                assert audit["restored"] == src[RES] and audit["blocks"] == build["blocks"]
                records = delta(root/"colors.undo.zlib", build["undo"], "<Q8s")
            else:
                allowed = {"R:3656", "R:2718", "R:2948"} if task == "074" else {"R:3656"}
                assert set(plan["allow"]) == set(audit["targets"]) == allowed and audit["restored"] == before
                assert all(x["alphaChanged"] and not x["meshLeak"] for x in audit["targets"].values())
                if task == "074-r1":
                    hands = audit["handWristHashes"]
                    assert plan["chosen"] == "C" and hands[0] == hands[1] and plan["identity"] == before
                records = delta(root/"undo.zlib", build["undo"], "<Q16s")
            edits = ((off, old, None) for off, old in sorted(records))
            count = replay(root/"package"/RES, edits, dst[RES], src[RES])
            assert count == build.get("count", build.get("blocks"))
        else:
            assert read(reports/"input.json")["parent"] == src and changed == set(STREAMS.values())
            assert plan["parent"] == before and resume["candidate"] == after and resume["status"] == "COMPLETE"
            previous = Path("artifacts/task"+parent)/"package"
            proof = read(reports/"replay.json")

            def check_round(folder, revised):
                b, a, rev = [read(folder/(n+".json")) for n in ("build", "audit", "reverse")]
                assert b["parent"] == a["parent"] == a["identityRestored"] == rev["identity"] == before
                assert rev["restored"] == src and b["identity"] == a["candidate"] == identity(b["files"])
                assert a["technical"] == "OFFLINE_VERIFIED" and not a["unexpected"] and not a["alphaChanges"]
                assert a["actual"] == plan["allow"] and set(rev["mips"]) == set(b["textures"]) == set(plan["textures"])
                assert set(src) == set(b["files"]) and {n for n in src if src[n] != b["files"][n]} == changed

                def stream(alias):
                    for key, info in sorted(b["textures"].items(), key=lambda item: item[1]["levels"][0][0]):
                        assert re.fullmatch(r"(R|S1):[0-9]+", key)
                        if key.split(":")[0] != alias:
                            continue
                        assert info["texture"] == key and info["parent"] == before
                        diff = root/("patch2" if key in revised else "patch")/key.replace(":", "_")
                        assert read(diff.with_suffix(".json")) == info, diff
                        levels = rev["mips"][key]
                        assert all(not x["alphaDiff"] and not x["guardDiff"] for x in levels)
                        assert [x[1:] for x in info["levels"]] == [[x["changed"], x["skipped"]] for x in levels]
                        yield from delta(diff, info["patch"], "<Q8s8s")

                blocks = sum(replay(previous/n, stream(k), b["files"][n], src[n]) for k, n in STREAMS.items())
                assert blocks == a["blocks"]
                return dict(parent=before, identity=b["identity"], blocks=blocks, textures=len(b["textures"]))

            if task == "075":
                revision = read(reports/"revision.json")
                selected = revision["textures"]
                assert len(set(selected)) == 11 and set(selected) <= set(build["textures"])
                first = check_round(reports/"iteration1", ())
                assert first["identity"] == revision["first"] == proof["forward"]["1"]
                assert proof["parent"] == proof["reverse"] == before and proof["forward"]["2"] == after
                # Final resume omits S1:85. The build and revision table drive actual selection.
                assert set(build["textures"]) - set(resume["patches"]) == {"S1:85"}
            else:
                assert proof["forward"] == after and proof["reverse"] == before and proof["blocks"] == audit["blocks"]
            steps[task] = check_round(reports, selected if task == "075" else ())
            continue
        steps[task] = dict(parent=before, identity=after, blocks=count)
    return dict(steps=steps, iteration1=first, revisionTextures=selected, patchSHA256=patches)
