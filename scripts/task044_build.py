"""Use Task043 local color codec with a new target set and private output."""
import sys
import task044_render as r
from task044_art import design
if __name__=='__main__':
 r.init()
 from task044_render import *
 assert re.fullmatch('v[0-9]+',sys.argv[1])
 assert check()==read(out/'start.json')
 switch(cp)
 targets=design(r)
 assert set(targets).isdisjoint(protected|ward)
 assert all(k.startswith('R:') for k in targets)
 assert all(not diff(alpha(get(k)[0]),alpha(im)) for k,im in targets.items())
 q=src('043_build')
 q=q[q.index('def safe('):q.index("if __name__")].replace("assert snapshot()==read(out/'start.json')","assert not (out/sys.argv[1]).exists()").replace('sys.argv[2]','sys.argv[1]')
 exec(q)
 build()
