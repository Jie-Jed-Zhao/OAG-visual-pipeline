from pathlib import Path
import datetime,subprocess
def src(n):return Path('scripts/task'+n+'.py').read_text('utf-8-sig')
exec(src('032_base').split("if __name__==")[0].replace('artifacts/task032','artifacts/task047'))
s=src('035_base')
exec(s[s.index('def ref('):s.index('if __name__',s.index('def ref('))])
r=code[code.index('def sprite('):code.index('def rgb(')]
exec(r.replace('atlas = s.m_SpriteAtlas.deref_parse_as_object()',"""atkey=(index,s.m_SpriteAtlas.m_PathID)
        if atkey not in atlas_cache:atlas_cache[atkey]=s.m_SpriteAtlas.deref_parse_as_object()
        atlas=atlas_cache[atkey]"""))
cp=root/'artifacts/task045/package'
proof=read('reports/checkpoint014/evidence.json')
C=proof['jointSHA256']
rep=root/'reports/task047'
def dump(p,d):
 with p.open('x',encoding='utf8') as f:json.dump(d,f,indent=1,ensure_ascii=False)
def switch(p):
 global atlas_cache
 atlas_cache={};use(p)
def baseline():
 verify(game,proof['originalSHA256']);verify(cp,C)
 assert all(digest(root/n)==h for n,h in proof['reportsSHA256'].items())
 assert digest(game/'resources.assets')==proof['companionSHA256']
 return {str(p.relative_to(root)):digest(p) for p in [*Path(root/'reports/checkpoint014').glob('*.json'),*cp.parent.glob('*.*'),root/'artifacts/task040/review.json',root/'reports/task023/inventory.json'] if p.is_file()}
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
if __name__=='__main__':
 t=now();rep.mkdir(exist_ok=True)
 print(game,collections.Counter(x['name'][:4] for x in rows.values()).most_common(15))
 print(rows[ref('H',2)],rows[ref('F',4)],rows[ref('B',5)])
 print([(k,x['name']) for k,x in rows.items() if k.startswith('S2:') and 7440<int(k[3:])<7540])
 dump(out/'before.json',dict(start=t,original=proof['originalSHA256'],parent=C,history=baseline(),status=subprocess.check_output(['git','status','--short']).decode()))


