"""Host entry. Only deploy is authorized for normal Task077 Stage A."""
from task077_swap import *


def runs():
    return sorted((p for p in exact(WORK).iterdir() if p.name.startswith(('deploy-', 'restore-', 'safety-'))),
                  key=lambda p: p.stat().st_birthtime_ns)


def operation(name, trial=False):
    require(re.fullmatch(('trial' if trial else '(deploy|restore|safety)')+'-[0-9a-f]{32}', name),
            'Use the exact journal directory name')
    return exact(WORK/name)


def status():
    snap = inspect()
    print(json.dumps(snap, indent=1), flush=True)
    for run in runs():
        print(run.name, sorted(p.name for p in exact(run).glob('*.json')))
    print('staged', pending(GAME), 'manifest', check_manifest(), flush=True)
    print('sources', {k: sig(v) for k, v in verified_sources().items()}, flush=True)
    print(guard())
    require(snap['state'] != 'UNKNOWN', 'CRITICAL: do not launch or write')


def prepare():
    import task077_evidence
    first = read(REPORT/'initial.json')
    require(first['identity'] == ORIGINAL and first['installed'] == A and first['candidate'] == T
            and first['commit'] == HEAD and not runs(), 'Initial evidence')
    evidence = task077_evidence.verify()
    require(evidence['candidate'] == CANDIDATE and evidence['checkpoint'] == CP, 'Offline lineage')
    record(REPORT/'evidence.json', **evidence)
    record(MANIFEST, **spec())
    print('Prepared', check_manifest(), flush=True)


def journal(run):
    return {p.name: digest(p) for p in sorted(run.glob('*.json'))
            if p.name in ('operation.json', 'complete.json', 'preflight.json') or
            p.name.endswith(('-intent.json', '-done.json', '.stage.json', '.ready.json'))}


def readback(run, trial=False):
    """No writes. A later audit after Human gameplay gets its own save observation."""
    folder = TRIAL if trial else GAME
    check_manifest()
    if not trial:
        health = guard()
        ss = stable_saves()
    snap = inspect(folder)
    pre = read(run/'preflight.json') if not trial else None
    noop = not trial and pre['noReplacement']
    if noop:
        require(snap['installed'] == pre['goal'] == A and snap['tokens'] == pre['tokens'], 'Verify A only')
        count = 0
    else:
        count = owned(folder, run, snap, complete=True)
    require(not pending(folder), 'Staging remains')
    result = dict(pid=os.getpid(), manifest=digest(MANIFEST), operation=run.name,
                  replacements=count, journal=journal(run), staged=[], assets=None, **snap)
    if not trial:
        result.update(**verified_sources())
    if snap['installed'] == T:
        from task077_assets import verify
        result['assets'] = verify(folder)
        require(result['assets']['count'] == 84 and result['assets']['folder'] == str(folder), 'Asset controls')
    require(tokens(folder) == snap['tokens'] and not pending(folder), 'Readback drift')
    if not trial:
        after = stable_saves()
        require(health == guard() and after == ss and pre['manifest'] == check_manifest(), 'Readback guard')
        result.update(**health, saves=after, savesUnchanged=after == pre['saves'])
    return result


def fresh(run):
    cmd = [sys.executable, '-B', '-X', 'utf8', str(ROOT/'scripts/task077_install.py'), 'readback', run.name]
    child = subprocess.run(cmd, capture_output=True)
    if child.returncode:
        raise RuntimeError('Independent readback: '+child.stderr.decode('utf8', 'replace')[-2600:])
    rb = json.loads(child.stdout)
    pre = read(run/'preflight.json')
    require(rb['pid'] != os.getpid() and rb['operation'] == run.name and rb['installed'] == pre['goal']
            and rb['identity'] == sig(pre['goal']) and rb['original'] == A and rb['candidate'] == T
            and rb['savesUnchanged'] and rb['saves'] == pre['saves'] == stable_saves()
            and rb['manifest'] == check_manifest() and rb['journal'] == journal(run)
            and not rb['staged'] and not pending(GAME) and rb['tokens'] == tokens(GAME),
            'Child verification or save mismatch')
    guard()
    return rb


