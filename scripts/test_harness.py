"""Stdlib-only harness tests and explicit single-input regression comparison."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import sys
import time
import uuid

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_inspection import ROOT, RUNS, run, worker_handshake, write_json


def fixture():
    _, args = worker_handshake()
    mode = args[args.index('--fixture')+1]
    if mode == 'sleep':
        time.sleep(30)
    time.sleep(0.1)
    raise SystemExit(17 if mode == 'fail' else 0)


def tests():
    results = []
    for mode, options, expected in [
        ('ok', {}, 'completed'),
        ('fail', {}, 'worker_failed'),
        ('sleep', {'timeout': 0.8}, 'timeout'),
        ('sleep', {'memory_limit': 1}, 'process_memory_limit'),
    ]:
        out, result = run(Path(__file__), ['--fixture',mode], **options)
        assert result['reason'] == expected, result
        assert not result['cleanup_errors'], result
        assert result['worker_exit_code'] is not None and result['exit_code'] is not None
        assert result['reports_complete'] == (expected == 'completed')
        if mode == 'fail':
            assert result['worker_exit_code'] == 17
        results.append({'test': expected, 'passed': True, 'run': str(out.relative_to(ROOT))})
    # Harmless fixtures only: verify concurrent runs cannot share handshake/report files.
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(run,Path(__file__),['--fixture','ok']) for _ in range(2)]
        pair = [future.result() for future in futures]
    assert pair[0][0] != pair[1][0]
    assert all(result['reports_complete'] for _, result in pair)
    results.append({'test':'concurrent_isolation','passed':True,'runs':[str(out.relative_to(ROOT)) for out,_ in pair]})
    path = RUNS/f'tests-{uuid.uuid4().hex}.json'
    write_json(path, {'tests':results,'passed':len(results),'failed':0,'game_inputs':[]})
    print(f'TEST_REPORT={path}')


def regression():
    baseline = ROOT/'reports/task005'
    def hashes():
        return {str(p.relative_to(baseline)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in baseline.rglob('*') if p.is_file()}
    before = hashes()
    out, monitor = run()
    def read(directory, name):
        return json.loads((directory/name).read_text(encoding='utf-8-sig'))
    checks = {'run_completed':monitor['reports_complete'], 'baseline_unchanged':before == hashes()}
    if monitor['reports_complete']:
        old, new = read(baseline,'summary.json'),read(out,'summary.json')
        for key in ('sha256','object_count','reference_count','types','error_count','unity_version','opened_game_files','blocked_accesses'):
            checks[key] = old[key] == new[key]
        checks['UnityPy'] = old['packages']['UnityPy'] == new['packages']['UnityPy'] == '1.25.4'
        checks['expected_counts'] = new['object_count'] == 22828 and new['reference_count'] == 37053
        for name in ('objects.json','references.json','errors.json','externals.json','fields.json','appearance-evidence.json'):
            checks[name] = read(baseline,name) == read(out,name)
        refs = read(out,'references.json')
        expected = [(5122,'m_Component[0].component',0,10950),(10950,'m_Father',0,9620),
                    (9620,'m_GameObject',0,5556),(18776,'m_Script',1,2862)]
        checks['Hair_Head_and_Beard_chain'] = all(any(
            (r['source_path_id'],r['field'],r['file_id'],r['path_id']) == edge for r in refs) for edge in expected)
        checks['Beard_external_file'] = any(r['source_path_id']==18776 and r['field']=='m_Script'
            and r['external_path']=='globalgamemanagers.assets' for r in refs)
    report = {'checks':checks,'passed':all(checks.values()),'baseline':str(baseline),
              'baseline_hashes_before':before,'run':str(out.relative_to(ROOT)), 'monitor':monitor}
    path = RUNS/f'regression-{out.name}.json'
    write_json(path,report)
    print(f'REGRESSION_REPORT={path}')
    if not report['passed']:
        raise SystemExit(1)


if __name__ == '__main__':
    if '--fixture' in sys.argv:
        fixture()
    elif sys.argv[1:] == ['--regression']:
        regression()
    elif not sys.argv[1:]:
        tests()
    else:
        raise SystemExit('Usage: test_harness.py [--regression]')
