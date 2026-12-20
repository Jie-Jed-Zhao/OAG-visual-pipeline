"""Visual review from decoded sprites and fitted meshes, no paid service."""
from pathlib import Path
q=Path('scripts/task030_review.py').read_text('utf-8-sig')
exec(q[:q.index('labels=')].replace('artifacts/task030','artifacts/task032'))
def grid(name,title,sub,groups,w,h):
 im=sheet(32+(w+16)*len(groups[0]),100+(h+52)*len(groups),title,sub)
 for j,row in enumerate(groups):
  for i,(label,image) in enumerate(row):panel(im,24+i*(w+16),94+j*(h+52),w,h,image,label)
 im.save(o/(name+'.png'))
def tile(n,box=None):
 a=pic(n);return a.crop(box or a.getbbox())
P=(244,228,974,1300);H=(339,255,807,728);Q=(645,320,1610,1410)
grid('compare','01    /    Rogue     +     Hair 03     +     Face 01','Offline portrait assembly   /   matched framing and colors   /   14 layers',[[('Original',tile('vanilla',P)),('Task032    /    reloaded',tile('final',P))]],675,991)
grid('detail','02    /    Portrait finish','From decoded atlas blocks. The scarf and clasp stay on the outfit.',[[(t,tile(n,b)) for n,t in [('vanilla','Original'),('final','Task032')]] for b in [H,(290,652,802,1088)]],580,534)
grid('battle','03    /    Combat appearance','Default prefab daggers for context. Offline rest transforms, no animation playback.',[[(t,tile(n,Q)) for t,n in [('Original','vanilla-battle'),('CP011    /    shared eyes','inherited'),('Task032    /    hair and outfit','Idle')]]],455,514)
poses=['Idle','Attack','Hit','Casting1','Hostile_Casting','empty']
grid('poses','04    /    Actions and sockets','Serialized pose branches with selected expressions. Last panel hides the prefab weapon parts.',[[(n if n!='empty' else 'Idle    /    sockets hidden',tile(n)) for n in poses[j:j+3]] for j in (0,3)],402,458)
grid('expression','05    /    Face 01','Same idle mount. Expression sprites inherited from CP011.',[[(n,tile('face-'+n,(978,360,1406,810))) for n in ('Idle','Attack','Hit','Chanting')]],324,290)
grid('lineup','06    /    First articles','CP011 regression and Task032 disk reload. Approximate display sizes in pixels, no game UI.',[[('Shield bearer    /    CP011',tile('../task029/final/portrait',(210,170,1060,1300))),('Rogue    /    Task032',tile('final',(210,170,1060,1300)))]],426,565)
im=pic('lineup').convert('RGB');board=Image.new('RGB',(im.width,im.height+264),'#101a2d');board.paste(im)
for i,n in enumerate(['../task030/final','Idle']):
 for j,z in enumerate([100,180]):
  panel(board,34+442*i+190*j,im.height,186,z,tile(n),str(z)+' px')
board.save(o/'lineup.png')
grid('options','07    /    Independent slots','Offline color probes, then two unadapted components. Check lash position, hairline and ears.',[[(n,tile(n,H)) for n in ('final','hair-test','eye-test','skin-test')],[(n,tile(n,(950,331,1398,751))) for n in ('Idle','hair-q','eye-q','skin-q')],[('Hair 01',tile('hair01',H)),('Face 02',tile('face02',H)),('Hair 01    /    idle',tile('short',(950,331,1398,751))),('Hair 03    /    idle',tile('Idle',(950,331,1398,751)))]],332,339)
grid('motion','08    /    Branch comparison','Upper row original, lower row Task032. Same local transforms and expression choice. No animation sampling.',[[(name,tile(prefix+name,(630,312,1610,1450))) for name in poses[:5]] for prefix in ('original-','')],308,358)
