"""Task077 journal and single-file swaps, shared with the isolated rehearsal."""
from task077_base import *

TOOLS = ['task077_'+name+'.py' for name in ('base', 'evidence', 'assets', 'swap', 'trial', 'install')]
TOOLS += ['task017_installation.py', 'task073.py', 'task024_assemble.py']


def spec():
    return dict(task='077', official='CP017', commit=HEAD, baseline=CP, root=str(ROOT),
                names=NAMES, original=A, originalIdentity=ORIGINAL, backup=strings(BACK),
                candidate=T, identity=CANDIDATE, source=strings(SOURCE), destination=strings(LIVE),
                appid=APP, buildid=BUILD, tools={n: digest(ROOT/'scripts'/n) for n in TOOLS},
                interpreter=str(sys.executable), initial=digest(REPORT/'initial.json'),
                evidence=digest(REPORT/'evidence.json'), originalIndependent=True,
                commands=dict(status=CLI+'status', readback=CLI+'readback <operation>',
                              reconcile=CLI+'reconcile <operation>', safety=CLI+'safety <deploy-id>',
                              restore=CLI+'restore <deploy-id> --human-authorized'),
                rules=[
                    'Start with status. Never replay deploy. Read operation, intent, done, complete and result.',
                    'Only a contiguous prefix with matching SHA256 and staged device/file ID, size, mtime belongs to this operation. Untouched files must match initial tokens.',
                    'Unknown, missing, external change, ownership conflict or unstable saves: CRITICAL, stop writes and do not launch.',
                    'T without verified result: reconcile read-only against installation first, including after readback error. Keep verified T.',
                    'Safety only for provably owned failed deployment. Mixed: recover changed files from independent originals. Full T requires failed reconciliation and separate assessment.',
                    'Normal restore requires testing ended, game exited and separate explicit Human authorization. Use fresh saves for Stage B. For partial restoration recheck ownership and repeat the same authorized restore entry.',
                    'Already A: no replacement. Never write saves. Trial files and Git are not recovery sources.'])


def validate_manifest(obj):
    require({k: v for k, v in obj.items() if k != 'utc'} == spec(), 'Manifest or tool mismatch')


def check_manifest():
    validate_manifest(read(MANIFEST))
    return digest(MANIFEST)


def batch(label):
    require(label in ('trial', 'deploy', 'restore', 'safety'), 'Operation type')
    run = exact(WORK)/(label+'-'+uuid.uuid4().hex)
    run.mkdir()
    return run


def copy_checked(src, dst, sha):
    before = token(src)
    exact(dst.parent)
    require(not os.path.lexists(dst), 'Staging path exists')
    with src.open('rb') as r, dst.open('xb') as f:
        shutil.copyfileobj(r, f, 4*1024*1024)
        f.flush()
        os.fsync(f.fileno())
    require(token(src) == before and digest(dst) == sha, 'Staging hash or source changed '+str(src))


def decision(state_string, verified=False, readback_error=False):
    if state_string == 'T':
        return 'KEEP' if verified else 'RECONCILE'
    if state_string == 'A':
        return 'VERIFY_A'
    return 'CHECK_OWNERSHIP' if state_string == 'MIXED' else 'STOP'


def order_for(start, goal):
    require((goal == T and start == A) or (goal == A and state(start) in ('T', 'MIXED')),
            'Refuse duplicate or unknown transition')
    return [n for n in (NAMES if goal == T else NAMES[::-1]) if start[n] != goal[n]]


def temp(folder, run, n):
    return folder/(n+'.task077-'+run.name+'.tmp')


def pending(folder):
    return sorted(p.name for p in exact(folder).iterdir() if p.name.lower().endswith('.tmp'))


def scope(folder, run, goal):
    require(exact(run).parent == WORK and re.fullmatch('(deploy|restore|safety|trial)-[0-9a-f]{32}', run.name),
            'Invalid journal path')
    label = run.name.split('-')[0]
    require((folder == TRIAL and label == 'trial') or
            (folder == GAME and label in (('deploy',) if goal == T else ('restore', 'safety'))),
            'Operation scope')


def fields(p):
    return {k: v for k, v in read(p).items() if k != 'utc'}


def intent(folder, n, start, goal, staged):
    return dict(name=n, old=start[n], new=goal[n], stagedToken=staged, destination=str(folder/n))


def completion(n, ids, d):
    return dict(name=n, sha256=d[n], token=ids[n], state=d.copy())


