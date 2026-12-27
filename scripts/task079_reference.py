"""Review references only. Run from the project root after Task079 preflight."""
import hashlib, io, json, struct
from pathlib import Path
import UnityPy
from PIL import Image

if not __debug__:
    raise RuntimeError("Assertions required")
inputs = {}

def source(p):
    p = Path(p)
    data = p.read_bytes()
    inputs[p.as_posix()] = hashlib.sha256(data).hexdigest()
    return data

def report(n):
    return json.loads(source('reports/' + n + '.json').decode('utf-8-sig'))

def save(p, data):
    assert p.resolve().is_relative_to(Path.cwd()) and not any(
        d.is_symlink() or d.is_junction() for d in [p, *p.parents])
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        with p.open('xb') as stream:
            stream.write(data)
    assert p.read_bytes() == data, p
    return hashlib.sha256(data).hexdigest()

pre = report('task079/preflight')
cp = report('checkpoint018/evidence')
assert pre['files'] == cp['verified']['fullPackage']
assert pre['parent'] == '1b846b3068ccd96f15c65e99e5fe0f80f145b1bd934fc833caaab27943cf0444'
review = report('task075/review')
ledger = report('task075/ledger')
old = report('task075/fingerprints')['after']
new = report('task076/fingerprints')['after']
source('scripts/task075.py')  # still() and views() were inspected, never run.
frozen = {**cp['reportsSHA256'], **cp['localReportsSHA256'], **cp['sourceSHA256']}
for p,h in inputs.items():
    if p.startswith(('reports/task075/', 'reports/task076/', 'scripts/')):
        assert h == frozen[p], p
refs = {}
for key, label in [('10F','mage'),('15F','bishop')]:
    # Task075.still() uses the same female head, Hair13 and Face02 layers in both views.
    parts = ['S1:2385','S1:2101','S1:2303','S2:2120','S2:1467','S2:1926','S2:1656',
             'S2:2035','S2:1613','S2:1173','S2:2278'] + [k for k in ledger[key]['slots'] if k]
    assert len(parts)==14 and all(old[k] == new[k] for k in parts)
    p = Path('artifacts/task075/review') / (key + '.png')
    im = Image.open(io.BytesIO(source(p))).convert('RGB')
    assert inputs[p.as_posix()] == review['files'][str(p)]
    assert im.size == (1300,1300) and im.getpixel((0,0)) == (73,95,119)
    data = io.BytesIO()
    im.resize((512,512), Image.Resampling.LANCZOS).save(data,'PNG')
    target = Path('artifacts/task079/review')/('style-' + label + '.png')
    refs[key] = dict(source=p.as_posix(), slots=parts, label=ledger[key]['zh'],
                     image=target.as_posix(), sha256=save(target,data.getvalue()))

# A package-local circle-widget example. The layout of the formation scene is not implied.
name = 'sharedassets2.assets'
path = Path(cp['futureParent']) / name
raw = source(path)
assert inputs[path.as_posix()] == pre['files'][name]
sf = UnityPy.load(raw).file
objs = sf.objects
def rect(tr):
    t = objs[tr].read()
    node = t.m_GameObject.m_PathID
    def xy(v): return [round(v.x,4),round(v.y,4)]
    return dict(id=tr,node=node,name=objs[node].peek_name(),parent=t.m_Father.m_PathID,
                anchors=[xy(t.m_AnchorMin),xy(t.m_AnchorMax)],delta=xy(t.m_SizeDelta),
                pivot=xy(t.m_Pivot),offset=xy(t.m_AnchoredPosition),scale=xy(t.m_LocalScale))

tree = {}
for key, row in report('task078/inventory')['display'].items():
    if not key.startswith('S2:'): continue
    ui = int(key.split(':')[1])
    fid,img = struct.unpack_from('<iq',objs[ui].get_raw_data(),32)
    assert fid==0 and row['refs']['32']=='S2:'+str(img)
    go = objs[img].parse_monobehaviour_head().m_GameObject.m_PathID
    tr = objs[go].read().m_Component[0].component.m_PathID
    chain = []
    for _ in range(6):
        chain.append(rect(tr))
        tr=chain[-1]['parent']
    assert [v['name'] for v in chain[:4]] == ['Portrait_Face','Portrait','Mask','NotInteractable']
    assert chain[5]['name']=='AssignedCharactersGroup'
    assert all(v['scale']==[1,1] and v['pivot']==[.5,.5] for v in chain[:5])
    assert all(chain[k]['anchors']==[[0,0],[1,1]] for k in (0,2,3))
    assert chain[1]['anchors']==[[.5,.5],[.5,.5]] and chain[0]['delta']==chain[3]['delta']==[0,0]
    assert chain[1]['offset']==[9.2,-6] and chain[1]['delta']==[94,88]
    assert chain[2]['delta']==[-2,-2] and chain[4]['delta']==[40,45]
    tree[key] = chain
assert len(tree)==5
box = [(47-9.2-19)*1024/94, (44-6-21.5)*1024/88,
       (47-9.2+19)*1024/94, (44-6+21.5)*1024/88]
evidence = dict(inputs=inputs,parent=pre['parent'],references=refs,
    style='Task075 终版离线合成，14 个实际使用层逐一核对 Task076 终版指纹。示例发色、眼色及服装仅示画法。全画布缩放，底色 RGB 73、95、119。',
    serialized=tree, simulated=dict(size=[38,43],box1024=box,
        limits='仅取 S2 任务分派小像的预制 RectTransform 边界，假定整图拉伸覆盖 Image，忽略运行时缩放和动态切图。未取得 L2 编队及详情窗口的实际几何，不将其当成游戏截图。'))
save(Path('reports/task079/reference.json'),json.dumps(evidence,ensure_ascii=False,indent=1).encode('utf8'))
print('Reference checks passed',box)
