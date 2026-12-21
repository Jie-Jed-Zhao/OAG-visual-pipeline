from pathlib import Path
exec(Path('scripts/task032_base.py').read_text('utf-8-sig').split("if __name__==")[0].replace('artifacts/task032','artifacts/task035'))
cp=out.parent/'task034/package';proof=read('reports/checkpoint012/evidence.json')
def ref(kind,i):return 'S2:'+str({'H':7486,'F':7467,'B':7445}[kind]+i)
def ids(g,t,i):return rows[ref(t,i)][g] if i else [None]
def rootid(t,i):return rows[ref(t,i)]['roots'][0]
def parts(g,h,f,b=0):
 seq=female() if g=='F' else [(None,None),('R:3709',None),('S1:1796','base'),('S1:1862','shade'),(None,None),('S1:2423',None)]
 H=ids(g,'H',h);F=ids(g,'F',f)
 return [(H[-1],'hair')]+seq[1:6 if g=='F' else 4]+[(H[0],'shade'),seq[7 if g=='F' else 5],*zip(F,[None,None,'eye',None,None]),(ids(g,'B',b)[0],'hair'),(H[1],'hair'),(H[2],None)]
if __name__=='__main__':
 colors.update(hair=(255,255,255,255),eye=(70,201,188,255))
 for g,t,ii in [('M','H',[1,2,7,12,22,24,29,30]),('F','H',[4,15,21,26,29,32,35,44]),('M','F',range(1,13)),('M','B',range(2,14))]:
  sheet=Image.new('RGB',(4*200,200*(len(ii)//4)),'#47516a')
  for j,i in enumerate(ii):
   a=ids(g,t,i)
   if len(a)==1 and not a[0]:continue
   try:
    layers=parts(g,i if t=='H' else 1,i if t=='F' else 1,i if t=='B' else 0)
    im=static(layers)
    crop=(325,210,845,730) if g=='F' else (355,235,875,755)
    if t=='B':crop=(473,463,810,800)
    sheet.paste(flat(im.crop(crop)).resize((200,200)),(j%4*200,j//4*200))
    ImageDraw.Draw(sheet).text((j%4*200+4,j//4*200+2),str(i),'yellow',ImageFont.load_default(size=17))
   except Exception as e:print(i,type(e))
  sheet.save(out/(g+t+'.png'))

batch={'MH':[1,12,24,29],'FH':[4,15,26,32],'MF':[3,5,6],'FF':[2,8,10],'MB':[2,4,9]}
def entries():
 for tag,nums in batch.items():
  for i in nums:yield tag,i,ids(*tag,i)


# translations in native texture pixels; back hair stays attached behind the collar
def delta(tag,i,j):
 if tag=='FH' and j<3:return {4:(-6,-9),15:(-4,-7),26:(-9,-17)}.get(i,(0,0))
 if tag=='MB':return {2:(0,-5),4:(-20,-21),9:(-6,-4)}[i]
 return (0,0)
shifts={k:delta(tag,i,j) for tag,i,ks in entries() for j,k in enumerate(ks) if k and any(delta(tag,i,j))}
