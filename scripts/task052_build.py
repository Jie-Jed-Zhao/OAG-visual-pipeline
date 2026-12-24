from task052_base import *
verify(pkg,T);load(pkg)
assert not dest.exists()
targets={};masks={};rects={}
src52=read(out/'source.json')
for k,t in zip(keys52,corrected()):
 assert digest(out/idfile(k))==src52['tiles'][k]
 im=get(k)[0].copy()
 old=im.crop(roi)
 assert old.tobytes()==pair('A0')[keys52.index(k)].tobytes()
 mask0=ImageChops.lighter(alpha(old),alpha(t)).point(lambda p:255 if p else 0)
 m=Image.new('L',im.size);m.paste(mask0,roi)
 assert not ImageChops.subtract(m,mask(k)).getbbox()
 rects[k]=m.getbbox()
 im.paste(t,roi);targets[k]=im
 masks[k]=m.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
record(out/'allow.json',dict(revision='r1',parent=T,source=digest(out/'source.json'),rects=rects,texture='S1:59',mips=list(range(5)),records={k:records[k] for k in keys52}))
log('VERIFIED trial2.png 9 组无点，保留鼻底体积。IN PROGRESS r1，allow.json 限两层新旧笔触，mip 0–4。','若 package 为空先查失败日志，已有 build.json 则 scripts/task052_audit.py')
q=src('026')
codec=q[q.index('groups=collections.defaultdict(list)'):q.index("for a in ('R','S2'):\n blob=")]
codec=codec.replace("for a in ('R','S2'):","for a in ('S1',):").replace('min(t.m_MipCount,3)','min(t.m_MipCount,5)').replace('mask=safe(im)','mask=masks[k]')
exec(codec)
assert list(groups)==[('S1',59)]
report=dict(files={},stats=stats,targets=keys52,allow=digest(out/'allow.json'),neighbours=neighbours['S1',59])
q=src('029');exec(q[q.index('def sha('):q.index('def rect(')])
blob=bytearray(streams['S1'].read_bytes());patches=[]
encode('S1',59,keys52,blob,patches)
assert patches and len({p for p,_,_ in patches})==len(patches)
del blob
commit_copy(streams['S1'],[(pos,new) for pos,old,new in patches])
for n,h in T.items():
 if n not in report['files']:
  shutil.copyfile(pkg/n,dest/n)
  report['files'][n]=dict(before=h,candidate=h,restored=h)
D={n:r['candidate'] for n,r in report['files'].items()}
verify(dest,D);dump(out/'build.json',report)
log('COMPLETE r1 package/，S1 resS '+D['sharedassets1.assets.resS']+'，未独立验证。','运行 scripts/task052_audit.py 和 scripts/task052_review.py')
