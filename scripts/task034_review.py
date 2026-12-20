from pathlib import Path
s=Path('scripts/task033_review.py').read_text('utf-8-sig')
exec(s[:s.index('def board')].replace('artifacts/task033','artifacts/task034'))
grid('shoulder','01    /    Rogue     +     Face01','Before and after   /   same skin parameters per column   /   offline disk reloads', [[(name+'    /    '+label,pic(prefix+'1'+tag)) for tag,label in [('base','Pale'),('warm','Warm'),('dark','Dark')]] for prefix,name in [('prior','Task033'),('new','Task034')]],438,428)
grid('pair','02    /    Task034     +     Hair03','Offline disk reloads   /   Face01 and Face06 share the corrected Rogue shoulder', [[(title,tile(n+'base',(244,233,975,1300))) for n,title in [('1','A1   /   Face01'),('6','B2   /   Face06')]]],554,808)
grid('color','03    /    Tint checks','Offline palette probes   /   top Face01, bottom Face06', [[(tag,tile(n+tag,(282,268,853,948))) for tag in ('base','custom','warm','dark')] for n in ('1','6')],338,402)
