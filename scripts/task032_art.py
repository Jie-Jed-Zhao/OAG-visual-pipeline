"""Text only. No game images or project files are inputs."""
import sys,runpy
from pathlib import Path
p=Path('artifacts/task032')
base="""A beautifully drawn Japanese anime RPG character portrait for a cheerful medieval fantasy adventure. One adult female rogue in her mid twenties. Ivory silver WHITE hair, smooth shoulder length straight loose hair falling behind shoulders, off-center parted bangs curving diagonally from her right to her left across forehead, one pointed cheek framing lock on each side, visible ear on screen LEFT. No ornaments. Lively turquoise cyan eyes and confident knowing closed smile. Pale warm peach skin. Three-quarter view facing screen RIGHT, nose to right, gaze to viewer. A high folded storm blue scarf wraps the base of neck. Sleeveless slate blue fitted tunic, tan leather vambraces with dark round studs on upper arms, brown double utility belt, red ribbon ends with round brass rivets. Fine charcoal tapered anime ink, graphic clean Japanese cel animation colors, soft lilac silver hair shadow shapes, crisp angular highlights, clear light cheek planes, a tiny nose shadow. Friendly and clever, no glam makeup, no gritty details. Solid flat teal background. No text, no borders, no props, no weapons. """
jobs={'iris':'Very close portrait from crown to scarf, all hair tips and crown in frame. A slight playful sideways smile.','silver':'Waist up portrait to below belt. Both arms lowered, near shoulder is screen left. Warm relaxed gaze, elegant athletic proportions.','lark':'Head close-up from crown to scarf. Expressive almond eyes, slightly arched eyebrows, small upturned lips, simple cel shapes, graphic locks. Keep crown visible.'}
name=sys.argv[1];prompt=base+jobs[name]
with (p/(name+'.attempt')).open('x') as f:f.write(prompt)
sys.argv=['scripts/gemini_image.py','--prompt',prompt,'--aspect-ratio','3:4' if name=='silver' else '1:1','--output',str(p/(name+'.png'))]
runpy.run_path(sys.argv[0],run_name='__main__')
