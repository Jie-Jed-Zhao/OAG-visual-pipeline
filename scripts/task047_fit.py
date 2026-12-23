from task047_render import *
switch(pkg)
cells=[];metrics={}
for h,f in [(35,7),(44,9),(21,9),(35,1),(44,1),(34,4)]:
 style(3);layers=parts('F',h,f);front=ids('F','H',h)[:3]
 iris=alpha(cached(ids('F','F',f)[2])).crop((630,430,738,590))
 for x,y in [(0,0)] if shifts else [(0,0),(-9,-18),(-17,-24),(-22,-30)]:
  im=Image.new('RGBA',(1300,1300))
  for k,c in layers:
   if k:im.alpha_composite(tint(cached(k),c),(x,y) if k in front else (0,0))
  hair=alpha(cached(front[1])).crop((630-x,430-y,738-x,590-y))
  fraction=round(ImageStat.Stat(ImageChops.multiply(iris,ImageOps.invert(hair))).sum[0]/ImageStat.Stat(iris).sum[0],3)
  key=f'H{h} F{f} {x},{y}'
  metrics[key]=fraction;cells.append((key+' '+str(fraction),im.crop((293,163,853,723))))
s=src('039_base');exec(s[s.index('def sheet'):s.index("if __name__",s.index('def sheet'))])
sheet('fit','Front hair shift trial / visible far iris',4,cells,240,240)
dump(out/'fit.json',dict(candidate=D,visibility=metrics))
