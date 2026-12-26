from task065_build import *
b=read(work/'build.json');candidate={n:v['candidate'] for n,v in b['files'].items()}
def compare():
 verify(target,candidate);assert b['allow']==digest(work/'allow.json')
 load6(target);assert scan(a['groups'])==a['entries']
 m=read(logdir/'map.json');assert json.loads(json.dumps(graph()))=={k:m[k] for k in ['inventory','refs']}
 baseline=read(old/'audit.json')['fingerprints'];battle=set(read('artifacts/task050/audit.json')['sharedBattle'])
 assert len(baseline)==2693 and len(battle)==340 and set(a['rgb'])<=battle and robe in baseline
 fp={};err={};fit=read(logdir/'fit.json')
 for k in order(baseline):
  if len(textures)>4:textures.clear()
  fp[k]=props(k)
  if k not in a['mapping']:continue
  g=json.loads(json.dumps(geo(k)));im=get(k)[0];design=art(k);roi=design.getbbox()
  for key,val in a['before'][k].items():
   if key=='bbox' or k in a['slots'] and key in ('vertices','translation','uv'):continue
   assert g[key]==val,(k,key)
  if k in a['slots']:
   assert g['translation']==[x-y for x,y in zip(g['rect'],a['slots'][k]['origin'])]
   assert len(list(get(k)[2].get_triangles())[0])==2
  diff=ImageChops.difference(alpha(im),alpha(design))
  assert not ImageChops.subtract(alpha(design),meshmask(k)).getbbox()
  err[k]=dict(alphaMAE=ImageStat.Stat(diff.crop(roi)).mean[0],severe=sum(diff.histogram()[128:]),rgbMAE=ImageStat.Stat(ImageChops.difference(im.convert('RGB'),design.convert('RGB')),alpha(design)).mean,bounds=im.getbbox())
  if k not in a['rgb']:err[k]['gaps']=gaps(int(a['mapping'][k][0][2:]),im)
  print(k,round(err[k]['alphaMAE'],3),err[k]['severe'],len(err[k].get('gaps',[])))
 delta={k for k in fp if fp[k]!=baseline[k]};alph={k for k in fp if fp[k][1]!=baseline[k][1]}
 print('extra',delta-a['mapping'].keys(),'missing',a['mapping'].keys()-delta,'alpha',alph)
 assert delta==a['mapping'].keys() and alph==delta-set(a['rgb']) and delta&battle==set(a['rgb'])
 assert max(v['alphaMAE'] for v in err.values())<6
 put(work/'audit.json',dict(candidate=candidate,parent=F,build=digest(work/'build.json'),allow=b['allow'],checked=len(fp),battle=len(battle),changedBattle=sorted(delta&battle),actual=sorted(delta),alpha=sorted(alph),mesh=a['meta'],fingerprints=fp,errors=err))
 mark('fingerprints passed',[work/'audit.json'],'recovery.py','reverse and regression pending')
if __name__=='__main__':compare()
