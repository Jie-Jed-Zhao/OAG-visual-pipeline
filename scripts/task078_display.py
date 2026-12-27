"""Task078 B. Read saved metadata and inventories only. No Unity or assembly access."""
from collections import Counter
import hashlib, json
from pathlib import Path

if not __debug__:
    raise RuntimeError("assertions required")
out = Path("reports/task078")
inputs = {}

def read(key):
    p = Path("reports", key + ".json")
    data = p.read_bytes()
    inputs[p.as_posix()] = hashlib.sha256(data).hexdigest()
    return json.loads(data.decode("utf-8-sig"))

base = read("task078/baseline")
src = read("task013/metadata-expanded/source")
types = {t["name"]: t for t in read("task013/metadata-expanded/types")}
sources = {s["file"]: s["sha256"] for s in read("task013/containers/sources")}
instances = read("task013/containers/instances")
inv = read("task023/inventory")
cons = read("task072/consumers")
chars = read("task072/special-characters")["characters"]
human = read("task077/runtime-acceptance")
assert human["candidate"] == base["identity"]["CP018"]
for p, h in inputs.items():
    if p != "reports/task078/baseline.json":
        assert base["inputs"][p] == h, p

# Each entry is indexed by metadata token too, since BattleCharacter.Init is overloaded.
methods = {}
def method(key, offsets, meaning, token=None):
    owner, name = key.split(".")
    m, = [m for m in types[owner]["methods"] if m["name"] == name and (not token or m["token"] == token)]
    il = {i["offset"]: [i["op"], i["operand"]] for i in m["il"]}
    methods[key] = dict(token=m["token"], n=len(il), selected={p: il[p] for p in offsets}, finding=meaning)
    return il

method("PortraitUI.setBaseCharacter", [1,6,16,21,30,38,44], "运行时类型等于 Character 时转 setCharacter，另一分支尝试 BaseNonPlayableCharacter 后转 setEnemy。不能推广到任意 NPC。")
il = method("PortraitUI.setCharacter", [30,39,60,91,97,102,108,114,119,123,135,153,158,170,177,189,194,218,235,240,262,309,315,320,330,335,341,387,392,768,774,779,787,793,798,806,812,817,822,860],
    "先清空 AllImages，可按死亡状态切换灰材质。91–119 两者皆空才走 123–218 原生装配。否则进入 240，309–320 的 UserPortrait 非空优先，自动居中用 CustomPortraitImage（可动态创建），否则用 PortraitFace。UserPortrait 空时 805–822 取专像给 PortraitFace。860 隐藏空图层。结论以调用期间返回值稳定为前提。")