def finish(run, rb):
    deploy = rb['installed'] == T
    status = 'STAGE_A_VERIFIED' if deploy else 'ORIGINAL_A_VERIFIED'
    rbfile = run/'readback.json'
    if rbfile.exists():
        rbfile = run/('readback-'+uuid.uuid4().hex+'.json')
    record(rbfile, **rb)
    result = dict(status=status, run=str(run), operation=run.name, official='CP017', commit=HEAD, baseline=CP,
                  identity=rb['identity'], installed=rb['installed'], installedCount=6,
                  candidateIdentity=CANDIDATE, originalIdentity=ORIGINAL, original=rb['original'],
                  candidate=rb['candidate'], savesUnchanged=True, saveBefore=read(run/'preflight.json')['saves'],
                  saveAfter=rb['saves'], manifest=rb['manifest'], readback=digest(rbfile), readbackFile=str(rbfile),
                  rehearsal=digest(REPORT/'rehearsal.json'), journal=rb['journal'], replacements=rb['replacements'],
                  parentPID=os.getpid(), readerPID=rb['pid'], resources=(rb['assets'] or {}).get('count', 0),
                  offlineAccepted=True, installationOperationsPending=[])
    record(run/'result.json', **result)
    if deploy:
        publish(run)
    else:
        record(REPORT/(run.name+'.json'), **result)
    print(status, run.name, rb['identity'], 'reader', rb['pid'], flush=True)


def publish(run):
    result = fields(run/'result.json')
    require(result['status'] == 'STAGE_A_VERIFIED' and result['identity'] == CANDIDATE and
            result['manifest'] == check_manifest() and result['journal'] == journal(run) and
            result['readback'] == digest(Path(result['readbackFile'])), 'Invalid Stage A evidence')
    a = REPORT/'stageA.json'
    if not a.exists():
        record(a, **result)
    require(fields(a) == result, 'Stage A report drift')
    if not (REPORT/'handoff.json').exists():
        record(REPORT/'handoff.json', operation=run.name, status=result['status'], official='CP017',
               commit=HEAD, installed=CANDIDATE, source=str(ROOT/'artifacts/task076/package'),
               recovery=str(MANIFEST), manifest=result['manifest'], original=ORIGINAL, stageA=digest(a),
               journal=str(run), result=digest(run/'result.json'), readback=result['readback'],
               offlineAccepted=True, runtime='RUNTIME_NOT_TESTED', installationOperationsPending=[],
               next=['Human representative testing', 'Exit game and separately authorize Stage B'],
               statusCommand=CLI+'status', readbackCommand=CLI+'readback '+run.name,
               stageB=CLI+'restore '+run.name+' --human-authorized',
               stageBRequirements='Fresh current save summary. Never compare gameplay progress to Stage A.')


def verify_deploy(run):
    h = read(REPORT/'handoff.json')
    result = read(run/'result.json')
    require(h['operation'] == run.name and h['installed'] == CANDIDATE and
            h['manifest'] == result['manifest'] == check_manifest() and
            h['result'] == digest(run/'result.json') and h['stageA'] == digest(REPORT/'stageA.json') and
            fields(REPORT/'stageA.json') == fields(run/'result.json') and
            result['status'] == 'STAGE_A_VERIFIED' and result['journal'] == journal(run) and
            result['readback'] == h['readback'] == digest(Path(result['readbackFile'])), 'Stage A evidence')


