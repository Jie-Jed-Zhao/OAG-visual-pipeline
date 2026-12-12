"""Independent Task020 recovery. Default checks only; --restore writes ONE file.
Run --restore only after explicit installation authorization and game/Steam exit.
Uses verified Task017 process enumeration and Windows ReplaceFile mechanism.
"""
import argparse,ctypes,hashlib,importlib.util,json,os,shutil,uuid
from ctypes import wintypes
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--restore',action='store_true');args=ap.parse_args()
m=json.loads((ROOT/'reports/task020/deployment-proposal.json').read_text('utf-8'))
target=Path(m['target']);backup=Path(m['backup']);companion=Path(m['companion'])
assert target==Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data\sharedassets2.assets.resS')
assert backup.resolve()==(ROOT/'artifacts/task020/install-backup/sharedassets2.assets.resS').resolve()
spec=importlib.util.spec_from_file_location('prior',ROOT/'scripts/task017_installation.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
prior.closed();prior.no_reparse(target);prior.no_reparse(backup)
assert prior.digest(backup)==m['original_sha256']
assert prior.digest(companion)==m['companion_sha256']
current=prior.digest(target);assert current in (m['original_sha256'],m['candidate_sha256']),'Unknown installed version: stop'
if not args.restore or current==m['original_sha256']:
    print(json.dumps({'installation_sha256':current,'backup_verified':True,'already_original':current==m['original_sha256'],'write_performed':False}))
else:
    assert shutil.disk_usage(target.parent).free>m['bytes']+64*1024*1024
    temp=target.with_name(target.name+'.task020-restore-'+uuid.uuid4().hex+'.tmp')
    with backup.open('rb') as f,temp.open('xb') as g:shutil.copyfileobj(f,g,4194304)
    assert prior.digest(temp)==m['original_sha256'];prior.closed()
    assert prior.digest(target)==m['candidate_sha256'] and prior.digest(companion)==m['companion_sha256']
    k=ctypes.WinDLL('kernel32',use_last_error=True)
    k.ReplaceFileW.argtypes=[wintypes.LPCWSTR,wintypes.LPCWSTR,wintypes.LPCWSTR,wintypes.DWORD,ctypes.c_void_p,ctypes.c_void_p];k.ReplaceFileW.restype=wintypes.BOOL
    if not k.ReplaceFileW(str(target),str(temp),None,0,None,None):raise ctypes.WinError(ctypes.get_last_error())
    assert prior.digest(target)==m['original_sha256'] and prior.digest(companion)==m['companion_sha256']
    print('RESTORED: original stream and companion hashes verified. No save restoration performed.')