assert [il[i][1] for i in [91,102,119,320,812,817,822]] == ["Character::GetCustomPortrat",240,240,805,"Character::GetCustomPortrat","SpriteScriptableObject::GetSprite","UnityEngine.UI.Image::set_sprite"]
assert not method("Character.GetCustomPortrat", [], "仅有返回类型 SpriteScriptableObject、签名和 token。导出 IL 为空，不断定具体取值条件。")
method("Character.SetCustomPortrait", [2], "写入 Character.CustomPortrait。未获调用时点。")
method("SpriteScriptableObject.GetSprite", [1,7,12,21,26,31,36,42], "Sprite 为空时按 ID 查询数据库并回填。数据库返回值与注册覆盖未证。")
method("PortraitUI.setEnemy", [60,76,82,87,90,96,101,109,114,119,124], "BaseNonPlayableCharacter.GetPortrait 非空时给 PortraitFace，空时改取 GlobalVariableTable.UnkmownPortrait（原拼写）。不证明 GetPortrait 选择哪些记录。")
method("PortraitUI.changeArmor", [6,29,46,63,80,98,115,132,149], "按性别读取职业主图、前景、肤色底和影。")
method("PortraitUI.changeGender", [20,72,124], "男常规、男备用光头与女头型区分。")
method("PortraitUI.changeFace", [42,210,219,226,285,317,500,672,681,688,747,779,970], "男女脸图分支和 FaceExtra 的 HideHair、FrontOfFace、Helmet、FrontOfAll 标志。")
method("PortraitUI.changeHair", [1,6,53,104,145,174,215,244,289,455], "HideHair 为真时跳到末尾，影响该调用内的发须赋图。")
method("Character.SetTargetClass", [2], "仅见 TargetClass 写入，不能由此复原预览。")
change = method("Character.ChangePrimaryClass", [16,22,45,61,70,76,82,88,94], "改写 CharacterClass，满足非空且 ID 相同时清 TargetClass，后续更新技能、装备、称号和失效缓存。无直接专像写入，不排除间接或后续替换。")
assert all("Portrait" not in str(v) for v in change.values())
method("Character.GetFace", [1,12,15,22], "TempFace 非空时优先，否则用 Face。")
method("Character.GetFaceExtras", [29,99,113,157,171,215,229], "特质附件、未隐藏的职业头盔及两个饰品的 FaceExtra 均可参与。")
method("CharacterClass.GetOutfit", [1,15,35,57,69,75,78,85], "缺根时尝试按职业 ID 补全，按性别取职业根。未恢复完整上游创建调用。")
method("AppearanceManager.initAppearance", [7,18,23,40,47,59,70,75,92,109,126], "先脸及附加物、眼色和脸状态，再发须及发色、武器与肤色。")
method("AppearanceManager.ChangeFace", [2,33,62,68,78,91,114,123,134,151,167,176,192], "清理 Face 子物体，再挂 Face.BattlePrefab 和按性别选择的附加物。任一附件可置 HideHair。")
method("AppearanceManager.ChangeHair", [26,56,62,72,95,110,116,126,142,148,154,156], "清理 Hair 子物体，再挂 HairPrefab、非空胡须预制体，按 !HideHair 激活。已挂载不保证可见。")
method("AppearanceManager.changeHairColor", [1,7,13,33], "向 HairMonoB 及非空 BeardMonoB 转发。")
method("HairMonoB.ChangeHairColor", [1,6,9,14,30,37,42], "遍历 SpriteRenderers 并逐件着色，空列表不会在此循环染色。")
method("AppearanceManager.UpdateFace", [7,18,23,29,52,83], "另有刷新脸部并更新战斗 Renderer 列表的入口。")
method("AppearanceManager.ChangeFaceState", [1,7], "转发给 FaceMonoB。")
method("FaceMonoB.changeFaceState", [1,60,65,66,109,114,115,158,163,164,207,212,213], "状态 0/1/2/3 分别激活 Idle/Attack/Hit/Chanting 对象，不保证每个状态有独立图。")
method("BattleCharacter.Init", [162,179,185,191,204], "八参重载另将角色交给 HiddenCharacterBattlePortrait.SetCharacter。不能据此等同于对话、战斗特写或某张 NPCBattlePortrait。",100665922)

def fields(t):
    return {f["name"]:f["type"] for f in types[t]["fields"]}

assert fields("Character")["CustomPortrait"] == "SpriteScriptableObject"
assert fields("SpriteScriptableObject")["Sprite"] == "UnityEngine.Sprite"
face_pos = list(fields("Character")).index("Face")
assert list(fields("Character"))[face_pos:face_pos+4] == ["Face","Hair","HairColor","Beard"]
assert fields("Character")["HairColor"] == "UnityEngine.Color"
lookup = {}
for k, c in chars.items():
    if not c["db"]: continue
    refs = {t:(p,v) for p,v,t,_ in c["refs"]}
    assert refs["Hair"][0] == refs["Face"][0] + 12 and refs["Beard"][0] == refs["Hair"][0] + 28
    hair = refs["Hair"][1]
    x, = [a for a in instances if a["class"]=="Hair" and f"S2:{a['path_id']}"==hair]
    assert x["file"] == "sharedassets2.assets" and x["consumed_bytes"] == x["object_bytes"]
    assert inv["rows"][hair]["roots"] == [f"S2:{x['fields']['HairPrefab']['path_id']}"]
    cc = refs["CharacterClass"][1]
    roots = dict(zip("MF", inv["rows"][cc]["roots"], strict=True))
    lookup[k] = dict(name=c["name"], dedicated=[refs["SpriteScriptableObject"][1], c["portrait"][0]],
        face=refs["Face"][1], hair=hair, beard=refs["Beard"][1], classRecord=cc, rootOptions=roots)
assert len(lookup) == 5
mounts = ["WholeBody/Head/Hair","WholeBody/Head/Face"]
assert cons["managers"] == inv["managers"] and len(cons["managers"]) == 54
assert all(m["mounts"] == mounts for m in cons["managers"].values())

