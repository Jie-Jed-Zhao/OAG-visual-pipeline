"""Read-only inventory. Never invoke install or restore."""
import json,hashlib
from task041_install import t,root,read,original,backup,manifest,get,column

def snapshot():
    m=read(manifest)
    live=t.state(t.game)
    t.require(live==m['candidate']==column(get(40),'candidate'),'Unexpected installation')
    cp=read(root/'reports/checkpoint012/evidence.json')
    t.require(original==m['original']==cp['originalSHA256'],'Unexpected backup baseline')
    t.check(backup,original)
    packages={}
    for i in (34,35,36,39,40):
        package=root/f'artifacts/task{i:03}'
        table=cp['jointSHA256'] if i==34 else column(get(i),'candidate')
        t.check(package/'package',table)
        packages[str(i)]=table
    evidence={}
    for i in (39,40,41):
        for p in (root/f'artifacts/task{i:03}').rglob('*'):
            if p.is_file() and p.suffix in {'.json','.png','.undo','.gitignore'}:
                evidence[str(p.relative_to(root))]=t.w.digest(p)
    t.closed()
    return dict(live=live,backup=original,packages=packages,historyFiles=len(evidence),
                historySHA256=hashlib.sha256(json.dumps(evidence,sort_keys=True).encode()).hexdigest(),
                agents=t.w.digest(root/'AGENTS.md'))
if __name__=='__main__':print(json.dumps(snapshot(),sort_keys=True))