def before_deploy():
    proof = read(REPORT/'rehearsal.json')
    require(proof['manifest'] == check_manifest() and proof['passed'] and proof['liveUnchanged']
            and proof['original'] == A and proof['candidate'] == T and proof['roundTrip'] == ORIGINAL
            and len(proof['simulated']) == 64 and proof['resources'] == 84 and
            proof['engine'] == digest(ROOT/'scripts/task077_swap.py') and
            proof['trial'] == digest(ROOT/'scripts/task077_trial.py'), 'Rehearsal')
    require(not runs() and not (REPORT/'stageA.json').exists() and not pending(GAME), 'No redeployment')
    require(subprocess.check_output(['git','-c','safe.directory=__WORK_VOLUME__/OAG-Workspace','rev-parse','HEAD']).decode().strip()
            == HEAD and digest(ROOT/'AGENTS.md') == read(REPORT/'initial.json')['rules'], 'Workspace drift')
    v = prior()
    require(hashes(paths(ROOT/'artifacts/task070/package')) == v['fullPackage'] and
            sig(v['fullPackage']) == CP, 'Baseline drift')
    import task077_evidence
    require(task077_evidence.verify() == fields(REPORT/'evidence.json'), 'Production evidence drift')
    return proof['liveAfter']


def failure(run, cause, kind='failure'):
    snap = inspect()
    try:
        ss = stable_saves()
    except Exception as e:
        ss = dict(error=repr(e))
    record(run/(kind+'-'+uuid.uuid4().hex+'.json'), **snap, saves=ss, error=repr(cause),
           staged=pending(GAME), nextAction=decision(snap['state'], readback_error=True),
           command=CLI+'status', instruction='Do not launch. Inspect ownership and current saves before recovery.')
    print('STOP', run.name, snap['state'], snap['classes'], repr(cause), flush=True)
    return snap


def reconcile(run):
    # Write only workspace evidence. No installation change on any path.
    require(runs()[-1] == run, 'Not latest operation')
    pre = read(run/'preflight.json')
    try:
        guard()
        snap = inspect()
        require(snap['installed'] == pre['goal'] and not pending(GAME), 'Partial or unknown operation')
        if not pre['noReplacement']:
            seal(GAME, run, snap)
        if (run/'result.json').exists():
            if pre['goal'] == T:
                publish(run)
            print('Already verified. No replacement.', run.name)
            return
        require(stable_saves() == pre['saves'], 'Save drift')
        finish(run, fresh(run))
    except BaseException as e:
        failure(run, e, 'reconciliation-error')
        raise


def recovery_start(mode, deploy, snap):
    """For Stage B use today's saves. For failed in-flight operations enforce their own baseline."""
    history = runs()
    require(history and deploy == history[0] and deploy.name.startswith('deploy-') and
            read(WORK/'deployment.json')['operation'] == deploy.name, 'Wrong deployment')
    last = history[-1]
    require(all(p.name.startswith(mode+'-') for p in history[1:]), 'Different recovery owner')
    if mode == 'restore':
        verify_deploy(deploy)
    else:
        require(mode == 'safety' and not (deploy/'result.json').exists() and not (REPORT/'stageA.json').exists(),
                'Safety forbidden on verified T')
    if last != deploy and (last/'result.json').exists():
        require(snap['installed'] == A and not pending(GAME), 'Unexpected post-recovery state')
        print('A verified again. No replacement.', last.name)
        return None
    if snap['installed'] == A and last == deploy and mode == 'restore':
        require(not pending(GAME), 'Unresolved staging')
        return last
    # For every interrupted restore, prove the link to the preceding verified snapshot.
    for old, new in zip(history, history[1:]):
        p = read(new/'preflight.json')
        require(p['previous'] == old.name and p['previousJournal'] == journal(old) and
                p['operation'] == new.name and p['goal'] == A, 'Broken recovery chain')
    if last == deploy and mode == 'restore':
        require(snap['installed'] == T and not pending(GAME), 'Expected owned T or intact A')
        owned(GAME, deploy, snap, True)
    else:
        pre = read(last/'preflight.json')
        require(stable_saves() == pre['saves'], 'Save drift during interrupted operation')
        if last == deploy and snap['installed'] == T:
            require(any(last.glob('reconciliation-error-*.json')), 'Reconcile full T first')
        if (last/'operation.json').exists():
            owned(GAME, last, snap)
            if last != deploy and snap['installed'] == A:
                reconcile(last)
                return None
            if pending(GAME):
                def check():
                    guard()
                    require(saves() == pre['saves'], 'Save drift')
                discard(GAME, last, snap, check)
        else:
            require(not pending(GAME) and snap['installed'] == pre['installed'] and snap['tokens'] == pre['tokens'],
                    'Unattributed staging or state')
    return last