def ident(v):
    if v.get("status") == "null": return None
    name = v["file"].replace("sharedassets","S").replace(".assets","").replace("level","L")
    return f"{name}:{v['path_id']}"

ui = {}
ui_offsets = dict(PortraitFace=32,CustomPortraitImage=444,PortraitOutfitSkinColorBase=472,
                  PortraitOutfitSkinColorShade=484,PortraitOutfit=508,PortraitOutfitFront=520,character=624,AllImages=744)
for x in instances:
    if x["class"] != "PortraitUI": continue
    f, t = x["fields"], x["targets"]
    assert not f["m_Name"] and ident(t["character"]) is None
    p = 32
    for field in types["PortraitUI"]["fields"]:
        if field["attributes"] != "Public": continue
        v = f[field["name"]]
        assert ui_offsets.get(field["name"],p) == p
        p += len(v)*12 + 4 if isinstance(v,list) else 12
    assert p == x["consumed_bytes"] == x["object_bytes"] and p in (1240,1252)
    assert [len(f[key]) for key in ("PortraitHairFront","PortraitHairBack","PortraitFaceImages","PortraitFaceExtraImages","PortraitFaceExtraImagesFront")] == [3,1,5,10,10]
    for key in ("PortraitFace","PortraitOutfit","CustomPortraitImage"):
        assert fields("PortraitUI")[key] == "UnityEngine.UI.Image"
        if ident(t[key]):
            assert t[key]["type"] == "MonoBehaviour" and f[key] in f["AllImages"]
    assert [ident(v) for key,v in t.items() if key.startswith("Face")] == inv["rows"]["S2:11439"]["M"] + inv["rows"]["S2:11439"]["F"]
    ui[ident(x)] = [ident(t[key]) for key in ("m_GameObject","PortraitFace","PortraitOutfit","CustomPortraitImage")]
assert len(ui)==383 and sum(bool(v[3]) for v in ui.values())==35
presets = cons["portraitUI"]
assert len(presets)==8 and all([r[-1] for r in rows[:4]]==["R:2894","R:3280","R:2868","R:3523"] for rows in presets.values())
assert len(ui.keys() | presets.keys()) == 386

observations = {
    "H77": dict(source="reports/task077/runtime-acceptance.json", candidate=human["candidate"],
        detail="人工在 Task076 候选中确认角色肖像、编队、目标职业预览可用，攻击、受击及弓手反应射击特写抽查正常。未绑定固定角色。"),
    "H78": dict(source="Task078 原任务 §7", installation=None,
        detail="Daryl 为蓝发男弓手，Alissa 曾见女主教，另见女主教奥拉。人工确认叙事角色可转职。奥拉未绑定，Alissa 的默认法师与主教观察可并存。"),
    "H78a": dict(source="Task078 补充 Special Character Class Preview", installation=None, identities=None,
        detail="目标职业选择能为特定剧情人物显示可用战斗外观。身份初报未知，后由 H78b 确认。"),
    "H78b": dict(source="Task078 后续 Confirmed Character Identities", installation=None,
        identities=["Daryl","Alissa"], advancedClasses=None, componentRetention=None,
        detail="两人均能在目标职业选择中显示可用的进阶职业战斗外观。具体职业、保留部件、挂点和显隐细节未确认。不能把另次主教观察填作本次预览职业。")
}

matrix = []
def row(context, serialized, historical, observations, inference, unknown, future, *examples):
    assert all(x in methods for x in historical.split())
    matrix.append(dict(context=context, serialized=serialized, methods=historical.split(),
                       human=observations.split(), inference=inference, unknown=unknown,
                       future=future, examples=list(examples)))

portrait = "PortraitUI.setBaseCharacter PortraitUI.setCharacter Character.GetCustomPortrat SpriteScriptableObject.GetSprite"
body = "CharacterClass.GetOutfit AppearanceManager.initAppearance AppearanceManager.ChangeFace AppearanceManager.ChangeHair"
row("角色详情", "五个 Character 有专像对象、发脸和职业引用，见 fixed。", portrait+" PortraitUI.changeArmor PortraitUI.changeFace PortraitUI.changeHair",
    "H77 H78", "若进入 setCharacter，可能按用户图、专像或原生层显示。专用发和 Selene 脸静态槽空，不能靠原生层复现专像。", "调用入口、UserPortrait 和 getter 实际取值。不能由空槽推断实机缺图。",
    "优先从已有同屏资料比对专像独有轮廓、裁切与职业前景等细节，必要时另查 getter 和单个调用方。")
