"""Restore only a fresh, full-sized offline copy. No live install mutation."""
import uuid,shutil,json
import task041_install as d

def main():
    manifest=d.read(d.manifest)
    d.old=manifest['previous']
    d.new=manifest['candidate']
    d.require(d.original==manifest['original'] and set(d.new)==set(d.original),'Manifest mismatch')
    d.t.check(d.backup,d.original)
    d.t.check(d.pkg,d.new)
    d.logs=d.qa.BASE/('restore-'+uuid.uuid4().hex)
    d.t.w.no_reparse(d.logs)
    d.logs.mkdir(parents=True)
    d.t.logs=d.logs
    folder=d.logs/'fixture'
    folder.mkdir()
    for n in d.original:shutil.copyfile(d.pkg/n,folder/n)
    d.require(d.t.state(folder)==d.new,'Copy mismatch')
    d.restore(folder)
    actual=d.t.state(folder)
    d.require(actual==d.original,'Recovery mismatch')
    d.t.check(d.backup,d.original)
    d.t.check(d.pkg,d.new)
    d.require(d.t.state(d.t.game)==d.new,'Installation changed')
    d.save(d.logs/'result.json',dict(candidate=d.new,restored=actual,liveUnchanged=True))
    print(d.logs.name)

if __name__=='__main__':main()
