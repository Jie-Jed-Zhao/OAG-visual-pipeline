from task054_study import *
def combined(i,c):
 # Preserve near lid and gaze for shared option. Narrow far aperture, restore sclera.
 p=[[4,-3],[4,-3]] if c=='E' else [[8,-5],[5,-4]]
 g=[[0,0,0,0,0],[-4,-1,1,-1,-3]] if i==13 else [[0,0,0,0,0],[-4,-2,0,0,-3]]
 gaze=[[0,0],[1,0,-2 if i==13 else -1]]
 if c=='X':
  g[0]=[0,-1,-1,-1,-1] if i==13 else [0,-2,0,0,-1]
  g[1][0]=-5;g[1][1]-=1
  gaze=[[0,-1],[1,-1,-2]] if i==13 else [[1,0],[1,0,-2]]
 return [p,g,gaze]
if __name__=='__main__':
 load(pkg);look()
 for i in (13,14):
  study(i,'EX',combined)
  plate(out/f'choice{i}.png',comparison(i,'AEX'),368,298,3)
 note('E 共享及 X 独立完成；下一步检查 choice13/14 和报告间距，制作图板。')
