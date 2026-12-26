from task067_screen import *
if __name__=='__main__':
 load6(pkg);cells=[]
 for n in names:
  im=pic67(n);d=ImageDraw.Draw(im)
  for x in range(400,761,10):
   for y in range(420,641,10):
    d.point((x,y),'red')
    if x%50==y%50==0:d.text((x,y),str(x)+','+str(y),'red',font_size=10)
  cells.append((n,im.crop((390,415,770,655))))
  for s,k in keys(n).items():
   if not k:continue
   if n=='MH38' or s=='F':
    g=geo(k);print(n,s,k,rect0(g),g['bbox'],g['translation'],[alpha(cached(k)).getpixel(p) for p in [(715,455),(710,480),(700,460),(437,490),(460,485)]])
 panel(cells,494,312,3,work/'coords.png')
