"""Task077 isolated rehearsal. Only the two live boundary checks inspect the installation."""
from task077_swap import *


def rehearsal():
    manifest = check_manifest()
    require(not os.path.lexists(TRIAL) and not os.path.lexists(REPORT/'rehearsal.json'),
            'Do not replay a previous trial')
    health = guard()
    live = inspect(GAME)
    require(live['installed'] == A and live['identity'] == ORIGINAL, 'Live installation before trial')
    cases, rejected, runs = [], {}, []

    def refuse(label, action):
        try:
            action()
        except RuntimeError as exc:
            rejected[label] = str(exc)
            return
        raise RuntimeError('Trial unexpectedly accepted '+label)

    for mask in range(64):
        bits = [(mask >> i) & 1 for i in range(6)]
        files = {n: (A, T)[bit][n] for n, bit in zip(NAMES, bits)}
        expected = 'A' if mask == 0 else 'T' if mask == 63 else 'MIXED'
        require(state(files) == expected and classify(files) ==
                {n: ('ORIGINAL', 'CANDIDATE')[bit] for n, bit in zip(NAMES, bits)}, 'Combination')
        recovery = [n for n in reversed(NAMES) if files[n] != A[n]]
        if recovery:
            require(order_for(files, A) == recovery, 'Selective recovery')
        else:
            require(decision(expected) == 'VERIFY_A', 'Do not overwrite original A')
        cases.append(dict(bits=bits, state=state(files), identity=sig(files), restoreOrder=recovery))
    require(len({row['identity'] for row in cases}) == 64, 'Distinct combinations')
    for n in NAMES:
        for value, kind in [('MISSING', 'MISSING'), ('0'*64, 'UNKNOWN')]:
            files = {**A, n: value}
            require(classify(files)[n] == kind and state(files) == 'UNKNOWN'
                    and decision(state(files)) == 'STOP', kind+' '+n)
            refuse(kind+' '+n+' deploy', lambda: order_for(files, T))
            refuse(kind+' '+n+' restore', lambda: order_for(files, A))
    invalid = read(MANIFEST)
    invalid['candidate'] = A
    refuse('invalid manifest', lambda: validate_manifest(invalid))
    refuse('invalid source', lambda: copy_checked(MANIFEST, WORK/'rejected-copy.bin', A[NAMES[0]]))

    TRIAL.mkdir()
    exact(TRIAL)
    for n in NAMES:
        copy_checked(BACK[n], TRIAL/n, A[n])
    start = inspect(TRIAL)
    require(start['installed'] == A and start['identity'] == ORIGINAL, 'Independent trial original')

    def exercise(snap, goal, cut=None):
        run = batch('trial')
        try:
            transition(TRIAL, run, snap, goal, lambda: None, cut=cut)
        except InterruptedError:
            if cut is None:
                raise
        else:
            require(cut is None, 'Fault was not injected')
        after = inspect(TRIAL)
        order = read(run/'operation.json')['sequence']
        sources = SOURCE if goal == T else BACK
        changed = [n for n in NAMES if snap['installed'][n] != goal[n]]
        require(order == (changed if goal == T else changed[::-1]), 'Trial replacement sequence')
        for n in order:
            require(read(run/(n+'.stage.json'))['source'] == str(sources[n]), 'Trial source '+n)
        count = cut or len(order)
        expected = {**snap['installed'], **{n: goal[n] for n in order[:count]}}
        require(after['installed'] == expected and owned(TRIAL, run, after, complete=cut is None) == count,
                'Trial ownership or content '+run.name)
        runs.append(dict(run=run.name, before=snap['state'], goal=state(goal), sequence=order,
                         cut=cut, replaced=count, after=after['state'], identity=after['identity'],
                         operation=digest(run/'operation.json'), sourcesVerified=True))
        if cut is not None:
            require(after['state'] == ('T' if cut == 6 else 'MIXED') and not (run/f'{cut-1}-done.json').exists(),
                    'Interruption before completion record')
            refuse(run.name+' incomplete', lambda: owned(TRIAL, run, after, complete=True))
            altered = {**after, 'tokens': dict(after['tokens'])}
            n = order[cut-1]
            altered['tokens'][n] = snap['tokens'][n]
            refuse(run.name+' foreign token', lambda: owned(TRIAL, run, altered))
            if cut == 6:
                require(decision(after['state']) == 'RECONCILE', 'Complete T without done')
                seal(TRIAL, run, after)
                refuse('duplicate deployment', lambda: transition(TRIAL, run, after, T, lambda: None))
            else:
                discard(TRIAL, run, after)
        else:
            require(after['installed'] == goal, 'Complete trial package')
            if goal == T:
                refuse('duplicate deployment', lambda: transition(TRIAL, run, after, T, lambda: None))
        require(not any(TRIAL.glob('*.tmp')) and tokens(TRIAL) == after['tokens'], 'Trial residuals')
        return after

    for cut in (1, 2):
        partial = exercise(start, T, cut)
        start = exercise(partial, A)
    full = exercise(start, T, 6)
    decisions = dict(incomplete=decision(full['state']),
                     error=decision(full['state'], readback_error=True),
                     verified=decision(full['state'], verified=True))
    require(decisions == dict(incomplete='RECONCILE', error='RECONCILE', verified='KEEP')
            and inspect(TRIAL) == full, 'Read-only reconciliation of complete T')
    # Fresh process against the actual isolated copy, with no installation write path.
    raw = subprocess.check_output([sys.executable, '-B', '-X', 'utf8', str(ROOT/'scripts/task077_install.py'),
                                   'trial-readback', runs[-1]['run']])
    rb = json.loads(raw)
    require(rb['pid'] != os.getpid() and rb['installed'] == T and rb['assets']['count'] == 84 and
            rb['tokens'] == full['tokens'], 'Isolated readback')
    record(WORK/runs[-1]['run']/'readback.json', **rb)
    restoring = exercise(full, A, 3)
    final = exercise(restoring, A)
    require(final['identity'] == ORIGINAL and final['installed'] == A, 'Resumed restoration')
    after = inspect(GAME)
    require(after == live and guard() == health and manifest == check_manifest(),
            'Live installation, environment or manifest changed during trial')
    record(REPORT/'rehearsal.json', manifest=manifest, simulated=cases, original=A, candidate=T,
           passed=True, liveUnchanged=True, liveBefore=live, liveAfter=after, health=health,
           order=NAMES, rejected=rejected, runs=runs, readbackDecisions=decisions,
           readback=digest(WORK/runs[-3]['run']/'readback.json'), resources=rb['assets']['count'],
           roundTrip=final['identity'], engine=digest(ROOT/'scripts/task077_swap.py'),
           trial=digest(Path(__file__)))
