"""Only assembled disk reloads, no draft or concept input."""
from pathlib import Path
q=Path('scripts/task032_review.py').read_text('utf-8-sig')
exec(q[:q.index('P=(244')].replace(",'artifacts/task032'",",'artifacts/task033'"))
def board(n,title,sub,data,w,h,box):
 grid(n,title,sub,[[(label,tile(f,box if f!='male' else (323,245,861,962))) for f,label in row] for row in data],w,h)
A=('A1','A1   /   Face01');B=('B2','B2   /   Face06')
O=('orig1','Original   /   Face01');M=('male','CP011   /   Shield bearer')
board('line','01    /    One party','Static game assets   /   offline disk reloads   /   head crops',[[O,A,B,M]],470,626,(350,265,810,878))
board('compare','02    /    Identity and expression','Row 1    Face01     +     Row 2    Face06        |        Hair03, pale skin, cyan eyes',[[O,('prev1','Task032'),A],[('orig6','Original   /   Face06'),('prev6','Task032   /   unadapted'),B]],482,484,(334,266,818,752))
board('pair','03    /    Two faces, one outfit','Task033   /   assembled portrait layers at identical scale',[[A,B]],646,942,(235,236,967,1300))
board('scale','04    /    Display study','Approximate portrait size   /   equal crop   /   no in-game UI',[[O,('prev1','Task032'),A,B]],362,524,(254,243,980,1299))
board('options','05    /    Interchange and tint probes','Top    Face01     /     Bottom    Face06        |        Temporary offline parameter changes', [[(f+suffix,label) for suffix,label in [('87','Hair01'),('90','Hair04'),('hair','Hair03   /   chestnut'),('iris','Amber eyes'),('skin','Warm skin')]] for f in ['A1','B2']],310,334,(333,248,823,776))
board('focus','06    /    Eyes and mouth','BC3 reload   /   same base and fringe',[[A,B]],644,433,(453,434,754,636))
