"""Read-only CP018 checks. Project root, .venv Python -B -X utf8. No live saves."""
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

if not __debug__ or not sys.dont_write_bytecode:
    raise RuntimeError("Use -B without optimization")

import checkpoint017_verify as cp17
import checkpoint018_lineage as lineage
import task077_evidence as production
from checkpoint017_verify import check, game, identity, read, sha

PARENT = "4b5db0ad1220ae4af887658cdf03bdf9f61d731d"
SUBJECT = "CP018: freeze integrated general appearance and class art production"
EVIDENCE = Path("reports/checkpoint018/evidence.json")
PACKAGE = "artifacts/task076/package"
ORIGINAL = "829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c"
PINS = {
    "070": "1ec6590dd09e54bbe95fcefcde60693c61de9485ae39b92fe0f1c0370277dd11",
    "073": "47e48c73eecf617fd81bfa4b737ed9ef07c99476a71e5d8fa7b5b3af2cd22556",
    "074": "0233c48e07509868ba56f613e55847e122de87d06e19b1f96710e4cbb9bc5d50",
    "074-r1": "995bb2ab86fd9281c6b42cb57d47fad3fb8a2bd31f542289fbd6a6985275e9b8",
    "075": "66349412f7cffe03e53d13ebbabd6f6121ee0d1256f8e97d112f41897a134c1c",
    "076": "1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444",
}
OLD_GUIDE = "3127f9e045a4c219d7798f44f805857d49c0ea618c8259a5b3a193e2813d28bc"
GUIDE = "docs/class-art-production-guide.md"
NAMES = [n + ext for n in ("resources.assets", "sharedassets1.assets", "sharedassets2.assets")
         for ext in ("", ".resS")]


def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", "-c", "safe.directory=__WORK_VOLUME__/OAG-Workspace",
                                    *args]).decode("utf8").strip()


def report(name):
    return read("reports/task" + name + ".json")


def source_history():
    """Verify production records without invoking their historical entry points."""
    check(".", report("072/resume")["outputs"])
    for tag in ("073", "074"):
        plan = report(tag+"/plan")
        assert plan["commit"] == PARENT
        check(".", plan["inputs"])
    rows = [report("073/resume")["files"]]
    for tag in ("074", "074-r1"):
        rows.extend(v["files"] for v in report(tag+"/resume")["stages"].values())
    guide = None
    for row in rows:
        for name, expected in row.items():
            path = Path(name)
            if path.as_posix() == GUIDE:
                # The 074 guide predates the 074-R1 silhouette criteria and the 075 update.
                guide = expected
            elif path.parent.name != "package":
                assert sha(path) == expected, path
            else:
                tag = path.parent.parent.name.removeprefix("task")
                assert expected == report(tag+"/build")["files"][path.name]
    assert guide == OLD_GUIDE
    check(".", report("075/plan")["dependencies"])
    check(".", report("075/review")["code"])
    check(".", report("076/resume")["artHashes"])
    for tag in ("075", "076"):
        review = report(tag+"/review")
        assert review["identity"] == PINS[tag]
        check(".", review["files"])
        fp = report(tag+"/fingerprints")
        changes = report(tag+"/audit")["actual"]
        assert len(fp["before"]) == 2710 and fp["before"].keys() == fp["after"].keys()
        assert sorted(k for k in fp["before"] if fp["before"][k] != fp["after"][k]) == sorted(changes)
    assert production.verify() == {k: v for k, v in report("077/evidence").items() if k != "utc"}
    return dict(task074GuideAtTime=guide, currentGuide=sha(GUIDE),
                reviewFiles={k: len(report(k+"/review")["files"]) for k in ("075", "076")})