def execute(mode, deploy=None):
    manifest = check_manifest()
    health, free = guard(), space()
    target = T if mode == 'deploy' else A
    expected = before_deploy() if mode == 'deploy' else None
    sources = verified_sources()
    snap = inspect()
    require(snap['state'] != 'UNKNOWN', 'CRITICAL: '+str(snap))
    for p in LIVE.values():
        exclusive(p)
    if mode == 'deploy':
        require(snap == expected and snap['installed'] == A, 'Installation drift')
        previous = None
    else:
        previous = recovery_start(mode, deploy, snap)
        if previous is None:
            return
    require(not pending(GAME) and health == guard() and tokens(GAME) == snap['tokens'], 'Preflight drift')
    require(manifest == check_manifest(), 'Manifest drift')
    ss = stable_saves()
    run = batch(mode)
    if mode == 'deploy':
        record(WORK/'deployment.json', operation=run.name, manifest=manifest)
    print('BEGIN', run, flush=True)
    noop = snap['installed'] == target
    record(run/'preflight.json', operation=run.name, previous=previous.name if previous else None,
           previousJournal=journal(previous) if previous else None, goal=target, noReplacement=noop,
           manifest=manifest, rehearsal=digest(REPORT/'rehearsal.json'), saves=ss, free=free,
           exclusiveReadWriteDelete=True, **snap, **sources, **health)

    def check():
        require(guard() == health and saves() == ss, 'Process, update or save drift')

    try:
        if not noop:
            transition(GAME, run, snap, target, check)
        check()
        record(run/'after.json', saves=stable_saves(), tokens=tokens(GAME), staged=pending(GAME))
        require(read(run/'after.json')['saves'] == ss, 'Post-install save drift')
        finish(run, fresh(run))
    except BaseException as e:
        actual = failure(run, e)
        if mode == 'deploy' and not (run/'result.json').exists():
            action = decision(actual['state'], readback_error=True)
            if action == 'RECONCILE':
                return reconcile(run)
            if action == 'CHECK_OWNERSHIP':
                execute('safety', run)
            elif action == 'VERIFY_A' and (run/'operation.json').exists():
                execute('safety', run)
        raise


def main(args):
    if args == ['status']:
        status()
    elif args == ['prepare']:
        prepare()
    elif args == ['rehearse']:
        from task077_trial import rehearsal
        rehearsal()
        print('REHEARSAL PASS', digest(REPORT/'rehearsal.json'))
    elif args == ['deploy']:
        execute('deploy')
    elif len(args) == 2 and args[0] in ('readback', 'trial-readback'):
        trial = args[0] == 'trial-readback'
        print(json.dumps(readback(operation(args[1], trial), trial)))
    elif len(args) == 2 and args[0] == 'reconcile':
        reconcile(operation(args[1]))
    elif len(args) == 2 and args[0] == 'safety':
        execute('safety', operation(args[1]))
    elif len(args) == 3 and args[0] == 'restore' and args[2] == '--human-authorized':
        execute('restore', operation(args[1]))
    else:
        raise SystemExit('Use status. Normal restore requires separate explicit Human authorization.')


if __name__ == '__main__':
    main(sys.argv[1:])
