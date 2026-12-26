from task070_art import *
def selection():
 db=o('S2:8022').get_raw_data();face=o('S2:8021').get_raw_data()
 def ptr(i,j=0):return struct.pack('<iq',j,i)
 assert db[32:39]==b'HairsDB' and db[-12:]==ptr(7526)
 assert struct.unpack_from('<i',db,40)[0]==52
 hs=[struct.unpack_from('<iq',db,44+12*i) for i in range(52)]
 assert db[668:]==struct.pack('<i',15)+ptr(18776,4)+b''.join(ptr(i) for i in range(7446,7460))+ptr(7526)
 assert struct.pack('<i',15)+b''.join(ptr(i) for i in range(7467,7482)) in face
 assert rows['R:18776']['M']==[None] and o('R:18776').get_raw_data()[-24:]==bytes(24)
 male=[];alt=[]
 for j,i in hs:
  assert not j
  k=f'S2:{i}';r=rows[k];raw=o(k).get_raw_data()
  assert r['name'].encode() in raw
  assert any(struct.unpack_from('<iii',raw,p)==(int(r['alternate']),r['gender'],len(raw)-p-12-pad) for p in range(len(raw)-12,75,-4) for pad in range(4))
  if r['gender'] in (0,2):male.append(k)
  if r['alternate']:alt.append(k)
 assert alt==['S2:7526'] and len(male)==25 and male[21]=='S2:7491'
 assert o(alt[0]).get_raw_data().endswith(ptr(3858)+bytes(40)+struct.pack('<iii',1,3,4)+b'Bald')
 return dict(db='S2:8022',maleByDatabase=male,alternate=alt,faceDB='S2:8021',faces=['S2:7468','S2:7469'],beard='R:18776',ui22='MH05 inferred assuming database order and bald appended; UI ordering not directly observed')
if __name__=='__main__':
 verify(pkg,F);load6(pkg);sel=selection()
 data=read(reports/'probe.json');base=read(old/'audit.json')['fingerprints']
 hits=consumers();assert hits==data['consumers']
 for k in bald+normal:
  assert fp70(k)==data['fingerprints']['068'][k]==base[k]
  assert (base[k]==data['fingerprints']['A'][k])==(k in bald)
  assert [v[0] for v in hits[k]]==[v[0] for v in hits[normal[0]]] and len(hits[k])==5
  assert o(k).read().m_Name=='Portrait_Male_Face_'+['Outline','BaseColor','ShadeColor'][(normal+bald).index(k)%3]+('Bald' if k in bald else '')
 groups={'S1:59':bald};entries=scan(groups);before={k:geo(k) for k in bald};fit={}
 for k in bald:
  im=Image.open(work/'native'/idfile(k));assert im.tobytes()==design(k).tobytes()
  g=before[k];assert g['texture']==59 and g['atlas']==43872 and im.size==g['size']
  assert sum(e['users']==[k] for e in entries['S1:59'])==1
  assert all(not overlap(g['rect'],e['rect']) for e in entries['S1:59'] if k not in e['users'])
  assert all(u in base for e in entries['S1:59'] for u in e['users'])
  err=ImageChops.subtract(alpha(im),meshmask(k))
  fit[k]=dict(outside=sum(err.histogram()[1:]),bounds=im.getbbox())
 put(reports/'fit.json',fit);print(fit)
 put(work/'allow.json',dict(parent=F,selection=sel,consumers=hits,mapping={k:o(k).read().m_Name for k in bald},before=before,entries=entries,groups=groups,meta=[k for k in bald if fit[k]['outside']],slots={},levels=list(range(5)),rgb=[],extra={},design={k:digest(work/'native'/idfile(k)) for k in bald},colorCorrection=digest(here/'task058_color.py')))
 mark('allowed',[work/'allow.json',reports/'fit.json'],'build.py')
