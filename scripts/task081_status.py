"""Phase entry and provenance record. Never invokes a historical CLI or the verifier."""
from pathlib import Path
from datetime import datetime, timezone
import sys, json, subprocess, re
from task081_package import (preflight,build,HEAD,PARENT,ART,R,P,Q,ROOT,sha,j,check,emit,identity,B,B_SHA)
STATE=R/'resume.json'
SCRIPTS=Path('scripts')
VIEW=ART/'review'
DOC=Path('docs/task081.md')
RULE='后续固定角色绘制原则'
stages=['preflight','build','verified','review','finish']
py=r'.\.venv\Scripts\python.exe -B -X utf8 scripts\task081_'
commands={s:[py+'status.py '+s] for s in stages}
commands['verified'].insert(0,py+'verify.py')
start='2026-12-27T10:57:41+00:00'

def dependencies():
    refs=['AGENTS.md','docs/current-state.md','docs/checkpoint-018.md','docs/task079.md','docs/task080.md',
        'reports/checkpoint018/evidence.json','reports/task078/assembly.json','reports/task078/coverage.json',
        'reports/task078/inventory.json','artifacts/task078/review/img/pose_9040.png',
        'reports/task079/preflight.json','reports/task079/verification.json','reports/task079/resume.json',
        'reports/task079/review.json','scripts/task079_package.py','scripts/task079_verify.py','scripts/task079_review.py',
        'scripts/task080_review.py','reports/task080/resume.json',B.as_posix()]
    h={k:sha(k) for k in refs}
    history=j('reports/task079/resume.json')
    prior=j('reports/task080/resume.json')
    for prev in (history['outputs'],history['inputs'],prior['outputs']):
        for file,value in prev.items():
            key=Path(file).as_posix()
            if key in h and key.startswith(('scripts/','reports/','artifacts/')):assert h[key]==value,key
    assert h[B.as_posix()]==B_SHA
    return h

def validate():
    assert subprocess.check_output(['git','--no-optional-locks','rev-parse','HEAD'],text=True).strip()==HEAD
    state=j(STATE)
    assert state['task']=='Task081' and state['head']==HEAD and state['parent']==PARENT
    assert state['selectedSHA256']==B_SHA and state['completed']==stages[:len(state['completed'])]
    for group in ('inputs','outputs'):
        for p,h in state[group].items():assert sha(p)==h,p
    for path in [P]+([Q] if 'build' in state['completed'] else []):
        assert {p.name for p in check(path,True).iterdir()}==j(R/'preflight.json')['files'].keys()
    return state

def record(step,old,inputs,paths):
    outputs=old.get('outputs',{}).copy()
    for p in paths:outputs[p.as_posix()]=sha(p)
    done=old.get('completed',[])+[step]
    assert done==stages[:len(done)]
    todo=stages[len(done):]
    verified='verified' in done
    now=datetime.now(timezone.utc)
    state=dict(task='Task081',head=HEAD,baseline='CP018',parentPath=P.as_posix(),parent=PARENT,
        selected=B.as_posix(),selectedSHA256=B_SHA,candidatePath=Q.as_posix(),
        candidate=j(R/'build.json')['identity'] if 'build' in done else None,inputs=inputs,outputs=outputs,
        completed=done,remaining=todo,validation='OFFLINE_VERIFIED' if verified else step+' complete',
        statuses=['HUMAN_B_SELECTED','PACKAGED_ART_REVIEW_PENDING','NOT_DEPLOYED','RUNTIME_NOT_TESTED'],
        principle=dict(path=DOC.as_posix(),title=RULE,recorded=step=='finish'),
        startUTC=start,timesUTC={**old.get('timesUTC',{}),step:now.isoformat()},elapsedSeconds=round((now-datetime.fromisoformat(start)).total_seconds()),
        check=py+'status.py check',commands=commands,next=commands[todo[0]] if todo else [],
        resume='在工程根先只读核验再从首个未完成步骤续跑。如果独立验证已完成且 verification.json 存在，核对身份后只登记 verified。遇未知输出或哈希不符停止受影响写入。审图后核对文档再登记 finish。交接后停止。',
        reuse='保持 CP018 为唯一父包。复用 Task079 的几何和颜色块算法，禁止复用其块地址或恢复记录。独立进程重读候选。',externalCost=0)
    data=(json.dumps(state,indent=2,ensure_ascii=False)+'\n').encode()
    tmp=R/'resume.tmp'
    assert not tmp.exists()
    emit(tmp,data)
    if old:assert j(STATE)==old
    else:assert not STATE.exists()
    tmp.replace(STATE)
    assert j(STATE)==state
    print(step,state['validation'],state['elapsedSeconds'],len(inputs),len(outputs),state['next'])

def main(step):
    if step=='preflight':
        assert not STATE.exists()
        inputs=dependencies()
        preflight()
        pre=j(R/'preflight.json')
        inputs.update({(P/n).as_posix():h for n,h in pre['files'].items()})
        return record(step,{},inputs,[ART/'source.png',R/'preflight.json',R/'input.json',SCRIPTS/'task081_package.py',SCRIPTS/'task081_status.py'])
    old=validate()
    if step=='check':
        print(old['validation'],old['completed'],old['next'],len(old['inputs']),len(old['outputs']));return
    assert old['remaining'][0]==step
    inputs=old['inputs'].copy()
    if step=='build':
        build()
        paths=[R/'build.json',R/'allowlist.json',ART/'undo.zlib',*sorted(Q.iterdir())]
        info=j(R/'build.json')
        assert info['identity']==identity(info['files']) and info['selectedSHA256']==B_SHA
    if step=='verified':
        v=j(R/'verification.json')
        assert v['status']=='OFFLINE_VERIFIED' and v['selectedSHA256']==B_SHA
        assert v['identity']==old['candidate'] and v['files']==j(R/'build.json')['files']
        assert v['parentIdentity']==v['recovery']['identity']==PARENT
        assert v['recovery']['parentHashes']==j(R/'preflight.json')['files']
        assert v['recovery']['sha256']==sha(ART/'undo.zlib')
        assert v['controls']==j('reports/task079/verification.json')['controls']
        for name,h in v['outputs'].items():assert sha(name)==h
        a=Path('artifacts/task079/selected.png')
        assert sha(a)==j('reports/task080/resume.json')['inputs'][a.as_posix()]
        inputs[a.as_posix()]=sha(a)
        paths=[R/'verification.json',VIEW/'mips.png',VIEW/'reloaded.png',SCRIPTS/'task081_verify.py']
    if step=='review':
        from task081_handoff import make_page
        paths=make_page()+[SCRIPTS/'task081_review.py',SCRIPTS/'task081_handoff.py']
    if step=='finish':
        text=check(DOC).read_text('utf8')
        assert '\n## '+RULE+'\n' in text and old['candidate'] in text and B_SHA in text
        links=re.findall(r'\]\(([^)]+)\)',text)
        for ref in links:
            path=(DOC.parent/ref).resolve(strict=True).relative_to(ROOT)
            check(path,path==Q)
        assert len(links)>=3 and set(check(p).relative_to(ROOT).as_posix() for p in [*ART.rglob('*'),*R.rglob('*')] if p.is_file() and p!=STATE)<=old['outputs'].keys()
        assert not old['principle']['recorded']
        paths=[DOC]
    record(step,old,inputs,paths)

if __name__=='__main__':main(sys.argv[1])