row("队伍编成", "S2 五个 PortraitUI 有 AdventurerUICircle +64 反向候选，不能独凭组件名指定界面。", portrait,
    "H77", "复用 PortraitUI 时可走相同分支。", "编成显示正常未区分具体人物、整图及分层。",
    "同一角色的编成小图与详情先匹配构图，再区分圆形遮罩和换图。")
row("招募", "Character、招募模板及 NPC 属不同记录层。", "PortraitUI.setBaseCharacter PortraitUI.setCharacter PortraitUI.setEnemy",
    "", "送入 Character 且无两种整图时，原生装配可用；传入 BaseNonPlayableCharacter 时有另一分支。", "实际传参类型、模板实例化与抽选结果。",
    "只需追到一个招募槽的调用方法和传入类型，区分模板与入队后对象。")
row("对话", "DialogueSceneDialogues[].NPC、NPCEmotion、NPCTalking、HideNPC → NPC.AssetReferenceNPCDialogueEmotion → NPCDialogueEmotions.DialogueSprites 的 Emotion、BaseSprite 与开闭口帧。NPC.StandardSprite 另列，Daryl S2:9064 +272 → S2:1175、Alissa R:19888 +272 → R:3124。", "",
    "", "字段支持把对话行与表情资源按键关联。标准图、表情集和角色专像是不同入口。", "Task013 未导出对话控制器实现。缺键时可能回退、保持上图或不显示，未证具体规则，不能套用 setEnemy。",
    "优先核对 Alissa 的 R:20909 行 4（从 0 起）与已匹配键的相邻样本，区分实际显示图和回退。")
row("叙事事件", "L3 有 EventPortrait/SkillCheckPortrait 节点。S2:10282 EventDecisionResults[0].SpriteScriptableObject +852 → S2:10727 +92 → S2:1776，效果编号 24。另有 S3:1970 RelationshipChangeEffectUI +32 → S3:2047。", "Character.SetCustomPortrait PortraitUI.setCharacter",
    "", "事件可有角色 PortraitUI 槽和独立替换图线索。MisasaNoMarkPortrait 为替换候选。", "未证明事件执行、接收者或 SetCustomPortrait 调用，不假定与对话共用。",
    "对照 S2:10282 同组事件目标与处理该结果的接收字段，区分立绘替换和一次展示。")
row("目标职业选择预览", "职业记录有成对战斗根和 Hair、Face 挂点。", "Character.SetTargetClass "+body,
    "H77 H78a H78b", "Daryl 与 Alissa 是可达的两名候选，可少依赖实际转职和完整存档。可检验固定外形、特殊发脸与不同职业躯干的接合、遮挡和跨职业一致性。",
    "H78b 的安装、具体职业、细部保留未知。未证所有角色或组合、完整实战同路、专像随职业变化或 CP018 兼容。两人的 Face 为常规记录，不能替代 Selene 的特殊脸测试。",
    "未来另获验证授权时，优先用两人各一组可达的当前与目标外观，记录安装及职业，核对发梢、眉眼、颈缘、头饰与显隐。若 Selene 可达再补特殊脸，预览本身无需落实转职。")
row("实际转职", "默认职业是序列化引用，Alissa 为 S1:44428。", "Character.ChangePrimaryClass Character.SetTargetClass Character.GetCustomPortrat",
    "H78", "实际职业与预设可不同。保留默认身份形象是人工接受的美术方向。", "转职对专像或运行时替换的间接影响，不能由预览推出。",
    "先利用已有转职后同角色详情图或调用证据核对，不为每种职业建立专像。")
row("战斗外观", "54 个管理器均提供 Hair/Face 挂点。五人共用 Beard00，除 Selene 外四人有常规 Face 引用。", body+" Character.GetFace Character.GetFaceExtras AppearanceManager.changeHairColor HairMonoB.ChangeHairColor",
    "H77", "根随职业及性别选择，发脸由角色和附件组合。五组特殊发的染色列表若保持空，ChangeHairColor 循环不会染色。", "未追完根实例化、预览与战场调用方、运行时填表、材质及排序。不能据此判定发色恒定。",
    "优先检查发脸预制体与职业根同一挂点下的坐标、渲染顺序、附件 HideHair，区分错位与主动隐藏。")
