"""Windows stdlib watchdog; no changes to PowerShell execution policy."""
import ctypes as c
from ctypes import wintypes as w
import json
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / 'reports/harness-maintenance001'
LIMIT = 2 * 1024**3

class MemoryStatus(c.Structure):
    _fields_ = [('length', w.DWORD), ('load', w.DWORD)] + [(n, c.c_ulonglong) for n in
        ('total_phys','avail_phys','total_page','avail_page','total_virtual','avail_virtual','avail_extended')]

class ProcessMemory(c.Structure):
    _fields_ = [('cb',w.DWORD),('faults',w.DWORD)] + [(n,c.c_size_t) for n in
        ('peak_working','working','peak_paged','paged','peak_nonpaged','nonpaged','pagefile','peak_pagefile','private')]

kernel = c.WinDLL('kernel32', use_last_error=True)
psapi = c.WinDLL('psapi', use_last_error=True)
kernel.OpenProcess.argtypes = [w.DWORD,w.BOOL,w.DWORD]
kernel.OpenProcess.restype = w.HANDLE
kernel.CloseHandle.argtypes = [w.HANDLE]
kernel.TerminateProcess.argtypes = [w.HANDLE,w.UINT]
kernel.WaitForSingleObject.argtypes = [w.HANDLE,w.DWORD]
kernel.GetExitCodeProcess.argtypes = [w.HANDLE,c.POINTER(w.DWORD)]
kernel.GlobalMemoryStatusEx.argtypes = [c.POINTER(MemoryStatus)]
psapi.GetProcessMemoryInfo.argtypes = [w.HANDLE,c.POINTER(ProcessMemory),w.DWORD]

def available():
    s = MemoryStatus()
    s.length = c.sizeof(s)
    if not kernel.GlobalMemoryStatusEx(c.byref(s)):
        raise c.WinError(c.get_last_error())
    return s.avail_phys

def write_json(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, indent=2), encoding='utf-8')
    temporary.replace(path)


def read_handshake(path, deadline):
    # Windows scanners/rename can briefly deny an otherwise readable new file.
    # Retry the same operation/permissions only; preserve the error if persistent.
    while True:
        try:
            return json.loads(path.read_text(encoding='utf-8'))
        except PermissionError:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.02)


def worker_handshake():
    """Per-run atomic handshake; cannot attach to a previous run's PID."""
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-dir', required=True)
    parser.add_argument('--token', required=True)
    args, rest = parser.parse_known_args()
    out = Path(args.run_dir).resolve()
    if out.parent not in (RUNS.resolve(), (ROOT/'reports/task006').resolve()) or out.name != args.token:
        raise ValueError('Invalid run directory/token')
    write_json(out/'worker.json', {'pid': os.getpid(), 'token': args.token})
    deadline = time.monotonic() + 10
    while not (out/'ready.json').exists():
        if time.monotonic() > deadline:
            raise RuntimeError('Watchdog handshake timeout')
        time.sleep(0.01)
    if read_handshake(out/'ready.json', deadline)['token'] != args.token:
        raise RuntimeError('Handshake token mismatch')
    return out, rest


def worker_exit(handle):
    state = kernel.WaitForSingleObject(handle, 0)
    if state == 258:  # WAIT_TIMEOUT: still running
        return None
    if state != 0:
        raise c.WinError(c.get_last_error())
    code = w.DWORD()
    if not kernel.GetExitCodeProcess(handle, c.byref(code)):
        raise c.WinError(c.get_last_error())
    return code.value


