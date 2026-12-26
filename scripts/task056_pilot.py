from task056_study import *
canvas=Image.new('RGB',(4*250,6*210),'#405670')
for j,n in enumerate(names):
 for i,c in enumerate('ABCD'):
  im=Image.open(sample(n+'-'+c+'-W')).crop((248,175,898,721)).resize((250,210))
  canvas.paste(im,(i*250,j*210),im)
storepng(out/'pilot.png',canvas)
