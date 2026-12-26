from task068_base import *
if __name__=='__main__':
 load6(pkg);cells=[];print('colors',layers.__globals__['swatch'])
 for n in names:
  k=front(n);g=geo(k);im=pic67(n);print(n,keys(n),rect0(g),g['texture'])
  cells.append((n,im.crop((400,430,540,570))))
  for y in range(470,522,4):
   print(y,''.join('.' if im.getpixel((x,y))[3]<128 else '#' if cached(k).getpixel((x,y))[3]>128 else 's' for x in range(420,502,2)))
 panel(cells,320,320,2,work/'probe.png')
 mark('inspected',[work/'probe.png'],'art.py save')
