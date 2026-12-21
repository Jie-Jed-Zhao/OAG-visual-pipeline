"""Re-run legacy QA in fresh processes. Only new evidence is eligible for preparation."""
import hashlib,json,runpy,sys,uuid,subprocess,shutil
from pathlib import Path
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'artifacts/task042'
JOBS=((39,'review'),(39,'combat'),(39,'audit'),(40,'review'),(40,'combat'),(40,'isolate'))
VISUALS=('decision','split','scale','b3','b4')
def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def read(path):return json.loads(path.read_text('utf-8-sig'))
def check(condition,message):
    if not condition:raise ValueError(message)
def inputs(folder):
    build=folder/'build.json'
    files=read(build)['files']
    result={'build':sha(build)}
    for field,name in [('candidate',folder.name),('before','task036' if folder.name=='task039' else 'task039')]:
        actual={n:sha(folder.parent/name/'package'/n) for n in files}
        check(actual=={n:v[field] for n,v in files.items()},'Package mismatch '+name)
        result[field]=actual
    return result

def run_one(i,kind,run):
    check(__debug__ and (i,kind) in JOBS,'Unsupported validation')
    folder=ROOT/f'artifacts/task{i:03}'
    identity=inputs(folder)
    dest=run/f'{i}-{kind}'
    check(not dest.exists(),'Existing evidence must be preserved')
    work=run/('pending-'+uuid.uuid4().hex)
    work.mkdir()
    shutil.copyfile(folder/'build.json',work/'build.json')
    if kind=='audit':
        for dep in ('review','combat'):
            result=evidence(folder,identity['candidate'],identity['before'],dep,run)
            (work/(dep+'.json')).write_text(json.dumps(result),encoding='utf8')
    # Redirect both the script output and the sheet() function's defining module.
    if i==39:
        import task039_base as renderer
    else:
        import task040_study as renderer
    renderer.out=work
    runpy.run_path(str(ROOT/f'scripts/task{i:03}_{kind}.py'),run_name='__main__')
    check(inputs(folder)==identity and sha(work/'build.json')==identity['build'],'Inputs changed during QA')
    path=work/('undo-check.json' if kind=='isolate' else kind+'.json')
    data=read(path)
    if kind=='audit':
        check(data['restored']==identity['before'],'Unexpected rollback result')
    data['binding']=dict(task=i,kind=kind,utc=datetime.now(timezone.utc).isoformat(),**identity,
                         images={p.stem:sha(p) for p in work.glob('*.png')})
    (work/'bound.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    work.rename(dest)

def validate(data,i,kind,build_hash,expected,parent):
    binding=data.get('binding',{})
    for k,v in dict(task=i,kind=kind,build=build_hash,candidate=expected,before=parent).items():
        check(binding.get(k)==v,f'{i} {kind} missing or stale {k}')

def evidence(folder,expected,parent,kind,run):
    i=int(folder.name[-3:])
    work=run/f'{i}-{kind}'
    data=read(work/'bound.json')
    validate(data,i,kind,sha(folder/'build.json'),expected,parent)
    if kind=='audit':
        check(data.get('restored')==parent,'Rollback parent mismatch')
        files=read(folder/'build.json')['files']
        for n in ('sharedassets2.assets','sharedassets2.assets.resS'):
            check(files[n].get('undo')==sha(folder/(n+'.undo')),'Missing or changed rollback delta')
    for name,h in data['binding']['images'].items():
        check(sha(work/(name+'.png'))==h,'Changed verification image')
    return data

def current():
    return BASE/uuid.UUID(read(BASE/'latest.json')['run']).hex
if __name__=='__main__':
    if len(sys.argv)==1:
        run=BASE/uuid.uuid4().hex
        run.mkdir(parents=True)
        for i,kind in JOBS:
            subprocess.run([sys.executable,'-B',__file__,str(i),kind,run.name],cwd=ROOT,check=True)
        pointer=run/'publish.json'
        pointer.write_text(json.dumps({'run':run.name}),encoding='utf8')
        pointer.replace(BASE/'latest.json')
        print(run.name)
    elif sys.argv[1:]==['--audit-only']:
        run_one(39,'audit',current())
    else:
        run_one(int(sys.argv[1]),sys.argv[2],BASE/uuid.UUID(sys.argv[3]).hex)
