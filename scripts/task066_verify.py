from task066_base import *
s=read(report/'summary.json')
assert check66()==read(report/'before.json')==read(report/'after.json')
verify(root,s['SHA256'])
manifest=read(root/s['manifest'])
assert manifest['identity']==identity and len(manifest['cases'])==s['frames']
for v in manifest['cases'].values():assert digest(clean/v['full'])==v['sha256']
print('verified',s['coverage'],s['pages'],s['frames'])
