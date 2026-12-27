"""CP019 private local verification. Read-only. Use the project Python with -B.
No installation entry point, save access, historical CLI or disk rollback.
"""
import gc
import hashlib
import json
from pathlib import Path
import stat
import subprocess
import sys

ROOT = Path(r'__WORK_VOLUME__\OAG-Workspace')
GAME = Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
PARENT = '3b1787b7365a70cb5a320069c6beac8d20441baa'
CP = '1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
MID = 'dcdcd42fffc63b70f9d00eeca0c7704006949d67d94efa60065dce8d7af185ff'
FINAL = '2f10ec67103266f8c3bd6ac2093641a951f3d9834fdf629a3f7458d603854d0e'
ORIGINAL = '829982a70ad1493216c8a690e642e90e9f741f89e5424a300f197f783db9335c'
DEPLOY = 'deploy-83b952095480430890e72497fbd7f4c2'
RESTORE = 'restore-5c2efe039efe4e5884f0c154de5441d7'
EVIDENCE = 'reports/checkpoint019/evidence.json'
HISTORY = Path('artifacts/task083')
REPORT = Path('reports/task083')
PACKS = {k: Path(f'artifacts/task{k}/package') for k in ('076', '081', '082')}
if not __debug__ or not sys.dont_write_bytecode or Path.cwd()!=ROOT or Path(sys.executable)!=ROOT/'.venv/Scripts/python.exe':
    raise RuntimeError('Run .venv Python -B without optimization in the original workspace')


def safe(path, directory=False):
    p = ROOT/path
    assert '..' not in p.parts and (p.is_relative_to(ROOT) or p.is_relative_to(GAME)), p
    for q in [*reversed(p.parents), p]:
        s = q.lstat()
        assert not s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT and q.resolve(strict=True)==q, q
        if q!=p or directory:
            assert stat.S_ISDIR(s.st_mode), q
        else:
            assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_ino, p
    return p


def token(path):
    s = safe(path).stat()
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns


def sha(path):
    before = token(path)
    with (ROOT/path).open('rb') as f:
        value = hashlib.file_digest(f, 'sha256').hexdigest()
    assert token(path)==before, path
    return value


def read(path):
    return json.loads(safe(path).read_bytes())


def git(*args):
    return subprocess.check_output(['git','--no-optional-locks',*args]).decode('utf8').strip()


def check_history():
    assert sha('scripts/task079_verify.py')=='0697864515d65c19cbed7e0cedb4a72fe93aa9422fca5a262ce843943458c585'
    assert sha('scripts/task082_base.py')=='3003b735bcbfa35310cdcc06892039923aaf8e7ad3d038625f55cdec65b47baa'
    # Only the package reader, mesh decoder and block checker are used.
    import task082_base as b
    assert safe(b.__file__)==ROOT/'scripts/task082_base.py'
    assert safe(b.v.__file__)==ROOT/'scripts/task079_verify.py'
    assert (b.HEAD,b.CP,b.PARENT)==(PARENT,CP,MID)
    assert sha('reports/checkpoint018/evidence.json')=='409827e0da7ffb2768fa9539a4664167f1681d77607f58d6bddca4ba0ae11701'
    cp=read('reports/checkpoint018/evidence.json')['verified']
    c=cp['coverage']
    assert c['general']['general']=='98/98' and len(c['separateBald'])==3
    assert c['classRecords']==27 and c['static']==c['battle']==54 and len(c['attachments'])==4
    assert c['weapons']['independentSprites']==162 and cp['identitySHA256']==CP
    return b,cp


