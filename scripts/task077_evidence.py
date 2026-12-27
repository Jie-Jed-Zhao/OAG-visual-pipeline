"""Task077 preflight. Verify offline records and the Task075 parent, never the installation."""
from hashlib import file_digest, sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CP017 = "1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11"
PARENT = "66349412f7cffe03e53d13ebbabd6f6121ee0d1256f8e97d112f41897a134c1c"
CANDIDATE = "1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444"
ORIGINAL = "829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c"
COMMIT = "4b5db0ad1220ae4af887658cdf03bdf9f61d731d"


def require(ok, subject):
    if not ok:
        raise ValueError(f"Task077 offline evidence mismatch: {subject}")


def local(relative):
    path = ROOT / relative
    require(path.is_relative_to(ROOT) and path.resolve(strict=True) == path
            and path.is_file() and path.stat().st_nlink == 1, relative)
    return path


def digest(relative):
    with local(relative).open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def identity(files):
    return sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify():
    hashes = {}

    def report(name, expected=None):
        path = f"reports/{name}.json"
        raw = local(path).read_bytes()
        hashes[path] = sha256(raw).hexdigest()
        if expected is not None:
            require(hashes[path] == expected, path)
        return json.loads(raw)

    cp = report("checkpoint017/evidence")
    base = cp["verified"]
    require(cp["checkpoint"] == "CP017" and cp["human"]["verdict"] == "PASS"
            and cp["futureParent"] == base["package"] == "artifacts/task070/package"
            and base["coverage"]["general"] == "98/98"
            and identity(base["fullPackage"]) == base["identitySHA256"] == CP017
            and identity(base["originalSHA256"]) == base["originalIdentity"] == ORIGINAL, "CP017")

    # Pin the local resume before following any evidence paths listed in it.
    state = report("task076/resume", "6935dd9b91a291b7ad28a62f72d29002c37171031f71f952ad5e66fb7c0638e8")
    replay = report("task076/replay")
    require(state["task"] == "076" and state["status"] == "COMPLETE"
            and not state["incomplete"] and not state["isolated"]
            and state["candidate"] == state["latestVerified"] == state["latestIntegration"] == CANDIDATE,
            "resume")

    def bound(name):
        return report(f"task076/{name}", state["evidence"][str(Path("reports/task076") / f"{name}.json")])

    inputs, build, audit, reverse, plan, fingerprints = map(
        bound, ("input", "build", "audit", "reverse", "plan", "fingerprints"))
    for group in (state["evidence"], plan["dependencies"]):
        for path, expected in group.items():
            require(digest(path) == expected, path)
    require(inputs["commit"] == COMMIT and inputs["CP017"] == base["fullPackage"]
            and state["baseline"] == audit["baseline"] == CP017
            and inputs["installed"] == inputs["backup"] == base["originalSHA256"]
            and replay["original"] == replay["installed"] == audit["installedAndBackup"] == ORIGINAL,
            "historical inputs")

    parent = report("task075/build")
    actual = {n: digest(Path("artifacts/task075/package") / n) for n in base["fullPackage"]}
    require(actual == inputs["parent"] == parent["files"] == reverse["restored"]
            and identity(actual) == parent["identity"] == reverse["identity"] == PARENT
            and replay["reverse"] == build["parent"] == plan["parent"] == state["parent"]
            == audit["parent"] == audit["identityRestored"] == PARENT, "Task075 parent and reverse")
    files = build["files"]
    unchanged = sorted(n for n in actual if files[n] == actual[n])
    require(identity(files) == build["identity"] == audit["candidate"] == replay["forward"] == CANDIDATE
            and unchanged == audit["unchangedFiles"]
            and set(actual) - set(unchanged) == {"resources.assets.resS", "sharedassets1.assets.resS"}
            and all(files[n] != base["originalSHA256"][n] for n in actual), "six-file build")

    before, after = fingerprints["before"], fingerprints["after"]
    changes = sorted(k for k in before if before[k] != after[k])
    textures = build["textures"]
    items = sorted(item for texture in textures.values() for item in texture["items"])
    require(before.keys() == after.keys() and len(before) == audit["previous"] == 2710
            and changes == plan["allow"] == audit["actual"] == items
            and not set(changes).intersection(plan["protected"]) and len(changes) == replay["art"] == 204
            and len(before) - len(changes) == audit["protected"] == 2506
            and state["validation"] == audit["technical"] == "OFFLINE_VERIFIED"
            and not audit["unexpected"] and not audit["alphaChanges"] and not audit["controls"]["weaponChanges"]
            and replay["sourcePixelRecheck"]["mismatched"] == 0, "audit and allowlist")

    require(sorted(textures) == plan["textures"] == state["patches"] == sorted(reverse["mips"])
            and len(textures) == 25, "patch inventory")
    blocks = 0
    for key, info in textures.items():
        patch = Path("artifacts/task076/patch") / key.replace(":", "_")
        levels = reverse["mips"][key]
        require(info["parent"] == PARENT and info["texture"] == key and digest(patch) == info["patch"]
                and json.loads(local(patch.with_suffix(".json")).read_bytes()) == info
                and [m["level"] for m in levels] == audit["mips"]
                and all(m["alphaDiff"] == m["guardDiff"] == 0 for m in levels)
                and [row[1:] for row in info["levels"]] == [[m["changed"], m["skipped"]] for m in levels], key)
        blocks += sum(m["changed"] for m in levels)
    require(blocks == audit["blocks"] == replay["blocks"] == 682383, "patch blocks")
    return dict(checkpoint=CP017, parentFiles=actual, parent=PARENT, candidate=CANDIDATE,
                evidenceSHA256=hashes, resumeEvidence=len(state["evidence"]),
                planDependencies=len(plan["dependencies"]), changed=len(changes), protected=audit["protected"],
                verifiedPatches=len(textures), blocks=blocks, recordedReverse=reverse["identity"],
                recordedForward=replay["forward"], technical=audit["technical"])
