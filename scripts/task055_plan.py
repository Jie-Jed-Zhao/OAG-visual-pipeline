from task047_base import *
out=root/'artifacts/task055'
study=out
rep=root/'reports/task055'
cp=root/'artifacts/task052/r2/package'
proof=read('reports/checkpoint016/evidence.json')
C=proof['task052r2SHA256']
batch={'MH':[3,4,6,8,9],'FH':[1,5,6,8,9,29]}
shifts={}
def log(msg):
 with (out/'resume.md').open('a',encoding='utf8') as f:print('\n',now(),msg,file=f)
exec(src('047_plan').split('def entries():')[1].join(['def entries():','']).split("if __name__")[0])
if __name__=='__main__':
 log('CP016 5/5 与 A 通过，见 before.txt 和 checkpoint016/evidence.json。映射中。')
 switch(cp);palette()
 sheet=Image.new('RGB',(4*242,3*242))
 for j,(tag,i,ks) in enumerate(entries()):
  tree=trees[rootid('H',i)]
  print(tag,i,ks,rows[ref('H',i)].get('gender'),[(u,k,o(u).read().m_SortingOrder,o(u).read().m_GameObject.deref_parse_as_object().m_Name) for u,k in dynamic('H',i).items()],flush=True)
  im=flat(static(parts(tag[0],i,7))).crop((306,194,854,742)).resize((242,242))
  ImageDraw.Draw(im).text((2,2),tag+str(i))
  sheet.paste(im,(j%4*242,j//4*242))
  textures.clear()
 sheet.save(out/'guide.png')
 exec(src('047_plan').split("if __name__=='__main__':")[1].replace(' inventory={}', ' inventory={}').replace('coverage.json','map.json').replace('print(counts)','print(counts)').join(['if True:','']))
 log('map.json 和 guide.png 已生成，下一步分类与首件。')
