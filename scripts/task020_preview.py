"""Reuse existing composition with reloaded candidate sprites, new output only."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'artifacts/task020/review'
OUT.mkdir(exist_ok=False)
p=ROOT/'scripts/task019_art.py';code=p.read_text('utf-8')
code=code.replace("OUT=ROOT/'artifacts/task019'","OUT=ROOT/'artifacts/task020/review'")
code=code.replace("(OUT/'reference-map.json')","(ROOT/'artifacts/task019/reference-map.json')")
code=code.replace("p=OUT/'inputs'/f'{pid}_input.png'","p=ROOT/'artifacts/task020/runs/candidate-v2'/f'{pid}_reloaded.png'")
sys.argv=[str(p),'preview']
exec(compile(code,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})
