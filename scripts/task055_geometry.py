from task055_classify import *
pkg=out/'package'
changed={'S1:1732','S1:2287'}
def inspect(folder):
 switch(folder)
 atlas=o('S1:43865').read()
 items=dict(atlas.m_RenderDataMap)
 data={}
 for k in changed:
  im,s,m=get(k)
  r=items.pop(s.m_RenderDataKey)
  data[k]=(s,m,r,records[k]['translation'])
 return items,data
items,p=inspect(cp)
other,n=inspect(pkg)
assert items.keys()==other.keys()
for k in items:assert str(items[k])==str(other[k])
result={}
for k in changed:
 s,m,r,(x,y)=p[k];t,h,u,(a,b)=n[k]
 assert (x,y-8)==(a,b) and r.textureRect==u.textureRect
 assert s.m_Pivot==t.m_Pivot and s.m_Rect==t.m_Rect and s.m_PixelsToUnits==t.m_PixelsToUnits
 assert list(m.get_triangles())==list(h.get_triangles())
 err=max(abs(complex(xx-vx,yy-vy)*s.m_PixelsToUnits-8j) for (vx,vy,z),(xx,yy,w) in zip(m.m_Vertices,h.m_Vertices,strict=True))
 assert err<.001
 result[k]=dict(vertices=len(m.m_Vertices),before=[x,y],after=[a,b],maxError=err)
dump(out/'geometry.json',dict(candidate=read(out/'audit.json')['candidate'],atlas='S1:43865',other=len(items),translation=result))
print(result)
im=Image.open(out/'review/05.png');im.crop((28,113,1582,623)).save(out/'detail.png')
