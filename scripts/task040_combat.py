from task040_study import *
verify(package,{n:v['candidate'] for n,v in read(out/'build.json')['files'].items()})
q=readsrc('combat').split('import *')[1]
exec(q.replace("('036',parentpkg),('039',package)","('039',before),('040',package)").replace("mode=='036'","mode=='039'").replace('Q036','Q039'))
