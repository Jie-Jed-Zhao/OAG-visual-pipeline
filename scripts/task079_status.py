"""Small phase manifest. 'check' is read-only."""
from pathlib import Path
import json,sys,datetime,hashlib,subprocess
assert __debug__
root=Path('artifacts/task079');out=Path('reports/task079');status=out/'resume.json'
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text('utf-8-sig'))
def check(paths):
    for p,h in paths.items():assert sha(p)==h,p
def update(mode):
    assert Path.cwd()==Path(r'__WORK_VOLUME__\OAG-Workspace')
    for p in (out,root,root/'package',root/'review',Path('artifacts/task076/package'),Path('docs'),Path('scripts')):
        for d in [p,*p.parents]:
            if d==Path('.'):break
            assert not (d.is_symlink() or d.is_junction()),d
    if status.exists():assert status.is_file() and not status.is_symlink() and status.stat().st_nlink==1
    pre=read(out/'preflight.json')
    assert pre['parent']=='1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
    assert subprocess.check_output(['git','--no-optional-locks','rev-parse','HEAD'],text=True).strip()=='3b1787b7365a70cb5a320069c6beac8d20441baa'
    old=read(status) if status.exists() else {}
    if old:
        assert old['task']=='Task079' and old['parent']==pre['parent']
        check(old['inputs']);check(old['outputs'])
        if 'package' in old['completed']:
            for folder in [Path('artifacts/task076/package'),root/'package']:
                assert set(p.name for p in folder.iterdir())==set(pre['files'])
                for p in folder.iterdir():
                    assert not p.is_symlink() and p.is_file() and p.stat().st_nlink==1,p
    if mode=='check':
        assert old
        print(old['validation'],len(old['inputs']),len(old['outputs']),old['next']);return
    assert 'review' not in old.get('completed',[]),'handoff finalized'
    stages=['preflight','art','package','verification','review']
    done=stages[:stages.index(mode)+1]
    assert done[:len(old.get('completed',[]))]==old.get('completed',[])
    base=Path('artifacts/task076/package')
    inp={str(base/n):h for n,h in pre['files'].items()}
    for p in ['AGENTS.md','docs/current-state.md','docs/checkpoint-018.md','docs/task078.md','docs/class-art-production-guide.md','artifacts/task078/review/fixed.png','artifacts/task078/review/img/pose_9040.png','reports/task078/assembly.json','reports/task078/replicas.json','reports/task078/display.json']:
        inp[str(Path(p))]=sha(p)
    inp.update(pre['inputs']);check(inp)
    if mode=='review':
        from task079_package import check as strict_path
        for n in ['reference','verification']:
            for path,h in read(out/(n+'.json'))['inputs'].items():
                p=Path(path)
                assert sha(strict_path(p))==h
                if not p.is_relative_to(out):
                    assert inp.setdefault(str(p),h)==h
        for p in [out,root,root/'review',Path('docs'),Path('scripts')]:strict_path(p,True)
        strict_path(status)
    assert sha(root/'source.png')==pre['sourceSHA256']
    files=[out/'preflight.json',root/'source.png']
    if 'art' in done:files.extend([root/'selected.png',root/'study.png',out/'art.json',Path('scripts/task079_art.py')])
    if 'package' in done:files.extend([out/'allowlist.json',out/'build.json',*sorted((root/'package').iterdir())])
    if 'verification'in done:files.extend([out/'verification.json',root/'review/reloaded.png'])
    if 'review'in done:files.extend([Path('docs/task079.md'),root/'review/index.html',*Path('scripts').glob('task079_*.py')])
    files.extend(p for p in [*root.rglob('*'),*out.rglob('*')] if p.is_file() and p!=status and not p.name.endswith('.tmp') and (mode=='review' or 'package' not in p.parts))
    hashes={str(p):sha(p) for p in sorted(set(files))}
    if mode=='review':
        for p in set(files):strict_path(p)
    py=r'.\.venv\Scripts\python.exe -B -X utf8 scripts\task079_'
    cmds=dict(preflight='package.py preflight',art='art.py select',package='package.py build',verification='verify.py',review='review.py')
    todo=stages[len(done):]
    commands={s:py+cmds[s] for s in stages}
    now=datetime.datetime.now(datetime.timezone.utc)
    times=old.get('timesUTC',{});times[mode]=now.isoformat()
    data=dict(task='Task079',target='S2:9040/10724/1562/400',head=pre['head'],parent=pre['parent'],inputs=inp,outputs=hashes,completed=done,remaining=todo,validation=mode+' complete',next=commands[todo[0]] if todo else py+'status.py check',commands=commands,phaseRecord=py+'status.py <completed phase>',timesUTC=times,startUTC='2026-12-27T09:44:03+00:00',elapsedSeconds=round((now-datetime.datetime.fromisoformat('2026-12-27T09:44:03+00:00')).total_seconds()),instructions='先以 status.py check 在项目根目录核全部已记录输入和输出。仅续作首个未完成步骤。未记录的已有文件先核归属，严禁覆盖未知材料。已存在完整候选时只复验，禁止二次构建。保留严格路径解析。审图页及文档须人工核对。')
    if mode=='review':
        v=read(out/'verification.json')
        assert v['status']=='OFFLINE_VERIFIED' and v['identity']==read(out/'review.json')['candidate']
        assert v['parentIdentity']==v['recovery']['identity']==pre['parent']
        assert v['recovery']['parentHashes']==pre['files']
        assert all(hashes[str(root/'package'/n)]==h for n,h in v['files'].items())
        assert hashes[str(root/'review/index.html')]==read(out/'review.json')['index']
        data.update(candidate=v['identity'],validation=v['status'],art=v['human'],runtime=v['runtime'],
                    pending=['Human art review','Mira independent review'],referenceCommand=py+'reference.py',
                    resume=py+'status.py check',next='本次离线工作完成。仅交接审阅，CP018 仍为正式基线。')
    assert not status.is_symlink() and not status.with_suffix('.tmp').exists()
    with status.with_suffix('.tmp').open('x',encoding='utf8') as f:json.dump(data,f,ensure_ascii=False,indent=2)
    status.with_suffix('.tmp').replace(status)
    print(mode,len(inp),len(hashes),data['elapsedSeconds'])
if __name__=='__main__':update(sys.argv[1])
