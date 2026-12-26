from task067_screen import *
# Coordinates on the 1300 portrait. Follow the top edge of the existing ear.
patch={
'MH01':[(435,528),(445,510),(448,501),(454,497),(461,496),(468,499),(476,506),(489,462),(434,447)],
'MH05':[(444,481),(446,504),(452,499),(460,496),(469,499),(479,507),(487,462),(451,455)],
'MH06':[(452,490),(465,497),(472,501),(481,480),(451,470)],
'MH08':[(425,538),(442,520),(445,508),(451,500),(458,496),(465,498),(473,502),(481,510),(494,456),(438,432),(425,449)],
'MH14':[(444,483),(446,504),(453,498),(461,496),(471,501),(481,511),(487,456),(450,450)],
'FH05':[(444,480),(446,497),(451,493),(457,493),(463,498),(474,505),(486,463),(451,456)],
'FH06':[(444,501),(449,494),(455,493),(461,495),(469,502),(478,465),(444,457)],
'FH07':[(439,508),(445,498),(451,493),(456,493),(463,498),(475,506),(483,460),(435,455)]}
def front(n):return keys(n)['M' if n=='MH38' else 'F']
def ramp(v,a,b):return max(0,min(1,(v-a)/(b-a)))
def displaced(im,n):
 factor=im.width/1300
 out=im.copy();src0=im.convert('RGBa')
 if n=='MH01':box=(311,403,508,617)
 elif n in ('MH05','FH05','MH14','MH38'):box=(648,377,790,527)
 else:return im
 l,t,r,b=[int(x*factor) for x in box]
 for y in range(t,b):
  for x in range(l,r):
   u=x/factor;v=y/factor
   if n=='MH01':
    # Round the sheet behind the ear while keeping the two swept points.
    d=-min(1,ramp(v,430,455),ramp(v,565,478))*29*ramp(u,446,352)
   else:
    top,peak,bottom,dx={'MH14':(393,443,518,15),'MH38':(391,442,505,15),'MH05':(415,456,485,9),'FH05':(414,456,485,8)}[n]
    d=dx*ramp(v,top,peak)*ramp(u,663,692)*ramp(u,779,730)
   if not d:continue
   p=x+d*factor;j=math.floor(p);a0=p-j
   rgb=[round((1-a0)*c+a0*h) for c,h in zip(src0.getpixel((j,y)),src0.getpixel((j+1,y)))]
   out.putpixel((x,y),tuple(min(255,round(c*255/rgb[3])) if rgb[3] else 0 for c in rgb[:3])+(rgb[3],))
 return out
def design(n,k):
 if k==keys(n)['S']:
  org=get(k)[0].copy()
  # Exclude the old projection beyond the outer forehead. This region lies under the new fringe or off the head.
  org.paste((0,0,0,0),(round(702*1024/1300),round(435*1024/1300),580,400))
  return org
 org=get(k)[0];im=displaced(org,n)
 if n not in patch:return im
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
  im=im.copy();im.paste(Image.alpha_composite(ui,im.crop((l,t,ux,vy))),(l,t))
 if n=='MH08':
  underlay(patch[n],8,[(420,426),(466,460),(468,481),(455,466),(440,498),(442,479),(423,515)])
  underlay([(456,566),(463,571),(478,586),(483,592),(471,588),(464,582)],3,[])
 else:
  underlay(patch[n],len(patch[n])-2,[(434,451),(470,464),(473,498),(458,484),(453,493)] if n!='MH06' else [])
 if n=='FH07':underlay([(455,554),(470,574),(483,576),(489,575),(497,590),(502,600),(494,618),(485,643),(462,597)],8,[(458,555),(470,595),(490,625),(480,588)])
 if n=='MH01':
  underlay([(469,580),(484,581),(495,584),(499,609),(497,613),(480,592)],3,[(475,582),(484,585),(493,603)])
  # Remove an isolated pale speck under the tip.
  im.paste((0,0,0,0),(374,467,379,472))
 return im
if __name__=='__main__':
 load6(pkg);stats={}
 for n in ('MH05','FH05','MH14'):
  k=keys(n)['S'];im=design(n,k);org=get(k)[0]
  stats[k]=dict(name=n,rect=None,outside=0,delta=ImageChops.difference(org,im).getbbox(alpha_only=False))
  assert ImageChops.subtract(alpha(im),alpha(org)).getbbox() is None and stats[k]['delta']
  if 'save' in sys.argv:im.save(work/idfile(k));mark(n+' shadow',[work/idfile(k)],'art.py save')
 for i in range(3):
  cells=[]
  for n in names[i*3:i*3+3]:
   k=front(n);g=geo(k);org=get(k)[0];im=design(n,k)
   mask0=alpha(im);mask0.paste(0,rect0(g))
   err=ImageChops.subtract(alpha(im),meshmask(k))
   stats[k]=dict(name=n,rect=mask0.getbbox(),outside=sum(err.histogram()[1:]),delta=ImageChops.difference(org,im).getbbox(alpha_only=False))
   print(k,stats[k])
   cells.append((n,pic67(n,tiles={k:im}).crop((300,185,820,705))))
   if 'save' in sys.argv:
    assert not mask0.getbbox()
    im.save(work/idfile(k));mark('native '+n,[work/idfile(k)],'plan.py' if n==names[-1] else 'art.py save')
  panel(cells,520,520,3,work/f'trial{i}.png')
 if 'save' in sys.argv:put(logdir/'fit.json',stats)
