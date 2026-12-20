from pathlib import Path
out=Path('artifacts/task029');out.mkdir(exist_ok=True);(out/'.gitignore').write_text('*\n')
exec(Path('scripts/task028.py').read_text('utf-8-sig').split("if '--probe'")[0].replace('artifacts/task028','artifacts/task029'))
for k,c in pl:get(k)[0].save(out/(k.replace(':','_')+'.png'))
print(pl,records['R:3709'],o('R:234').read().m_StreamData)
streams.update(orig);textures.clear()
im,_=portrait(hair);im.save(out/'original.png')
for key in ['S2:7469','S2:7487','S2:7447','S2:7490','S2:7470']:
 print(key,rows[key]['M'])
 for k in rows[key]['M']:
  if k:
   im,s,m=get(k);im.save(out/(k.replace(':','_')+'.png'))
   print(k,im.getbbox(),records[k]['atlas'],records[k]['texture'],len(s.m_SpriteAtlas.deref_parse_as_object().m_RenderDataMap))
(out/'layers.json').write_text(json.dumps([pl,colors]))