row("战斗特写与状态", "S3:2078 HiddenCharacterBattlePortrait +32 → S3:1826，S3:1830 TurnPortraitUI +60 → S3:1783。Selene 的 S2:11532 把 Attack 和 Chanting 同指 S2:3182。", "BattleCharacter.Init AppearanceManager.ChangeFaceState FaceMonoB.changeFaceState",
    "H77", "隐藏单位肖像、回合肖像、战斗脸状态和镜头特写需分开追踪。", "弓手抽查没有绑定 Daryl。无法据此认定特写取自战斗肖像 Sprite、专像或哪套镜头。",
    "先用动作脸的状态差异区分静态图和面部状态切换；仅在有歧义时追镜头或 Image 的调用方。")
row("临时脸和附件", "Selene S2:7467 的战斗根与 Freckles 根共享 S2:1139。", "Character.GetFace Character.GetFaceExtras AppearanceManager.UpdateFace PortraitUI.changeFace AppearanceManager.ChangeFace AppearanceManager.ChangeHair",
    "", "TempFace 优先可绕开固定 Face，特质、头盔、饰品可追加或遮发。直接改共享雀斑还影响通用附件。", "临时脸、死亡材质、特质、隐藏标志与列表当时值未知。",
    "先分别核对永久脸与临时脸来源、两个雀斑消费者和附件标志，避免将隐藏误判为资源缺失。")
row("非玩家战斗肖像与回退", "S2:8096 Bodyguard 的 PortraitReference 经目录 GUID 87d93b74025ec5c4282a632df116b36b 指向 AA:1917003224324467032，PrefabReference 另指 AA:-3536704586798801411 的 BattleCharacter 根。GlobalVariableTable R:18774 +5612 → R:3273 Unknown 是候选。", "PortraitUI.setBaseCharacter PortraitUI.setEnemy",
    "", "若 BaseNonPlayableCharacter.GetPortrait 为空，存在全局回退路径。", "GetPortrait 的实现、全局字段确切偏移及回退图绑定未知。NPC 对话头像并不因此成为战斗肖像。",
    "对照一个有图和一个无图的同类型记录，核对 GetPortrait 与 UnkmownPortrait 字段映射。")

assert all(set(r["human"]) <= observations.keys() for r in matrix)
report = dict(
    phase="Task078 B", inputsSHA256=inputs,
    evidence="selected 的键为 Task013 metadata-expanded/types.json 中对应方法的十进制 IL 偏移，值为指令与操作数。仅使用历史导出，未重读程序集。serialized 及 examples 关联 A 阶段对象；场景祖先路径和对齐引用用于定位候选，不能证明运行时调用。human 仅指已有人工观察。inference 是条件推断，future 为未来独立验证方案，不要求新增游玩。",
    historicalAssembly=src, methods=methods, observations=observations, matrix=matrix,
    fields={k:{n:fields(k)[n] for n in keys.split()} for k,keys in {
        "Character":"PreviewCharacter CustomPortrait UserPortrait UserPortraitFilePath Face Hair HairColor Beard TempFace CharacterClass TargetClass",
        "SpriteScriptableObject":"Sprite", "PortraitUI":"PortraitFace CustomPortraitImage PortraitOutfit character AllImages",
        "FaceMonoB":"Attack Hit Idle Chanting"}.items()},
    fixed=lookup,
    fixedEvidence="Task072/special-characters.characters 与 Task023/rows 的五条历史链和当前 A 阶段 inventory、containers、components 交叉核对。Task013 字段顺序和类型符合 Face→Hair(+12)→HairColor→Beard(+28 自 Hair)，HairPrefab 与解析实例相符。54 根都有这对相对挂点。defaultRoot 由序列化性别和默认职业定位，实际装配未证。",
    managerMounts=mounts,
    historicalUI=dict(
        sources=sources, offsets=ui_offsets, columns=["GameObject","PortraitFace","PortraitOutfit","CustomPortraitImage"],
        instances=ui, byContainer=Counter(k.split(":")[0] for k in ui),
        presetImageCount=35, emptyImageCount=348, presetCharacterCount=0, sizes=[1240,1252],
        slots=dict(hairFront=3,hairBack=1,face=5,extras=10,extrasFront=10),
        heads=inv["rows"]["S2:11439"], classPresets=list(presets), union=len(ui.keys() | presets.keys()),
        note="Task013 383 组完整字段中，35 组预置 CustomPortraitImage，348 组可按条件动态创建。全有 PortraitFace 和 PortraitOutfit，character 初值全空。Task072 8 个职业预置与上述重叠 5 个 S2，另有 3 个 S3。四层均预置女大法师，不决定最终职业。386 是两表去重数，不是人物数。"),
    offline="本矩阵未使用离线拼装推断实际界面或战斗调用。视觉材料仅作资源对照。")

