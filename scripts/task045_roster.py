"""Read only the recruited comparison cases and scoped weapon references."""
from task045_build import *
import task024_save as s
if __name__=='__main__':
    files=s.loadfiles()
    slot=s.folder/'autosave.save'
    signature=digest(slot)
    records,get=s.parse(slot.read_bytes())
    team=[]
    for i,d in s.roster(files,'autosave'):
        if not d['recruited']:continue
        job=s.obj(files,d['CharacterClass']).peek_name()
        if job not in ('ShieldBearer','Rogue','Mage','Archer','Priest','HighMageClass'):continue
        team.append(dict(name=get(records[i]['Name']),job=job,weaponName=s.obj(files,d['weapon']).peek_name() if d['weapon'] else None,
                         **{k:d[k] for k in ('Hair','Face','Beard','SkinColor','HairColor','weapon')}))
    survey=read(s.root/'artifacts/task044/survey.json')
    slots={p:[x for x in items if x[0] in survey['manager']['weapons']] for p,items in survey['poses'].items()}
    assert all(len(ls)==1 and ls[0][1]=='S1:1677' for ls in slots.values())
    refs={}
    for k,pos,ext,pid in [('S2:8960',524,4,1644),('R:19847',508,0,3158)]:
        obj=s.obj(files,k)
        data=obj.get_raw_data()
        assert struct.unpack_from('<iiq',data,pos-4)==(1,0,pid)
        assert struct.unpack_from('<iq',data,pos-40)==(ext,20989)
        if ext:assert obj.assets_file.externals[ext-1].path=='resources.assets'
        sprite=k.split(':')[0]+':'+str(pid)
        refs[k]=[pos,sprite,s.obj(files,sprite).peek_name(),pos-40,'R:20989',s.obj(files,'R:20989').peek_name()]
    assert digest(slot)==signature
    save(base/'roster.json',dict(autosave=signature,team=team,slots=slots,weaponRefs=refs))
    print(team,refs)