def run(worker=None, worker_args=(), timeout=120, memory_limit=LIMIT, min_available=LIMIT,
        run_group='harness-maintenance001', required_reports=None):
    if run_group not in ('harness-maintenance001', 'task006'):
        raise ValueError('Unsupported report group')
    token = uuid.uuid4().hex
    out = ROOT/'reports'/run_group/token
    out.mkdir(parents=True, exist_ok=False)
    write_json(out/'monitor.json', {'run_id': token, 'reason': 'running', 'reports_complete': False})
    started = time.monotonic()
    peak_working = peak_private = 0
    before = minimum = None
    reason = 'monitor_failure'
    p = handle = worker_pid = worker_code = None
    cleanup_errors = []
    diagnostic = None
    is_inspection = worker is None
    worker = worker or ROOT/'scripts/inspect_assets.py'
    with (out/'stdout.log').open('w',encoding='utf-8') as stdout, (out/'stderr.log').open('w',encoding='utf-8') as stderr:
        try:
            before = minimum = available()
            if before < min_available:
                reason = 'available_memory_limit'
                raise RuntimeError('Insufficient available RAM before launch')
            p = subprocess.Popen([sys.executable,'-I','-B',str(worker), '--run-dir',str(out),'--token',token,*worker_args],
                                 cwd=ROOT,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW)
            while not (out/'worker.json').exists():
                if p.poll() is not None:
                    reason = 'worker_start_failure'
                    raise RuntimeError('Worker did not provide its PID')
                if time.monotonic()-started >= min(timeout,10):
                    reason = 'handshake_timeout'
                    raise RuntimeError('Worker handshake timed out; worker PID unavailable')
                time.sleep(0.01)
            handshake = read_handshake(out/'worker.json', started + min(timeout,10))
            if handshake['token'] != token:
                raise RuntimeError('Handshake token mismatch')
            worker_pid = int(handshake['pid'])
            handle = kernel.OpenProcess(0x100000 | 0x0400 | 0x0010 | 0x0001,False,worker_pid)
            if not handle:
                raise c.WinError(c.get_last_error())
            write_json(out/'ready.json', {'token': token})
            reason = 'completed'
            while worker_exit(handle) is None:
                if p.poll() is not None:
                    if worker_exit(handle) is None:
                        reason = 'launcher_exited_before_worker'
                    break
                m = ProcessMemory()
                m.cb = c.sizeof(m)
                if not psapi.GetProcessMemoryInfo(handle,c.byref(m),m.cb):
                    if worker_exit(handle) is not None:
                        break
                    raise c.WinError(c.get_last_error())
                peak_working = max(peak_working,m.peak_working)
                peak_private = max(peak_private,m.private)
                minimum = min(minimum,available())
                if time.monotonic()-started >= timeout:
                    reason = 'timeout'
                elif max(m.working,m.private) >= memory_limit:
                    reason = 'process_memory_limit'
                elif minimum < min_available:
                    reason = 'available_memory_limit'
                if reason != 'completed':
                    break
                time.sleep(0.05)
            if reason == 'completed':
                worker_code = worker_exit(handle)
                if worker_code != 0:
                    reason = 'worker_failed'
                try:
                    launcher_code = p.wait(timeout=3)
                    if launcher_code != 0 and reason == 'completed':
                        reason = 'launcher_failed'
                except subprocess.TimeoutExpired:
                    reason = 'launcher_exit_timeout'
        except Exception as exc:
            if reason == 'completed':
                reason = 'monitor_failure'
            diagnostic = f'{type(exc).__name__}: {exc}'
        finally:
            # Clean up the real interpreter even if the launcher has already exited.
            if handle:
                try:
                    if worker_exit(handle) is None:
                        if not kernel.TerminateProcess(handle,1) and worker_exit(handle) is None:
                            raise c.WinError(c.get_last_error())
                        if kernel.WaitForSingleObject(handle,3000) != 0:
                            raise RuntimeError('Worker termination wait failed')
                    worker_code = worker_exit(handle)
                except Exception as exc:
                    cleanup_errors.append(f'worker: {exc}')
            if p is not None:
                try:
                    if p.poll() is None:
                        p.kill()
                    p.wait(timeout=3)
                except Exception as exc:
                    cleanup_errors.append(f'launcher: {exc}')
            if p is not None and handle is None and worker_pid is None:
                cleanup_errors.append('Worker identity unavailable; descendant cleanup not verified')
            if handle:
                if not kernel.CloseHandle(handle):
                    cleanup_errors.append('CloseHandle failed')
            if cleanup_errors:
                diagnostic = f'{reason}; {diagnostic or ""}'
                reason = 'cleanup_failed'
            required = required_reports if required_reports is not None else (('summary.json','objects.json','references.json','appearance-evidence.json','externals.json','fields.json','errors.json') if is_inspection else ())
            if reason == 'completed' and any(not (out/name).is_file() for name in required):
                reason = 'incomplete_reports'
            success = reason == 'completed' and worker_code == 0 and p is not None and p.returncode == 0
            result = dict(run_id=token,reason=reason,exit_code=p.returncode if p else None,
                worker_exit_code=worker_code,seconds=time.monotonic()-started,
                worker_pid=worker_pid,launcher_pid=p.pid if p else None,
                peak_working_bytes=peak_working,peak_sampled_private_bytes=peak_private,
                available_before_bytes=before,minimum_sampled_available_bytes=minimum,
                timeout_seconds=timeout,memory_limit_bytes=memory_limit,poll_seconds=0.05,
                cleanup_errors=cleanup_errors,diagnostic=diagnostic,reports_complete=success,
                report_hashes={name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in required} if success else {},
                note='Unique run directory; only reports_complete=true marks a successful run; sampled limits may overshoot')
            write_json(out/'monitor.json', result)
            print(json.dumps(result))
    return out, result


def main():
    if sys.argv[1:] == ['--task006']:
        _, result = run(ROOT/'scripts/inspect_crossfile.py', run_group='task006',
            required_reports=('summary.json','monoscripts.json','mapping.json','appearance.json','local-graph.json','errors.json'))
    elif not sys.argv[1:]:
        _, result = run()
    else:
        raise SystemExit('Usage: run_inspection.py [--task006]')
    if not result['reports_complete']:
        raise SystemExit(1)

if __name__ == '__main__':
    main()
