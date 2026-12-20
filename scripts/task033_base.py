"""Redirect every output of the frozen assembly helpers to this experiment."""
from pathlib import Path
exec(Path('scripts/task032_base.py').read_text('utf-8-sig').split("if __name__==")[0].replace("artifacts/task032","artifacts/task033"))
prev=out.parent/'task032'
source=prev/'package'
hashes={k:v['candidate'] for k,v in read(prev/'build.json')['files'].items()}
def fid(i):return 'S2:'+str(7467+i)
def layers(i,h='S2:7489'):
 seq=female(h,fid(i))
 return seq[:8]+[(rows[fid(i)]['F'][0],None)]+seq[8:]
if __name__=='__main__':
 palette()
 board=Image.new('RGB',(1200,900),'#384860')
 for i in range(1,15):
  layer=layers(i)
  a=static(layer);a.save(out/f'orig{i}.png')
  x=(i-1)%4*300;y=(i-1)//4*225
  board.paste(flat(a.crop((400,417,730,634))).resize((300,195)),(x,y+25))
  ImageDraw.Draw(board).text((x+8,y),str(i),'white',ImageFont.load_default(size=20))
  k=layer[10][0] or layer[11][0];rec=records[k]
  t=o(k[:3]+str(rec['texture'])).read()
  print(i,rec['atlas'],rec['texture'],t.m_Width,t.m_Height,len(o(k).read().m_SpriteAtlas.deref_parse_as_object().m_RenderDataMap),[records[v]['bbox'] for v,c in layer[8:13] if v])
 board.save(out/'catalog.png')