def snapshot(b,cp):
    names=b.v.names
    assert len(names)==6 and b.stream==names[-1]
    paths={}
    for k,folder in PACKS.items():
        assert sorted(p.name for p in safe(folder,True).iterdir())==names, k
        paths[k]={n:folder/n for n in names}
    paths['original']={n:Path('artifacts/task069/original' if n=='resources.assets'
                             else 'artifacts/task029/installation/original')/n for n in names}
    paths['installed']={n:GAME/n for n in names}
    assert cp['destination']==str(GAME)
    assert cp['originalSources']=={n:str(ROOT/p) for n,p in paths['original'].items()}
    assert not [p for p in safe(GAME,True).iterdir() if p.name.lower().endswith('.tmp')]
    ids={p:token(p) for group in paths.values() for p in group.values()}
    assert len({val[:2] for val in ids.values()})==30
    for n in names:
        assert len({ids[group[n]][2] for group in paths.values()})==1, n
    maps={k:{n:sha(p) for n,p in group.items()} for k,group in paths.items()}
    assert maps['installed']==maps['original']==cp['originalSHA256']
    assert maps['076']==cp['fullPackage']
    expected={'076':CP,'081':MID,'082':FINAL,'installed':ORIGINAL,'original':ORIGINAL}
    assert {k:b.identity(v) for k,v in maps.items()}==expected
    for k in ('081','082'):
        assert [n for n in names if maps[k][n]!=maps['076'][n]]==[b.stream]
    assert all(token(p)==val for p,val in ids.items())
    return maps,ids


