"""Executed in the Task035 sheet helpers redirected to Task036."""
def before(n):return load('../task035/new'+n)
def pair(n):return before(n),load('new'+n)
board(1580,1124,'Second review   /   eight revisions','In each pair   /   Task035 left     Task036 right      -      same companions, colors and scale      -      offline reload')
for j,key in enumerate(['MF3','MF5','MF6','MB4','FF2','FF10','FH4','FH32']):
 for v,a in enumerate(pair(key)):
  if j<6:a=a.crop((130,222,530,500))
  tile(20+(j%2)*783+v*382,87+(j//2)*256,375,218,a,key+'    /   03'+str(5+v))
save('delta')
board(1800,927,'Eyes and lower face','Top   /   Task035       Bottom   /   Task036        Hair M23 and F03    -    fixed skin, hair and iris colors')
for j,key in enumerate(['MF3','MF5','MF6','FF2','FF10']):
 for v,a in enumerate(pair(key)):
  tile(18+j*355,90+v*411,344,364,a.crop((220,239,488,523)),key+'     /    03'+str(5+v))
save('faces')
board(1720,875,'B04    /    anchor and lip clearance','Upper row   /   Task035       Lower row   /   Task036       F01 and F02 use the frozen male faces.')
for j,i in enumerate([1,2,3,5,6]):
 for v in [0,1]:
  tile(18+j*340,90+v*380,330,333,load(f'b03{5+v}-{i}'),'F0'+str(i)+'     /    03'+str(5+v))
save('curl')
board(1572,1160,'Rear hair    /    silhouettes and color','Task035 left   /   Task036 right in each pair.   Portraits scaled to 375 px wide   /   offline approximation.')
for j,case in enumerate(['H04   F02','H32   F10','H04   F10','H32   F02']):
 for v in [0,1]:
  tile(16+j%2*778+v*385,88+j//2*530,375,484,load(f'h03{5+v}-{j}').crop((15,0,655,802)),case+'    /    03'+str(5+v))
save('hair')
