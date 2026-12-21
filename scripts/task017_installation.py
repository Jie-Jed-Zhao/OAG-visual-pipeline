"""Task017 fixed-target deployment/recovery. No save writes, no game launch.
Modes: check (read only), deploy, restore. restore is independently runnable.
"""
import argparse,ctypes as c,hashlib,json,os,shutil,sys,uuid
from ctypes import wintypes as w
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REP=ROOT/'reports/task017'; ART=ROOT/'artifacts/task017'
GAME=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
TARGET=GAME/'sharedassets2.assets.resS'; ASSETS=GAME/'sharedassets2.assets'
CANDIDATE=ROOT/'artifacts/task016/package/sharedassets2.assets.resS'
BACKUP=ART/'install-backup/sharedassets2.assets.resS'
ORIGINAL='a8ea7ec8feb9f6817ee977d7208079ed2e48a72795d901054a0753b9b4edc862'
PATCHED='e3ebe7388eaf4f8cdc4bc71ab3707a74e10a1ad438d3d763f086142944c4116a'
COMPANION='9e41da63b17a6536a1e7f8e1c3a74fff37efd0bd6554aae586fde7604405a285'
SIZE=451186736
SAVE=Path.home()/'AppData/LocalLow/TheGreenGuy/Our Adventuring Guild'
def cloud_folder():
    account=os.environ.get('OAG_STEAM_USERDATA_ID','')
    if not (account.isascii() and account.isdecimal()):
        raise RuntimeError('Legacy cloud checks require OAG_STEAM_USERDATA_ID')
    return Path(r'__GAME_VOLUME__\Steam\userdata')/account/'2026000'

def __getattr__(name):
    # Legacy callers import CLOUD. The shared replacement path needs no account ID.
    if name=='CLOUD':return cloud_folder()
    raise AttributeError(name)
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
class ProcessEntry(c.Structure):
    _fields_=[('dwSize',w.DWORD),('cntUsage',w.DWORD),('th32ProcessID',w.DWORD),('th32DefaultHeapID',c.c_size_t),
              ('th32ModuleID',w.DWORD),('cntThreads',w.DWORD),('th32ParentProcessID',w.DWORD),('pcPriClassBase',w.LONG),('dwFlags',w.DWORD),('szExeFile',w.WCHAR*260)]
def processes():
    k=c.WinDLL('kernel32',use_last_error=True)
    k.CreateToolhelp32Snapshot.argtypes=[w.DWORD,w.DWORD];k.CreateToolhelp32Snapshot.restype=w.HANDLE
    k.Process32FirstW.argtypes=[w.HANDLE,c.POINTER(ProcessEntry)];k.Process32NextW.argtypes=[w.HANDLE,c.POINTER(ProcessEntry)]
    k.CloseHandle.argtypes=[w.HANDLE]
    handle=k.CreateToolhelp32Snapshot(2,0)
    if handle==c.c_void_p(-1).value:raise c.WinError(c.get_last_error())
    entry=ProcessEntry();entry.dwSize=c.sizeof(entry);found=[];total=0
    try:
        ok=k.Process32FirstW(handle,c.byref(entry))
        if not ok:raise c.WinError(c.get_last_error())
        while ok:
            total+=1;name=entry.szExeFile.lower()
            if name in ('our adventuring guild.exe','unitycrashhandler64.exe','steam.exe','steamwebhelper.exe','gameoverlayui.exe','steamservice.exe'):
                found.append({'name':name,'pid':entry.th32ProcessID})
            ok=k.Process32NextW(handle,c.byref(entry))
        if c.get_last_error()!=18:raise c.WinError(c.get_last_error())
    finally:k.CloseHandle(handle)
    if total<10:raise RuntimeError('Process enumeration appears incomplete')
    return found
def closed():
    p=processes();blocking=[x for x in p if x['name']!='steamservice.exe']
    if blocking:raise RuntimeError('Game/Steam still running: '+str(blocking))
    return p
def no_reparse(path):
    for p in [path,*path.parents]:
        if p.exists() and (p.is_symlink() or os.path.isjunction(p) or p.stat().st_file_attributes & 0x400):
            raise RuntimeError('Reparse point prohibited: '+str(p))
def verify_backups():
    m=json.loads((REP/'backup-manifest.json').read_text(encoding='utf-8'))
    for row in m['files']:
        dst=(ROOT/row['backup']).resolve();dst.relative_to(ART.resolve());no_reparse(dst)
        if digest(dst)!=row['sha256']:raise RuntimeError('Backup mismatch: '+str(dst))
    registry_backup=(ROOT/m['game_registry_backup']).resolve();registry_backup.relative_to(ART.resolve());no_reparse(registry_backup)
    if digest(registry_backup)!=m['game_registry_backup_sha256']:raise RuntimeError('Game settings backup mismatch')
    if digest(BACKUP)!=ORIGINAL:raise RuntimeError('Installation backup mismatch')
    return m
def verify_live_saves(m):
    for row in m['files']:
        if row['group'] in ('save','cloud'):
            src=Path(row['source'])
            if not src.exists() or digest(src)!=row['sha256']:raise RuntimeError('Save/cloud changed after backup: '+str(src))
    # Detect new files too; no save mutations are performed.
    for group,folder in [('save',SAVE),('cloud',cloud_folder())]:
        current={str(p) for p in folder.rglob('*') if p.is_file()}
        expected={x['source'] for x in m['files'] if x['group']==group}
        if current!=expected:raise RuntimeError('Save/cloud inventory changed after backup')