def stage_records(b,maps):
    assert sha(HISTORY/'recovery.json')=='7c9d5fe3ec3b71a983d57088c4eedb49941758a2e90ea9fe2031876981782e98'
    assert sha(REPORT/'stageB.json')=='99e43d194f80fbc9cf30f386c10949a2440d8a7e10c635b3f96432a27f9f371a'
    m=read(HISTORY/'recovery.json')
    stage=read(REPORT/'stageB.json')
    hand=read(REPORT/'handoff.json')
    human=read(REPORT/'runtime-acceptance.json')
    deployment=read(HISTORY/'deployment.json')
    assert deployment['operation']==hand['operation']==human['deployment']==stage['deployment']==DEPLOY
    assert hand['runtime']==human['historicalStageA']['status']=='RUNTIME_NOT_TESTED'
    assert human['verdict']=='ACCEPTED' and human['artIdentity']==FINAL
    assert human['offline']==dict(people=5,portraits=6,verdict='ACCEPTED')
    assert stage['operation']==RESTORE and stage['status']=='ORIGINAL_A_VERIFIED' and stage['commit']==PARENT
    assert not stage['installationOperationsPending'] and not stage['staged']
    assert stage['saves']['unchanged'] and stage['saves']['checks']==['preflight','after','independent readback']
    assert m['original']==maps['original'] and m['candidate']==maps['082'] and m['names']==b.v.names
    assert all(sha(Path('scripts')/name)==value for name,value in m['tools'].items())
    assert {p.name for p in safe(HISTORY,True).iterdir() if p.name.startswith(('deploy-','restore-','safety-'))}=={DEPLOY,RESTORE}
    assert stage['manifest']['sha256']==hand['manifest']==sha(HISTORY/'recovery.json')
    assert human['historicalStageA']['handoff']['sha256']==sha(REPORT/'handoff.json')
    assert stage['runtime']['sha256']==sha(REPORT/'runtime-acceptance.json')
    hist=[HISTORY/'recovery.json',HISTORY/'deployment.json']+[REPORT/(n+'.json') for n in
          ('initial','source','evidence','stageA','handoff','rehearsal')]
    previous=None
    results={}
    without_time=lambda obj:{k:v for k,v in obj.items() if k!='utc'}
    for action,name,old,goal in [('deploy',DEPLOY,'original','082'),('restore',RESTORE,'082','original')]:
        run=HISTORY/name
        pre,op,complete,after,rb,res=[read(run/(k+'.json')) for k in
            ('preflight','operation','complete','after','readback','result')]
        tool=REPORT/('stageA.json' if name==DEPLOY else name+'.json')
        assert without_time(read(tool))==without_time(res)
        assert name==pre['operation']==op['operation']==rb['operation']==res['operation']
        assert res['status']==('STAGE_A_VERIFIED' if name==DEPLOY else 'ORIGINAL_A_VERIFIED')
        assert op['manifest']==res['manifest']==rb['manifest']==pre['manifest']==hand['manifest']
        assert op['folder']==str(GAME) and op['preflight']==sha(run/'preflight.json')
        assert not pre['noReplacement'] and pre['installed']==op['before']==maps[old]
        assert pre['tokens']==op['initialTokens'] and pre['goal']==op['goal']==maps[goal]
        assert res['installed']==rb['installed']==complete['installed']==maps[goal]
        assert rb['identity']==res['identity']==complete['identity']==b.identity(maps[goal])
        assert rb['original']==maps['original'] and rb['candidate']==maps['082']
        assert after['tokens']==rb['tokens'] and pre['sourceTokens']==rb['sourceTokens']
        assert not after['staged'] and not rb['staged'] and not res['installationOperationsPending']
        assert rb['pid']==res['readerPID']!=res['parentPID'] and rb['savesUnchanged'] and res['savesUnchanged']
        assert rb['replacements']==res['replacements']==6 and sha(run/'readback.json')==res['readback']
        assert rb['journal']==res['journal'] and len(rb['journal'])==27
        assert {p.name for p in safe(run,True).iterdir()}==set(rb['journal'])|{'after.json','readback.json','result.json'}
        assert all(sha(run/n)==v for n,v in rb['journal'].items())
        assert op['sequence']==(m['names'] if name==DEPLOY else m['names'][::-1])
        files=maps[old].copy()
        for i,n in enumerate(op['sequence']):
            a,r,it,done=[read(run/(s+'.json')) for s in (n+'.stage',n+'.ready',str(i)+'-intent',str(i)+'-done')]
            assert a['source']==m['source' if name==DEPLOY else 'backup'][n]
            assert it['destination']==m['destination'][n]==str(GAME/n) and it['old']==files[n]
            assert done['name']==it['name']==n and a['expected']==r['sha256']==it['new']==done['sha256']==maps[goal][n]
            assert r['token']==it['stagedToken']==done['token']==rb['tokens'][n]
            files[n]=done['sha256']
            assert files==done['state']
        bound=[*run.glob('*.json')]
        if name==DEPLOY:
            assert rb['byteIdenticalToSource'] and res['readback']==hand['readback']
            assert sha(run/'result.json')==hand['result'] and sha(tool)==hand['stageA']
            assert rb['assets']['protectedCount']==131 and rb['assets']['mageVertices']==178
            assert len(rb['assets']['portraits'])==6 and rb['assets']['count']==84
            previous=rb
            bound+=hist
            ref=stage['stageAPreserved']
        else:
            assert pre['previous']==DEPLOY and pre['previousJournal']==previous['journal']
            assert pre['tokens']==previous['tokens'] and pre['sourceTokens']==previous['sourceTokens']
            assert stage['evidence']['toolReport']['sha256']==sha(tool)
            assert all(stage['evidence'][n]['sha256']==sha(run/(n+'.json')) for n in
                       ('preflight','operation','complete','after','readback','result'))
            bound.append(tool)
            ref=stage['restoreRecords']
        assert b.identity({p.as_posix():sha(p) for p in bound})==ref['hashMapSHA256']
        results[action]=dict(operation=name,readbackSHA256=res['readback'],resultSHA256=sha(run/'result.json'),
                             journalEntries=27,newProcess=True,savesUnchanged=True,files=6)
    return dict(operations=results,originalIdentity=ORIGINAL,stageA=hand['runtime'],human=human['verdict'],
                restoration=stage['status'],pending=[],savesEvidence='Task083 summaries only')


