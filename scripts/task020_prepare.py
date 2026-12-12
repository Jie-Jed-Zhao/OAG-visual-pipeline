"""Reuse the verified Task018 pipeline unchanged except output isolation.
Stages Task019 approved static drafts and provisional latest dynamic draft.
Never writes installation files or historical task outputs.
"""
import hashlib,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artifacts/task020';REP=ROOT/'reports/task020'
assert not OUT.exists() and not REP.exists()
inputs=OUT/'inputs';inputs.mkdir(parents=True);REP.mkdir(parents=True)
sources={1308:ROOT/'artifacts/task019/inputs/1308_input.png',1488:ROOT/'artifacts/task019/inputs/1488_input.png',1098:ROOT/'artifacts/task019/dynamic-repaint-v2/1098_input.png'}
records=[]
for pid,p in sources.items():
    dst=inputs/f'{pid}_input.png';shutil.copyfile(p,dst)
    records.append(dict(sprite=pid,source=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),status='accepted static draft' if pid!=1098 else 'provisional integration candidate; mask-edge seams remain'))
(REP/'input-manifest.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
script=ROOT/'scripts/task018_hair.py';code=script.read_text('utf-8')
code=code.replace("OUT=ROOT/'artifacts/task018'; REP=ROOT/'reports/task018'","OUT=ROOT/'artifacts/task020'; REP=ROOT/'reports/task020'")
code=code.replace("and 'task018' not in str(p.relative_to(ROOT))","and 'task020' not in str(p.relative_to(ROOT))")
assert "OUT=ROOT/'artifacts/task020'" in code
(REP/'pipeline-reuse.json').write_text(json.dumps({'source':'scripts/task018_hair.py','sha256':hashlib.sha256(script.read_bytes()).hexdigest(),'changes':['Output roots redirected to task020','History guard excludes only current task020 outputs'],'encoding_algorithm_changed':False},indent=2),encoding='utf-8')
sys.argv=[str(script),'--art-dir',str(inputs),'--run-name','candidate-v1']
exec(compile(code,str(script),'exec'),{'__name__':'__main__','__file__':str(script)})
