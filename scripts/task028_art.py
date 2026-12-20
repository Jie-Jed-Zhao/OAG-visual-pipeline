from pathlib import Path
import sys,runpy,hashlib
p=Path('artifacts/task028')
p.mkdir(exist_ok=True)
(p/'.gitignore').write_text('*\n')
a=Path('artifacts/task027/A2.png')
assert hashlib.sha256(a.read_bytes()).hexdigest()=='f2214aad8cf78e10815c48aef251a981394e51fa9398b3a5d2ebc04ab52072d2'
base="""Use the attached A2 as the only style reference. Draw a NEW Japanese 2D anime animation key visual of this same silver-haired adult knight, isolated entire head ending at mid-neck. Three-quarter facing viewer right, green eyes meeting us, calm slightly amused. All silver hair tips visible. Solid flat blue #2863AB backdrop. No lettering, frame, shoulders or armor. Economical fine tapered ink, large flat peach skin area. Leave cheeks, brow ridge and eye sockets unshaded. One tiny angular shadow below nose and a single cel shadow under jaw. No gradients or realism. Fine sparse silver stubble. """
jobs={'calm':'Relax his eyelids and give him a longer elegant angular jaw and a subtle asymmetric smile. Tilt the chin down slightly.','bright':'More open attentive eyes, level chin, compact tapered lower face, slight friendly grin. Broad simple swept locks.'}
k=sys.argv[1]
assert __debug__ and k in jobs
with (p/(k+'.attempt')).open('x') as f:f.write(base+jobs[k])
sys.argv=['scripts/gemini_image.py','--prompt',base+jobs[k],'--reference',str(a),'--aspect-ratio','1:1','--output',str(p/(k+'.png'))]
runpy.run_path(sys.argv[0],run_name='__main__')