def transition(folder, run, snap, goal, check, cut=None):
    scope(folder, run, goal)
    require(cut is None or folder == TRIAL, 'Interruptions only in rehearsal')
    start, ids = snap['installed'], snap['tokens'].copy()
    order = order_for(start, goal)
    source = SOURCE if goal == T else BACK
    manifest = check_manifest()
    check()
    require(not pending(folder) and inspect(folder) == snap, 'Unexpected staging or initial state')
    record(run/'operation.json', operation=run.name, folder=str(folder), before=start,
           goal=goal, sequence=order, initialTokens=ids, manifest=manifest,
           preflight=digest(run/'preflight.json') if folder == GAME else None)
    staged = {}
    for n in order:
        check()
        tmp = temp(folder, run, n)
        record(run/(n+'.stage.json'), temporary=str(tmp), source=str(source[n]), expected=goal[n])
        copy_checked(source[n], tmp, goal[n])
        staged[n] = token(tmp)
        require(staged[n][0] == ids[n][0], 'Volume mismatch')
        record(run/(n+'.ready.json'), token=staged[n], sha256=goal[n])
    require(inspect(folder) == snap and check_manifest() == manifest, 'Drift during staging')
    expected = start.copy()
    for i, n in enumerate(order):
        p, tmp = folder/n, temp(folder, run, n)
        require(pending(folder) == sorted(temp(folder, run, k).name for k in order[i:]), 'Staging set')
        require(digest(tmp) == goal[n] and digest(p) == start[n], 'Payload changed '+n)
        check()
        require(tokens(folder) == ids and token(tmp) == staged[n], 'Identity drift '+n)
        record(run/f'{i}-intent.json', **intent(folder, n, start, goal, staged[n]))
        check()
        require(tokens(folder) == ids and token(tmp) == staged[n], 'Pre-swap drift '+n)
        exclusive(tmp)
        exclusive(p)
        os.replace(tmp, p)
        if cut == i+1:
            raise InterruptedError('Isolated replacement before done')
        require(token(p) == staged[n] and digest(p) == goal[n], 'Post-swap drift '+n)
        ids[n], expected[n] = staged[n], goal[n]
        record(run/f'{i}-done.json', **completion(n, ids, expected))
        print(run.name, n, goal[n], flush=True)
    check()
    require(not pending(folder) and tokens(folder) == ids and hashes(paths(folder)) == goal, 'Final package')
    record(run/'complete.json', installed=goal, identity=sig(goal))


def owned(folder, run, snap, complete=False):
    """Prove prefix ownership, including the narrow replace-before-done window."""
    op = read(run/'operation.json')
    start, goal = op['before'], op['goal']
    scope(folder, run, goal)
    order = order_for(start, goal)
    require(op['operation'] == run.name and op['folder'] == str(folder) and
            op['sequence'] == order and op['manifest'] == check_manifest(), 'Operation binding')
    if folder == GAME:
        pre = read(run/'preflight.json')
        require(op['preflight'] == digest(run/'preflight.json') and pre['operation'] == run.name and
                pre['installed'] == start and pre['tokens'] == op['initialTokens'] and
                pre['goal'] == goal and pre['manifest'] == op['manifest'], 'Preflight binding')
    d, ids = start.copy(), op['initialTokens'].copy()
    actual = snap['installed']
    require(state(actual) != 'UNKNOWN' and snap['tokens'] == tokens(folder), 'Unknown or stale state')
    source = SOURCE if goal == T else BACK
    count, gap = 0, False
    for i, n in enumerate(order):
        it, done = run/f'{i}-intent.json', run/f'{i}-done.json'
        stage, ready = run/(n+'.stage.json'), run/(n+'.ready.json')
        tmp = temp(folder, run, n)
        if stage.exists():
            require(fields(stage) == dict(temporary=str(tmp), source=str(source[n]), expected=goal[n]),
                    'Source binding '+n)
        if ready.exists():
            require(stage.exists() and read(ready)['sha256'] == goal[n], 'Stage record '+n)
        if it.exists():
            require(not gap and ready.exists(), 'Non-prefix intent')
            staged = read(ready)['token']
            require(fields(it) == intent(folder, n, start, goal, staged), 'Intent binding '+n)
        if actual[n] == goal[n]:
            require(not gap and it.exists() and not os.path.lexists(tmp), 'Unattributed replacement '+n)
            d[n], ids[n] = goal[n], staged
            count += 1
            if done.exists():
                require(fields(done) == completion(n, ids, d), 'Done binding '+n)
            else:
                require(not complete, 'Incomplete journal')
                gap = True
        else:
            require(not done.exists(), 'External reversal '+n)
            gap = True
    require(actual == d and snap['tokens'] == ids, 'Ownership mismatch')
    if complete or (run/'complete.json').exists():
        require(d == goal and not gap and fields(run/'complete.json') == dict(installed=goal, identity=sig(goal)),
                'Incomplete operation')
    return count


def seal(folder, run, snap):
    """Complete journal evidence after a crash, without writing installation data."""
    count = owned(folder, run, snap)
    op = read(run/'operation.json')
    require(snap['installed'] == op['goal'] and count == len(op['sequence']) and not pending(folder),
            'Incomplete transfer')
    i = count-1
    if not (run/f'{i}-done.json').exists():
        record(run/'reconciled.json', reason='Last intent verified by file ID and hash, missing done')
        record(run/f'{i}-done.json', **completion(op['sequence'][i], snap['tokens'], op['goal']))
    if not (run/'complete.json').exists():
        record(run/'complete.json', installed=op['goal'], identity=sig(op['goal']))
    owned(folder, run, snap, True)


def discard(folder, run, snap, check=lambda: None):
    """Release only unconsumed, fully identified temporary files from an abandoned run."""
    owned(folder, run, snap)
    op = read(run/'operation.json')
    remaining = [n for n in op['sequence'] if os.path.lexists(temp(folder, run, n))]
    require(pending(folder) == sorted(temp(folder, run, n).name for n in remaining), 'Unattributed temp')
    for n in remaining:
        p = temp(folder, run, n)
        require(snap['installed'][n] == op['before'][n] and token(p) == read(run/(n+'.ready.json'))['token']
                and digest(p) == op['goal'][n], 'Untrusted temporary file')
    for n in remaining:
        p = temp(folder, run, n)
        check()
        require(token(p) == read(run/(n+'.ready.json'))['token'] and tokens(folder) == snap['tokens'],
                'Temporary identity drift')
        record(run/(n+'.release.json'), temporary=str(p), token=token(p))
        p.unlink()
    require(not pending(folder), 'Abandoned staging')