def production(b,maps):
    v1,v2=[read(f'reports/task{k}/verification.json') for k in ('081','082')]
    a1,a2=[read(f'reports/task{k}/allowlist.json') for k in ('081','082')]
    assert v1['status']==v2['status']=='OFFLINE_VERIFIED' and v1['head']==v2['head']==PARENT
    assert v1['parent']==v2['base']==maps['076'] and v1['files']==v2['parent']==maps['081']
    assert v2['files']==maps['082'] and v1['bytesOutsideTarget']==v2['bytesOutsideAllowlist']=='identical'
    assert v2['allowlistSHA256']==sha('reports/task082/allowlist.json')
    assert v2['alissaAllMipBytesPreserved'] and v2['alissaMip0']==b.ALISSA==v1['meshCandidate']
    assert v1['selectionCheck']['changedAB']['B']<v1['selectionCheck']['changedAB']['A']
    assert set(a2['rows'])==set(b.CODES) and len(b.CODES)==5
    before=v1['controls']
    changed=v2['changedSpriteFingerprints']
    assert changed.keys()=={b.key(b.ROWS[k][2]) for k in b.CODES}
    assert len(before)==135 and len(v2['controls'])==131 and 'R:3001' in before
    assert {k:d for k,d in before.items() if k not in changed}=={
        k:d for k,d in v2['controls'].items() if k!='S2:1562'}
    for k,d in changed.items():
        assert before[k][:2]==d[:2] and before[k][3]==d[3] and before[k][2]!=d[2]
    frames={}
    for k,folder in PACKS.items():
        pkg=b.Package(folder,maps[k])
        # Each reader gets three serialized files and only the three streams under its own folder.
        assert set(pkg.companion.values())=={n for n in maps[k] if n.endswith('.resS')}
        expected=before if k!='082' else v2['controls']|changed
        assert pkg.fingerprints(expected,{})==expected, k
        assert all(pkg.ptr(x,off)==y for x,off,y in a1['chain'])
        frames[k]={code:b.extract(pkg,code) for code in b.ROWS}
        if k=='082':
            ownership,refs=b.inspect(pkg)
            assert ownership==v2['ownership'] and refs==v2['streamReferences']
            s,rd,key=pkg.sprite('R:3001')
            mage=b.mask_rgba(pkg.obj['R:3001'],s,rd,pkg.tex(key)[1])[2]
            assert mage['vertices']==178 and b.digest(pkg.obj['R:3001'].get_raw_data())==before['R:3001'][3]
        del pkg
        gc.collect()

    portraits={}
    prior=b.key(1562)
    assert v2['controls'][prior][2]==b.ALISSA
    samples=read(REPORT/'source.json')['portraits']
    touched={'081':set(),'082':set()}
    for code,row in sorted(v2['rows'].items()):
        original,mid,last=[frames[k][code] for k in PACKS]
        assert all(original[2][n]==mid[2][n]==last[2][n]==row[n] for n in
                   ('ids','geometry','serialized','name','start','stop')),code
        assert last[2]['texture']==row['texture'] and last[2]['rgba']==samples[code]['rgba']==row['rgba']
        assert mid[2]['rgba']==row['sourceRGBA'] and mid[2]['texture']==row['parentTextureSHA256']
        assert b.pixels(b.Image.open(safe(f'artifacts/task082/review/{code}.png')))==row['rgba']
        if code=='06':
            assert mid[1]==last[1] and last[2]['rgba']==b.ALISSA and original[2]['rgba']==v1['meshParent']
            assert last[2]['texture']==a2['unchangedAlissa'] and row['changedBlocks']==0
            src,art,spec,levels,step=original,b.B,a1,v1['levels'],'081'
        else:
            assert original[1]==mid[1] and row['rgba']!=mid[2]['rgba']
            src,art,spec,levels,step=mid,b.D/(code+'.png'),a2['rows'][code],row['levels'],'082'
            assert spec['objects']==row['ids'] and spec['streamRange']==[row['start'],row['stop']]
        assert sha(art)==row['selectedSHA256']==spec['selectedSHA256']
        with b.Image.open(safe(art)) as goal:
            assert goal.mode=='RGBA' and b.pixels(goal)==row['selectedRGBA']
            stats,actual,_=b.v.mips(src[1],last[1],src[0],goal,spec['levels'],row['start'])
        assert stats==levels and len(stats)==11 and all(x['changedBytes']==0 for x in stats[7:])
        assert touched[step].isdisjoint(actual)
        touched[step].update(actual)
        portraits[code]=dict(ids=row['ids'],name=row['name'],rgba=row['rgba'],texture=row['texture'],
            alpha=row['geometry']['alpha'],vertices=row['geometry']['vertices'],triangles=row['geometry']['triangles'],
            selectedSHA256=row['selectedSHA256'],step=step,blocksByMip=[r['changedBlocks'] for r in stats],
            bytesByMip=[r['changedBytes'] for r in stats],allMipAlphaEqual=True)
    assert len(portraits)==6 and touched['081'].isdisjoint(touched['082'])

    # Reverse only block colour halves. Hash all six members after each step, including
    # the five unchanged members read from 082, then compare to both historical maps.
    restored=bytearray(safe(PACKS['082']/b.stream).read_bytes())
    assert b.digest(restored)==maps['082'][b.stream]
    recovery=[]
    for k,parent,plan,verify,label in [('082','081',a2,v2,'to081'),('081','076',a1,v1,'toCP018')]:
        assert plan['stream']==b.stream and plan['files']==maps[parent] and plan['expected']==maps[k]
        allow=plan['permit' if k=='082' else 'allowedBytes']
        assert allow['startInclusive']==8 and allow['endExclusive']==16 and allow.get('stride',allow.get('blockBytes'))==16
        evidence=v2['recovery'][label]
        delta=PACKS[k].parent/'undo.zlib'
        addresses=sorted(touched[k])
        assert len(addresses)==evidence['records']==verify['changedBlocks']
        assert sha(delta)==plan['deltaSHA256']==evidence['sha256']
        assert sum(sum(r['bytesByMip']) for r in portraits.values() if r['step']==k)==verify['changedBytes']
        b.reverse(restored,safe(delta).read_bytes(),addresses)
        recovered={n:(b.digest(restored) if n==b.stream else sha(PACKS['082']/n)) for n in b.v.names}
        assert recovered==maps[parent]==evidence['files']
        assert b.identity(recovered)==evidence['identity']==plan['parent']
        assert b.identity(maps[k])==plan['expectedIdentity']
        recovery.append(dict(child=k,parent=parent,identity=evidence['identity'],blocks=len(addresses),
            changedBytes=verify['changedBytes'],delta=delta.as_posix(),sha256=evidence['sha256']))
    return dict(portraits=portraits,protected=131,changed=5,alissaPreserved=True,mageB=mage,
                recovery=recovery,onlyChangedFile=b.stream,allOtherBytesIdentical=True)