inventory, comp, containers = [read("task078/"+n) for n in ("inventory","components","containers")]
local = containers["characterFields"]
assert set(chars)==set(local) and not any(v["UserPortrait"] or v["UserPortraitFilePath"] for v in local.values())
assert set(lookup)=={k for k,v in local.items() if v["CustomPortrait"]}
assert set(lookup)=={v["character"] for v in containers["templates"].values() if v["custom"]}
for k,v in lookup.items():
    a,b,d = local[k],comp["fixed"][k],inventory["characters"][k]
    assert a["CustomPortrait"]==v["dedicated"][0] and d["portrait"][1:]==v["dedicated"]
    assert a["CharacterClass"]==v["classRecord"] and all(a[n.title()]==v[n] for n in ["face","hair","beard"])
    assert not comp["records"][v["hair"]]["control"]["SpriteRenderers"]
    sex = "FM"[a["Gender"]]
    assert sex == b["sex"] and b[sex]["root"]==v["rootOptions"][sex]
    v.update(defaultRoot=b[sex]["root"],npc=d["npc"],template=d["template"],name=a["Name"])
for k,v in comp["mounts"].items():
    assert all(v[n]==cons["managers"][k][n] for n in ["manager","face","hair"])
assert len(comp["mounts"])==54 and comp["records"]["S2:7467"]["control"]["Attack"]==comp["records"]["S2:7467"]["control"]["Chanting"]=="S2:3182"
assert inventory["replacements"]["S2:10282"]["target"]=="S2:10727" and inventory["portraits"]["S2:10727"]["sprite"]=="S2:1776"
assert containers["base"]["S2:8096"]["portrait"]==containers["sprites"]["AA:1917003224324467032"]["guid"]
assert containers["base"]["S2:8096"]["prefab"]!=containers["base"]["S2:8096"]["portrait"]
assert set(inventory["display"])==presets.keys()
merged = ui.copy()
for k,v in inventory["display"].items():
    q = v["refs"]
    assert not q["624"] and v["size"]==(1252 if q["444"] else 1240)
    rowdata = [v["owner"],q["32"],q["508"],q["444"]]
    assert merged.setdefault(k,rowdata)==rowdata
report["UIUnion"]=dict(total=len(merged),byContainer=Counter(k.split(":")[0] for k in merged),
    presetCustomPortraitImage=sum(bool(r[-1]) for r in merged.values()),
    note="Task013 已解字段与 inventory.display 对照重合项，再按同布局的三组 S3 加入统计。CustomPortraitImage 是用户图居中槽，不能用它统计专像。")
report["characterPresets"]=dict(records=len(local),userPortrait=0,userPortraitFilePath=0,customPortrait=len(lookup),
    note="仅限本地序列化 15 个 Character 的初值。运行时配置、导入头像和存档未查。AA 内另有 DARYL 和 MISASA 同 ID 记录，各有包内专像和发型指针，不能由同 ID 推断加载次序或像素相同。", bundleCopies=containers["bundleCharacter"])
roots = containers["battleRoots"]
assert all("BattleCharacter" in v["components"].values() for v in roots.values())
assert containers["catalog"][containers["base"]["S2:8096"]["prefab"]]["ids"]==["AA:-3536704586798801411"]
report["bundleBattle"]=dict(roots=len(roots),randomWithManager=[k for k,v in roots.items() if
    {"AppearanceManager","RandomAdventurerBattleCharacter"}<=set(v["components"].values())],
    note="此处只计 containers.battleRoots 的包内根，均有 BattleCharacter。部分根另有随机冒险者组件，不能由管理器存在推断固定角色专用，也不按新职业计。")

