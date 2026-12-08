"""Read-only visibility and conservative per-mip eligibility analysis."""
import hashlib,json,math,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];REP=ROOT/'reports/task016'
assert not REP.exists()
GAME=Path(r'__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data')
ALLOWED={'sharedassets2.assets','sharedassets2.assets.resS','level1','level2','level3'}
def audit(event,args):
    if event=='open' and isinstance(args[0],(str,bytes,os.PathLike)):
        p=Path(os.path.abspath(os.fsdecode(args[0])))
        if str(p).lower().startswith(str(GAME.parent).lower()+os.sep):
            if p.parent!=GAME or p.name not in ALLOWED or args[2]&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC):raise PermissionError(str(p))
    if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen','os.system'):raise PermissionError(event)
sys.addaudithook(audit)
import UnityPy,texture2ddecoder
from PIL import Image
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
old=read(ROOT/'reports/task013/containers/instances.json')
sources={r['file']:r for r in read(ROOT/'reports/task013/containers/sources.json')}
ui=[r for r in old if r['class']=='PortraitUI'];rows=[]
for name in sorted({r['file'] for r in ui}):
    raw=(GAME/name).read_bytes();assert sha(raw)==sources[name]['sha256'];a=UnityPy.load(raw).file
    cache={}
    def data(pid):
        if pid not in cache:cache[pid]=a.objects[pid].parse_as_dict()
        return cache[pid]
    def transform(go):
        return next(p['component']['m_PathID'] for p in data(go)['m_Component'] if a.objects[p['component']['m_PathID']].type.name in ('Transform','RectTransform'))
    for r in [r for r in ui if r['file']==name]:
        root=transform(r['fields']['m_GameObject']['path_id']);d=data(root)
        beard=r['fields']['PortraitBeard'];assert beard['file_id']==0
        bhead=a.objects[beard['path_id']].parse_monobehaviour_head();bt=transform(bhead.m_GameObject.m_PathID)
        chain=[];cur=bt
        while cur and len(chain)<50:
            dd=data(cur);go=data(dd['m_GameObject']['m_PathID']);canvases=[]
            for c in go['m_Component']:
                o=a.objects[c['component']['m_PathID']]
                if o.type.name=='Canvas':canvases.append(data(o.path_id))
            chain.append({'transform':cur,'gameobject_name':go['m_Name'],'rect':dd,'canvases':canvases})
            if dd['m_Father']['m_FileID']:break
            cur=dd['m_Father']['m_PathID']
        rows.append({'file':name,'portrait_ui':r['path_id'],'root':root,'sizeDelta':d['m_SizeDelta'],
                     'anchors_fixed':d['m_AnchorMin']==d['m_AnchorMax'],'beard_ancestor_chain':chain})
raw=(GAME/'sharedassets2.assets').read_bytes();a=UnityPy.load(raw).file;t=a.objects[101].read();sd=t.m_StreamData
with (GAME/sd.path).open('rb') as f:f.seek(sd.offset);payload=f.read(sd.size)
v=read(ROOT/'reports/task014/validation.json');assert sha(payload)==v['stream']['range_sha256']
atlas=a.objects[7012].read();rects=[]
for ptr in atlas.m_PackedSprites:
    s=ptr.deref_parse_as_object();rd=next(v for k,v in atlas.m_RenderDataMap if k==s.m_RenderDataKey);r=rd.textureRect
    rects.append({'sprite':ptr.m_PathID,'name':s.m_Name,'rect':[r.x,r.y,r.width,r.height]})
coverage={}
for rec in v['components']:
    im=Image.open(ROOT/f"artifacts/task014/{rec['component']}_mesh_mask.png");dx,dy=rec['atlas_translation_bottom_left']
    coverage[rec['sprite']]={(x+dx,im.height-1-y+dy) for y in range(im.height) for x in range(im.width) if im.getpixel((x,y))}