def verify():
    b,cp=check_history()
    maps,ids=snapshot(b,cp)
    history=stage_records(b,maps)
    art=production(b,maps)
    assert snapshot(b,cp)==(maps,ids), 'Source or installation drift'
    return dict(coverage=cp['coverage'],packages=maps,identities={k:b.identity(v) for k,v in maps.items()},
                task083=history,production=art,independentFiles=30,finalDiskRecheck=True)


def main():
    assert sys.argv[1:] in ([],['--inspect'])
    if sys.argv[1:]:
        print(json.dumps(verify(),sort_keys=True,ensure_ascii=False))
        return
    evidence=read(EVIDENCE)
    assert evidence['checkpoint']=='CP019' and evidence['parentCommit']==PARENT
    assert evidence['futureParent']==PACKS['082'].as_posix() and not evidence['installationOperationsPending']
    for group in ['sourceSHA256','reportsSHA256','localSHA256']:
        for rel,digest in evidence[group].items():
            assert not Path(rel).is_absolute() and sha(rel)==digest,rel
    head=git('rev-parse','HEAD')
    commit=git('log','-1','--diff-filter=A','--format=%H','--',EVIDENCE)
    if commit:
        assert git('show','-s','--format=%P',commit)==PARENT
        assert git('rev-parse',commit+':'+EVIDENCE)==git('hash-object','--no-filters',EVIDENCE)
        actual=set(git('-c','core.quotepath=false','diff-tree','--no-commit-id','--name-only','-r',commit).splitlines())
        assert actual==set(evidence['commitPaths'])
    else:
        assert head==PARENT, 'Neither CP018 preparation nor CP019 history'
    assert verify()==evidence['verified'], 'Freeze evidence mismatch'
    assert git('rev-parse','HEAD')==head, 'HEAD changed during verification'
    print('CP019',commit or 'PRE-COMMIT', 'HEAD',head,'parent',PARENT)
    print('PASS 6 portraits, 131 protected, 11 mip alpha, 082 -> 081 -> 076, A 6/6 + backup 6/6, Task083 closed')


if __name__=='__main__':
    try:
        main()
    except PermissionError as error:
        print('Strict file access denied. Use authorized host PowerShell without relaxing path checks.',file=sys.stderr)
        raise
