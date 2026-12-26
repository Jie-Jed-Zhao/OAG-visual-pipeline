from task057_base import *
review=out/'review'
s=src('056_plates')
exec(s[s.index('def plate'):s.index('def crop')].replace('056    /','057    /'))
box=(202,145,942,885)
def pic(n,c,t='W',b=box):return Image.open(out/'samples'/f'{n}-{c}-{t}.png').crop(b)
def row(n,t='W',b=box):return [(n+'    '+c,pic(n,c,t,b)) for c in 'ABCDE']
plate('01','冷白    /    长发结构','A  055 原包      B  仅换 056 C 材质      C  保守收窄      D  连续发顶      E  独立重绘     ·     B–E 均为内存实验',[row(n) for n in ns],5,390,390)
plate('04','暗紫与浅金    /    发量与高光','依次为 MH03 暗紫、浅金，MH04 暗紫、浅金。各列对应本轮 A–E。',[row(n,t) for n in ns for t in 'KG'],5,290,290)
plate('05','普通尺寸    /    上身立绘','每格 200 像素，按原图尺寸查看。上排 MH03，下排 MH04。',[row(n,'W',(0,0,1300,1300)) for n in ns],5,200,200)
data=read(rep/'experiment.json')['数据']
def sil(n,c):
 key=n+'-'+c;mask0=Image.open(out/'masks'/(key+'.png'))
 a=Image.new('RGBA',mask0.size,'#e6e6f6');a.putalpha(mask0)
 return (key+'    %.0f%%'%(100*data[key]['总面积']/data[n+'-A']['总面积']),a.crop(box))
plate('03','可见发量    /    白色为头发覆盖区','各行以 A 为 100%。扣除头部与盔甲遮挡，前后发重叠只计一次。',[ [sil(n,c) for c in 'ABCDE'] for n in ns],5,280,280)
init()
diag=[]
for n in ns:
 for c in 'BD':
  a=layers(n,c)
  diag.append([(n+' '+c+'   '+title,compose(n,a,show=k).crop(box)) for title,k in [('头部',''),('仅后发','R'),('仅前发组','F'),('合成','FR')]])
plate('02','分层诊断    /    发顶由谁构成','B 的后发自成拱顶，前组有横向截边。D 将可见发顶连入刘海。单看前组时，原反光的一部分悬在后发位置。',diag,4,310,310)
mixed=[]
for n in ns:
 for f,b,j in [(1,1,'弓手'),(13,9,'盾卫'),(14,0,'弓手')]:
  mixed.append([(n+' '+c+'    MF%02d  MB%02d   '%(f,b)+j,Image.open(out/'mixed'/f'{n}-{c}-{f}.png').crop((283,222,883,822))) for c in 'CDE'])
plate('06','接合与表情    /    C、D、E','胡茬、侧须及无须。检查头皮、鬓角、耳前发束和肩甲。MB00 为无须。',mixed,3,410,410)
log('六张审阅图完成，下一步目检。')