mips=[];offset=0;eligible={}
for level in range(t.m_MipCount):
    w=max(1,t.m_Width>>level);h=max(1,t.m_Height>>level);length=((w+3)//4)*((h+3)//4)*16
    b=payload[offset:offset+length];assert len(b)==length
    img=Image.frombytes('RGBA',(w,h),texture2ddecoder.decode_bc3(b,w,h),'raw','BGRA');pixels=img.load();factor=1<<level
    result={'level':level,'width':w,'height':h,'offset':offset,'length':length,'sha256':sha(b),'components':[]}
    for rec in v['components']:
        pid=rec['sprite'];r=next(r['rect'] for r in rects if r['sprite']==pid);points=[];full=0;visible=0;guard=0
        for yy in range(max(0,math.floor(r[1]/factor)),min(h,math.ceil((r[1]+r[3])/factor))):
            for xx in range(max(0,math.floor(r[0]/factor)),min(w,math.ceil((r[0]+r[2])/factor))):
                if level>5:continue
                # The whole mip texel footprint must be inside the original mesh mask.
                if not all((x,y) in coverage[pid] for y in range(yy*factor,(yy+1)*factor) for x in range(xx*factor,(xx+1)*factor)):continue
                full+=1
                if pixels[xx,yy][3]==0:continue
                visible+=1
                if xx<2 or yy<2 or xx>=w-2 or yy>=h-2:continue
                # Protect every OTHER atlas sprite, including the other Beard01 component.
                if any(q['sprite']!=pid and math.floor(q['rect'][0]/factor)-2<=xx<math.ceil((q['rect'][0]+q['rect'][2])/factor)+2 and math.floor(q['rect'][1]/factor)-2<=yy<math.ceil((q['rect'][1]+q['rect'][3])/factor)+2 for q in rects):continue
                guard+=1;bx=xx//4;by=yy//4
                if any(pixels[x,y][:3]!=(0,0,0) for y in range(by*4,min(h,by*4+4)) for x in range(bx*4,min(w,bx*4+4))):continue
                points.append([xx,yy])
        result['components'].append({'sprite':pid,'component':rec['component'],'region_size_mip':[r[2]/factor,r[3]/factor],
            'full_mesh_footprint_texels':full,'nonzero_alpha_texels':visible,'sampling_guard_pass_texels':guard,'eligible_texels':len(points)})
        eligible[f'{level}:{pid}']=points
    mips.append(result);offset+=length
assert offset==len(payload)
REP.mkdir(parents=True)
def save(n,d):(REP/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
save('ui-analysis.json',{'count':len(rows),'fixed_anchor_roots':sum(r['anchors_fixed'] for r in rows),'instances':rows,
    'largest_width':max(rows,key=lambda r:r['sizeDelta']['x'])['sizeDelta'],'largest_height':max(rows,key=lambda r:r['sizeDelta']['y'])['sizeDelta']})
save('mip-analysis.json',{'texture_settings':a.objects[101].parse_as_dict()['m_TextureSettings'],'mip_count':t.m_MipCount,
    'source_assets_sha256':sha(raw),'stream_sha256':sha(payload),'atlas_rects':rects,'mips':mips,
    'guard_policy':'Whole base-level footprint inside target mesh; nonzero alpha; 2 mip-texel margin outside all other sprite rectangles; black-only BC3 block',
    'limits':'Levels >5 not considered candidates; serialized sampling constraints only; runtime sampler overrides unknown'})
save('eligible-texels.json',eligible)
print('UI',len(rows),max((r['sizeDelta']['x'],r['sizeDelta']['y']) for r in rows),'fixed',sum(r['anchors_fixed'] for r in rows))
print('texture settings',a.objects[101].parse_as_dict()['m_TextureSettings'])
for m in mips:print(m['level'],[(c['component'],c['region_size_mip'],c['eligible_texels']) for c in m['components']])
