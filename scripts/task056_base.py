from task055_plan import *
from task055_art import flow,pen
from functools import lru_cache
prior=out
pkg=prior/'package'
out=root/'artifacts/task056'
rep=root/'reports/task056'
summary=read('reports/task055/summary.json')
D=summary['candidate']
names=['MH03','MH04','MH08','FH05','FH08','FH29']
tints=dict(W=(255,255,255),K=(61,48,77),G=(251,221,154))
def log(msg):
 with (out/'resume.md').open('a',encoding='utf8') as f:print('\n',now(),msg,file=f)
def bind(p,d):
 if p.exists():assert json.loads(json.dumps(d))==read(p),p
 else:dump(p,d)
def check():
 head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
 assert head==summary['HEAD']=='fddfb318183a0ac4dcbad9d7975c30fa378f8c66'
 assert C==summary['父包'] and D['sharedassets1.assets.resS']=='1c1fad687addf0cb1d46cdf8982dcd0b1adeddff7a0ba39bb7c11c23e3a6e629'
 assert len(D)==5 and set(C)==set(D)
 for folder,hashes in [(pkg,D),(cp,C),(game,proof['originalSHA256'])]:verify(folder,hashes)
 assert all(digest(root/k)==h for k,h in summary['SHA256'].items())
 return dict(HEAD=head,CP016=C,Task055=D,installation=proof['originalSHA256'],summary=digest(root/'reports/task055/summary.json'))
if __name__=='__main__':
 bind(rep/'baseline.json',check());log('基线与安装通过 baseline.json。每线 3 暗 3 亮，另有反光。下一步生成 ABCD。')
 print('OK')