def coverage(base, ready):
    control = report("076/controls")
    assert set(control["P0"]) == {i for group in base["inventory"].values() for i in group}
    assert len(control["P0"]) == 98 and control["bald"] == base["bald"]
    assert len(control["cp017ParentCandidate"]) == 334
    classes = report("072/inventory")
    ledger, fixes = report("075/ledger"), report("076/ledger")
    weapons = report("076/weapons")
    assert set(ledger) == set(weapons["classes"]) == {f"{i:02d}{s}" for i in range(1, 28) for s in "MF"}
    assert {r["classID"] for r in ledger.values()} == set(classes["classes"])
    assert len({x["root"] for x in ledger.values()}) == 54
    assert all(x["slots"][0] and x["body"] for x in ledger.values())
    tiers = {r["classID"]: r["tier"] for r in ledger.values()}
    assert Counter(tiers.values()) == {1: 7, 2: 12, 3: 8}
    assert all(tiers[r["classID"]] == r["tier"] for r in ledger.values())
    assert Counter(x["staticStatus"] for x in ledger.values()) == {"verified": 47, "retained": 7}
    assert Counter(x["battleStatus"] for x in ledger.values()) == {"verified": 50, "retained": 4}
    assert len(fixes) == 24 and len({x["classID"] for x in fixes.values()}) == 12
    assert all(all(v[k] == ledger[key][k] for k in ("classID", "root", "slots")) for key, v in fixes.items())
    audit = report("076/audit")
    changed = set(audit["actual"])
    main, front = [{v["slots"][i] for v in fixes.values()} & changed for i in (0, 1)]
    battle = [set(v["body"]) & changed for v in fixes.values()]
    bodies = set().union(*battle)
    assert (len(main), len(front), len(bodies), sum(map(bool, battle))) == (24, 2, 178, 20)
    assert changed == main | front | bodies
    hats = classes["attachments"]
    protected = set()
    for item in hats.values():
        protected.update(item["M"] + item["F"])
        for renderers in item["battle"].values():
            protected.update(renderers.values())
    assert len(hats) == 4 and len(protected) == 11
    assert weapons["candidate"] == PINS["076"]
    defaults, equipment = set(weapons["defaultSprites"]), set(weapons["equipmentSprites"])
    assert len(defaults) == 13 and len(equipment) == 162 and not defaults & equipment
    assert (len(weapons["items"]), len(weapons["kits"]), len(weapons["networks"])) == (89, 75, 74)
    assert not changed & (defaults | equipment | protected) and not audit["controls"]["weaponChanges"]
    assert "R:2900" in equipment
    fp = report("076/fingerprints")
    for k in (defaults | equipment | protected) - {"R:2900"}:
        assert fp["before"][k] == fp["after"][k], k
    special = audit["controls"]["separateStream"]
    assert special["candidate"] == special["parent"]
    assert ready["offline"]["classSexStatic"] == ready["offline"]["classSexBattle"] == len(ledger)
    assert ready["offline"]["humanAccepted"] and ready["offline"]["generalStatic"] == "98/98"
    return dict(general=base["coverage"], separateBald=base["bald"], classRecords=len(tiers),
                tierCounts=[7, 12, 8], static=54, battle=54, attachments=ready["offline"]["attachmentGroups"],
                correctedClasses=12, correctedStatic=24, correctedBattle=20,
                weapons=dict(defaults=13, BaseWeapon=89, kits=75, independentSprites=162, networks=74,
                             decision="Investigated and intentionally retained, no new weapon production"))


def installation(base, final, ready):
    """Verify both historical operations. Compare saves only within each operation."""
    root = Path("artifacts/task077")
    original = base["originalSHA256"]
    manifest = read(root/"recovery.json")
    pin = sha(root/"recovery.json")
    assert manifest["original"] == original and manifest["candidate"] == final
    assert manifest["backup"] == base["originalSources"] and manifest["commit"] == PARENT
    assert manifest["names"] == NAMES and manifest["identity"] == PINS["076"]
    assert manifest["source"] == {n: str(Path(PACKAGE).absolute()/n) for n in NAMES}
    assert manifest["destination"] == {n: str(game/n) for n in NAMES}
    check("scripts", manifest["tools"])
    check(".", ready["sha256"])
    check(".", report("077/stageA-preservation")["files"])
    a, b = report("077/stageA"), report("077/stageB")
    assert a["status"] == "STAGE_A_VERIFIED" and a["resources"] == 84
    assert b["status"] == "ORIGINAL_A_VERIFIED" and b["deployment"] == a["operation"]
    assert b["stageBOwnershipVerified"] and b["previousReport"] == sha("reports/task077/stageA.json")
    pending = {p.name for p in root.iterdir() if p.name.startswith(("deploy-", "restore-", "safety-"))}
    assert pending == {a["operation"], b["operation"]} and not any(game.glob("*.tmp"))
    assert not ready["installationOperationsPending"] and not b["installationOperationsPending"]
    human = report("077/runtime-acceptance")
    assert b["runtime"] == human and human["source"] == "Human" and human["result"] == "PASS"
    assert not human["exhaustive"] and human["candidate"] == PINS["076"]
    assert human["readback"] == a["readback"] and human["stageA"] == b["previousReport"]
    results = {}
    for label, result, start, end, sources, order in (
        ("deploy", a, original, final, "source", NAMES),
        ("restore", b["result"], final, original, "backup", NAMES[::-1]),
    ):
        name = result["operation"]
        assert re.fullmatch(label+"-[a-f0-9]{32}", name)
        run = root/name
        assert run.absolute() == Path(result["run"])
        op, pre, after, rb, log = [read(run/(n+".json")) for n in
                                   ("operation", "preflight", "after", "readback", "result")]
        assert log == dict(result, utc=log["utc"])
        assert sha(run/"readback.json") == result["readback"] and rb["pid"] == result["readerPID"] != result["parentPID"]
        assert result["manifest"] == op["manifest"] == rb["manifest"] == pin
        assert op["preflight"] == sha(run/"preflight.json") and op["sequence"] == order
        assert op["operation"] == pre["operation"] == rb["operation"] == name
        assert op["before"] == pre["installed"] == start and op["initialTokens"] == pre["tokens"]
        assert op["goal"] == rb["installed"] == result["installed"] == end
        assert rb["identity"] == result["identity"] == identity(end)
        assert rb["original"] == original and rb["candidate"] == final and rb["replacements"] == 6
        assert rb["gameClosed"] and not rb["steamUpdateDetected"] and not rb["staged"] and not after["staged"]
        assert rb["journal"] == result["journal"] and len(rb["journal"]) == 27
        check(run, rb["journal"])
        assert pre["saves"] == after["saves"] == rb["saves"] == result["saveBefore"] == result["saveAfter"]
        assert result["savesUnchanged"] and rb["savesUnchanged"]
        for i, n in enumerate(order):
            stage, it, done = [read(run/p) for p in (n+".stage.json", f"{i}-intent.json", f"{i}-done.json")]
            assert stage["source"] == manifest[sources][n] and it["destination"] == str(game/n)
            assert it["name"] == done["name"] == n and it["old"] == start[n]
            assert it["new"] == done["sha256"] == end[n] and it["utc"] < done["utc"]
            assert it["stagedToken"] == read(run/(n+".ready.json"))["token"] == done["token"] == rb["tokens"][n]
        if label == "deploy":
            assert rb["assets"]["count"] == 84 and rb["assets"]["mageVertices"] == 178
            assert rb["assets"]["separateStream2900"] == report("076/audit")["controls"]["separateStream"]["candidate"]
            deployed = rb["tokens"]
        else:
            assert pre["previous"] == a["operation"] and pre["tokens"] == deployed
            assert pre["previousJournal"] == a["journal"]
            assert b["saveBefore"] == b["saveAfter"] == rb["saves"] and rb["saves"]["count"] == 5
            check(run, b["restoreEvidence"])
        results[label] = dict(operation=name, readbackSHA256=result["readback"], resultSHA256=sha(run/"result.json"),
                              files=6, ownership=True, savesUnchanged=True, saveCount=rb["saves"]["count"])
    return dict(recoverySHA256=pin, operations=results, pending=[], runtime=human["result"])