joins = {}
for k,s in containers["speakers"].items():
    group, = [g for g,v in containers["emotions"].items() if k in v["npc"]]
    e = containers["emotions"][group]
    assert e["guid"]==inventory["npc"][k]["emotionGUID"]
    available = {str(t["emotion"]) for t in e["slots"]}
    gaps = {n:q for n,q in s["emotionCounts"].items() if n not in available}
    joins[k]=dict(group=group,keys=sorted(map(int,available)),lines=s["lines"],hidden=s["hidden"],
        status="empty" if not available else "partial" if gaps else "matched",
        unmatched=gaps,examples={key:s["samples"][key] for key in gaps})
assert joins["R:19888"]["examples"]["10"]==["R:20909",4,1,0]
report["dialogueJoin"]=dict(speakers=joins,matchedBy="DialogueScene 行 NPC 对象 → NPC 表情 GUID → 对应表情集的 Emotion 数值。按容器与 PathID 区分说话者。仅核已完整解析且 NPC 非空的行，含隐藏和非讲话状态。示例按场景、零基序号、NPCTalking、HideNPC 排列。",
    speakersByStatus=Counter(j["status"] for j in joins.values()),lines=sum(j["lines"] for j in joins.values()),
    scenes=containers["completeRead"]["DialogueScene"],hidden=sum(j["hidden"] for j in joins.values()),
    linesWithoutKey=sum(sum(j["unmatched"].values()) for j in joins.values()),
    caveat="matched 表示当前出现的键都有槽，partial 为非空集缺部分键，empty 为空集。未匹配不证明漏画、回退、显示错误或角色不重要。")

scene = containers["sceneUI"]
for tag in ("L1","L2","L3"):
    assert containers["inputs"][containers["sceneData"][tag]["file"]] == sources["level"+tag[1:]]
assert {k:v["go"] for k,v in scene.items() if v["type"]=="PortraitUI"} == {k:v[0] for k,v in ui.items() if k.startswith("L")}
for k in ("L2:252752","L3:124588"):
    assert any(offset==1076 and label=="NPC" and sprite=="S1:2378" for offset,_,label,sprite in scene[k]["images"])
assert inventory["npc"]["S1:45873"]["standard"]=="S1:2378"
matrix[3]["serialized"] += " L2 与 L3 的 DialogueSystem +1076 → Image(NPC) +88 均预置 S1:2378，与 TrainerRogue S1:45873 标准图相同，不能判为运行时默认。"
examples = [
    "L2:252558 L2:273800 L3:136701", "L2:252839 L2:336821 L2:336822 L3:143576",
    "L2:252374 L2:319871", "L2:252752 L3:124588", "L3:109853 L3:142479 L3:116508 L2:319998",
    "L2:319740", "L2:298224 L2:327857", "L3:120995 L3:114844",
    "L3:109197 L3:120813 L3:109874 L3:120815 L3:120812", "L2:316723", "L3:120816"]
for r,ids in zip(matrix,examples,strict=True):
    for k in ids.split():
        v=scene[k]
        r["examples"].append(dict(id=k,type=v["type"],path=v["path"],toPortraitCandidates=v["portraitCandidates"]))
report["sceneCheck"]="L1–3 的哈希和 378 个 PortraitUI 所属 GameObject 与 Task013 一致。examples 给出当前场景的环境证据，含职业、战斗信息等相邻窗口。L3 的战斗 TargetPreview 与选择目标职业预览无等同证据。"
report["validation"]="五条身份链与初始字段、54 对挂点、历史 UI 字段长度、场景归属、代表性 IL 分支和说话者表情键交叉核对通过。"
if __name__=="__main__":
    p=out/"display.json"
    assert out.resolve().is_relative_to(Path.cwd()) and not any(d.is_symlink() or d.is_junction() for d in [out,*out.parents])
    assert not p.is_symlink() and not p.with_suffix(".tmp").exists()
    data=json.dumps(report,ensure_ascii=False,indent=1)
    p.with_suffix(".tmp").write_text(data,encoding="utf-8")
    p.with_suffix(".tmp").replace(p)
    assert json.loads(p.read_text("utf-8"))["matrix"]==matrix
    print(p,len(matrix),len(methods),report["UIUnion"],report["dialogueJoin"]["speakersByStatus"])
