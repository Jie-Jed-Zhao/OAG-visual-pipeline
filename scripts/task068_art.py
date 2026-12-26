from task068_base import *
# Portrait coordinates. First points trace the ear-facing edge of each lock.
patch={
'MH18':([(440,488),(443,501),(448,496),(454,494),(461,495),(467,495),(474,501),(481,506),(483,460),(438,453)],8,[(430,455),(464,452),(469,487),(460,478),(446,496)]),
'MH24':([(441,481),(443,499),(448,495),(456,494),(462,495),(468,497),(480,504),(482,455),(438,450)],7,[(440,456),(465,453),(473,489),(457,476),(441,490)]),
'FH01':([(440,509),(445,498),(450,494),(455,493),(461,495),(469,501),(481,511),(485,451),(439,454)],7,[(438,457),(466,456),(476,492),(461,481),(441,503)]),
'MH07':([(433,527),(443,511),(447,503),(452,498),(458,496),(464,497),(471,501),(480,510),(484,456),(430,448)],8,[(436,452),(465,452),(478,492),(459,477),(445,500)])}
def design(n,k):
 im=get(k)[0]
 scale=im.width/1300;ss=4;ink=(51,43,74,255)
 def underlay(p,num,light):
  nonlocal im
  l,t=int(min(x for x,y in p)*scale)-3,int(min(y for x,y in p)*scale)-3
  ux,vy=int(max(x for x,y in p)*scale)+4,int(max(y for x,y in p)*scale)+4
  a0=Image.new('RGBA',((ux-l)*ss,(vy-t)*ss));d=ImageDraw.Draw(a0)
  def pt(x,y):return round((x*scale-l)*ss),round((y*scale-t)*ss)
  pts=[pt(*xy) for xy in p]
  d.polygon(pts,(125,119,151,255))
  if light:
   mask0=alpha(a0)
   d.polygon([pt(*v) for v in light],(161,155,184,255))
   a0.putalpha(mask0)
  d.line(pts[:num],ink,6,joint='curve')
  ui=a0.resize((ux-l,vy-t),Image.Resampling.LANCZOS)
  ui.putalpha(alpha(ui).point(lambda x:0 if x<10 else x))
  oldtile=im.crop((l,t,ux,vy))
  merged=Image.alpha_composite(ui,oldtile)
  if n!='FH01':
   # Fade the former outline inside the new root only.
   shade=Image.new('L',ui.size)
   for y in range(ui.height):
    for x in range(ui.width):
     u,v=(x+l)/scale,(y+t)/scale
     if 445<u<476 and 465<v<496 and ui.getpixel((x,y))[3]==255:
      shade.putpixel((x,y),round(max(0,1-((u-460)/16)**2-((v-480)/16)**2)*224))
   merged.paste(ui,mask=shade.filter(ImageFilter.GaussianBlur(1)))
  im=im.copy();im.paste(merged,(l,t))
 underlay(*patch[n])
 return im
if __name__=='__main__':
 load6(pkg);stats={}
 for i in range(1):
  cells=[]
  for n in names:
   k=front(n);g=geo(k);org=get(k)[0];im=design(n,k)
   mask0=alpha(im);mask0.paste(0,rect0(g))
   err=ImageChops.subtract(alpha(im),meshmask(k))
   stats[k]=dict(name=n,rect=mask0.getbbox(),outside=sum(err.histogram()[1:]),delta=ImageChops.difference(org,im).getbbox(alpha_only=False))
   print(k,stats[k])
   cells.append((n,pic67(n,tiles={k:im}).crop((300,185,820,705))))
   if 'save' in sys.argv:
    assert not mask0.getbbox()
    im.save(work/'native'/idfile(k));mark('native '+n,[work/'native'/idfile(k)],'plan.py' if n==names[-1] else 'art.py save')
  panel(cells,340,340,2,work/f'final{i}.png')
 if 'save' in sys.argv:put(logdir/'fit.json',stats)
