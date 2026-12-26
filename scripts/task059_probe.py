from task059_base import *
init(parent/'package')
sheet=Image.new('RGB',(6*242,5*280),'#384860')
for j,n in enumerate(names):
 i=int(n[2:]);r=rows[ref('H',i)];ks=spec(n)[0]
 raw=o(rootid('H',i)).read().m_Component[1].component.deref().get_raw_data()
 print(n,r['alternate'],r['frontBack'],[pid for f,pid in struct.iter_unpack('<iq',raw[36:])],[(u[3:],o(u).read().m_GameObject.deref_parse_as_object().m_Name) for u in dynamic('H',i)],[(k,get(k)[0].getbbox(),records[k]['name']) for k in ks[3:] if k],flush=True)
 im=flat(static(parts(n[0],i,7))).crop((306,194,854,828)).resize((242,280))
 ImageDraw.Draw(im).text((3,4),n,'yellow',ImageFont.load_default(16));sheet.paste(im,(242*(j%6),280*(j//6)))
 textures.clear()
sheet.save(out/'guide.png')
print('controls',len(inv['sprites']),len(read(parent/'audit.json')['fingerprints']))

