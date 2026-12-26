from task058_plan import *
assert out==work/'r2'
out.mkdir(exist_ok=True)
a=read(work/'allow.json')
init(work/'package')
trial=alpha(get('S2:1364')[0]);assert trial.crop((558,0,1024,1024)).getextrema()[1]==255
bind(out/'reject.json',dict(build=digest(work/'build.json'),reason='首包投影边缘残留旧发色，拒选',box=trial.getbbox(),maxOutside=255))
for k,h in a['design'].items():
 p=out/idfile(k)
 if not p.exists():shutil.copyfile(work/p.name,p)
 assert digest(p)==h
a['halo']={'S2:1364':[0,556,228,812],'S2:1306':[704,428,1024,820],'S2:1486':[640,836,960,960]}
for k,box in a['halo'].items():
 for e in a['entries']['S2:129']:
  if not moves.keys()&set(e['users']):assert not overlap(box,e['rect'],6)
 for other,d0 in a['slots'].items():
  if k!=other:assert not overlap(box,d0['rect'],6)
bind(out/'allow.json',a)
log('首包拒选见 r2/reject.json。r2/allow.json 重新核准透明边距。使用 --r2 依次运行 build、audit，不重画。')