def warn_io(label,exc):
    try:print(f'WARNING {label}: {exc}',file=sys.stderr)
    except (OSError,ValueError):pass

def replace(source,expected_before,expected_after,mode):
    closed();no_reparse(TARGET);no_reparse(source)
    if digest(TARGET)!=expected_before:raise RuntimeError('Unexpected installed hash')
    if digest(source)!=expected_after:raise RuntimeError('Source hash mismatch')
    if digest(ASSETS)!=COMPANION:raise RuntimeError('Companion assets changed')
    if shutil.disk_usage(GAME).free<2*SIZE+256*1024*1024:raise RuntimeError('Insufficient D: free space')
    tmp=GAME/(TARGET.name+'.task017-'+mode+'-'+uuid.uuid4().hex+'.tmp')
    event={'time_utc':datetime.now(timezone.utc).isoformat(),'mode':mode,'target':str(TARGET),'temporary_file':str(tmp),'before_sha256':expected_before,'source':str(source)}
    log=REP/(mode+'-'+uuid.uuid4().hex+'.json')
    try:
        with source.open('rb') as f,tmp.open('xb') as g:shutil.copyfileobj(f,g,4*1024*1024)
        if tmp.stat().st_size!=SIZE or digest(tmp)!=expected_after:raise RuntimeError('Temporary copy failed verification')
        closed()
        if digest(TARGET)!=expected_before or digest(ASSETS)!=COMPANION:raise RuntimeError('Installation changed during preparation')
        k=c.WinDLL('kernel32',use_last_error=True)
        k.ReplaceFileW.argtypes=[w.LPCWSTR,w.LPCWSTR,w.LPCWSTR,w.DWORD,c.c_void_p,c.c_void_p];k.ReplaceFileW.restype=w.BOOL
        if not k.ReplaceFileW(str(TARGET),str(tmp),None,0,None,None):raise c.WinError(c.get_last_error())
        event['after_sha256']=digest(TARGET);event['companion_sha256']=digest(ASSETS)
        if event['after_sha256']!=expected_after or event['companion_sha256']!=COMPANION:raise RuntimeError('Post-replacement verification failed; DO NOT START GAME')
        event['status']='VERIFIED';event['temporary_consumed']=not tmp.exists()
    except Exception as ex:
        event['status']='ERROR';event['error']=str(ex)
        try:event['observed_target_sha256']=digest(TARGET) if TARGET.exists() else None
        except OSError as diagnostic:warn_io('target inspection failed',diagnostic)
        # Only clean this invocation's unconsumed temporary file. Never remove the target.
        try:
            if tmp.exists():tmp.unlink();event['temporary_removed']=True
        except OSError as cleanup:warn_io('temporary file cleanup failed',cleanup)
        raise
    finally:
        try:log.write_text(json.dumps(event,indent=2),encoding='utf-8')
        except OSError as exc:
            event['log_error']=str(exc)
            warn_io(f"{mode} {TARGET.name} {event.get('status','INTERRUPTED')} log failed",exc)
        try:print(json.dumps(event))
        except (OSError,ValueError) as exc:warn_io('event output failed',exc)
    return event
def main():
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['check','deploy','restore']);args=ap.parse_args()
    p=closed()
    for x in (TARGET,ASSETS,BACKUP,CANDIDATE):no_reparse(x)
    m=verify_backups();installed=digest(TARGET)
    if digest(ASSETS)!=COMPANION:raise RuntimeError('Companion assets mismatch; stop')
    if args.mode=='check':
        verify_live_saves(m)
        result={'processes':p,'installed_sha256':installed,'candidate_sha256':digest(CANDIDATE),'backup_sha256':digest(BACKUP),
                'companion_sha256':digest(ASSETS),'disk_free_bytes':{d:shutil.disk_usage(d).free for d in ('__GAME_VOLUME__/','__WORK_VOLUME__/')},'backup_and_live_save_match':True}
        if installed!=ORIGINAL or result['candidate_sha256']!=PATCHED:raise RuntimeError('Pre-deployment identity mismatch')
        if min(result['disk_free_bytes'].values())<2*SIZE+256*1024*1024:raise RuntimeError('Insufficient free space')
        with (REP/'preflight.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
        print(json.dumps(result));return
    if args.mode=='deploy':
        verify_live_saves(m)
        if not (REP/'preflight.json').exists() or not (REP/'RECOVERY.md').exists() or not (ART/'RESTORE_ORIGINAL.cmd').exists():raise RuntimeError('Recovery preparation incomplete')
        try:replace(CANDIDATE,ORIGINAL,PATCHED,'deploy')
        except Exception:
            # If a completed replacement is known to be installed, attempt verified recovery.
            if TARGET.exists() and digest(TARGET)==PATCHED and digest(ASSETS)==COMPANION:
                replace(BACKUP,PATCHED,ORIGINAL,'automatic-restore-after-error')
            raise
    else:
        if installed==ORIGINAL:
            print('ALREADY ORIGINAL; companion verified. No installation change.');return
        if installed!=PATCHED:raise RuntimeError('Unknown installation version. Stop; do not overwrite.')
        replace(BACKUP,PATCHED,ORIGINAL,'restore')
if __name__=='__main__':main()