def verify():
    assert git("log", "-1", "--format=%H", "--", "reports/checkpoint017/evidence.json") == PARENT
    assert git("show", "-s", "--format=%s", PARENT) == "CP017: freeze complete general appearance production"
    old = read(cp17.evidence)
    assert old["checkpoint"] == "CP017" and old["human"]["verdict"] == "PASS"
    check(".", old["reportsSHA256"])
    base = cp17.verify()
    assert base == old["verified"] and base["originalIdentity"] == ORIGINAL
    packages = {"070": base["fullPackage"]}
    for tag, expected in PINS.items():
        folder = Path("artifacts/task"+tag+"/package")
        assert {p.name for p in folder.iterdir()} == set(NAMES)
        if tag != "070":
            packages[tag] = {n: sha(folder/n) for n in NAMES}
        assert identity(packages[tag]) == expected, tag
    final = packages["076"]
    ready = report("077/cp018-readiness")
    assert ready["commit"] == PARENT and ready["fullPackage"] == final and ready["identity"] == PINS["076"]
    assert ready["currentInstallation"] == ready["independentBackup"] == ORIGINAL
    mesh = read("artifacts/task064/allow.json")["patch"]
    assert len(mesh) == 8 and final["resources.assets"] == packages["070"]["resources.assets"]
    with (Path(PACKAGE)/"resources.assets").open("rb") as stream:
        for offset, value in mesh:
            stream.seek(offset)
            assert stream.read(4).hex() == value
    print("Six production packages and Mage B verified", flush=True)
    history = source_history()
    scope = coverage(base, ready)
    operations = installation(base, final, ready)
    print("Task077 ownership, readbacks, separate save intervals and acceptance verified", flush=True)
    recovery = lineage.verify(packages)
    print("Delta replay verified including both Task075 revisions", flush=True)
    return dict(parent=PARENT, package=PACKAGE, fullPackage=final, identitySHA256=identity(final),
                originalSHA256=base["originalSHA256"], originalIdentity=ORIGINAL, originalSources=base["originalSources"],
                destination=str(game), coverage=scope, lineage=PINS, recovery=recovery, production=history,
                task077=operations)


def main():
    e = read(EVIDENCE)
    assert e["checkpoint"] == "CP018" and e["previous"] == "CP017" and e["parentCommit"] == PARENT
    assert e["futureParent"] == PACKAGE and e["human"]["verdict"] == "PASS"
    assert e["human"]["observations"] == report("077/runtime-acceptance")["observations"]
    assert not e["human"]["exhaustive"] and not e["installationOperationsPending"]
    for group in ("reportsSHA256", "sourceSHA256", "localReportsSHA256"):
        check(".", e[group])
    assert verify() == e["verified"]
    # No self-referential commit pin. Resolve the introducing commit from local history.
    commit = git("log", "-1", "--diff-filter=A", "--format=%H", "--", EVIDENCE.as_posix())
    if commit:
        assert git("show", "-s", "--format=%P", commit) == PARENT
        assert git("show", "-s", "--format=%s", commit) == SUBJECT
        assert git("rev-parse", commit+":"+EVIDENCE.as_posix()) == git("hash-object", "--no-filters", str(EVIDENCE))
    else:
        assert git("rev-parse", "HEAD") == PARENT
    print("CP018 verified", commit or "pre-commit", PINS["076"])


if __name__ == "__main__":
    main()
