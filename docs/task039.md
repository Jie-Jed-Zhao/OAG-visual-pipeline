# Task039 · 面部空间与胡须附着

仅离线。保留 CP012、Task035–037 历史及现有安装。Human 确认过的是 Task037 攻击、受击。当前包未运行于 Unity，也未获审美放行。成本 USD 0。

## 重载结果

[现场三组合](../artifacts/task039/field.png) · [五官](../artifacts/task039/final.png) · [定位辅助线](../artifacts/task039/guide.png) · [混搭缩放](../artifacts/task039/scale.png) · [B03](../artifacts/task039/beard3.png) · [B04](../artifacts/task039/beard4.png) · [旧脸](../artifacts/task039/legacy.png) · [待机](../artifacts/task039/combat.png)。上排 Task036，下排 Task039。绿色三列按截图 1、5、3 排列，颜色和投影为近似，未叠加游戏 UI。

截图胡须 4/15 对应数据库第 4 项 Beard03（首项 Beard00），S2:7448，静态 S2:1159。H31 在 gender 0、2 过滤顺序位于第 12，S2:7517。五官 1、5、3 的视觉分别匹配 F01、05、03。依据 Task013 HairDatabase、Task023 清点及 Task038 轮廓对照，未追踪运行时 ID，其他序号不外推。

## 选择依据

- [眼位三档](../artifacts/task039/eyes.png)及[首件独立预览](../artifacts/task039/references.png)由重载图层模拟。保持眼形、眼内相对位置和眉眼关系，分侧整体平移。男03、05 采用 A1，男06、女02、10 采用 A2，保留远端略低的透视。重载后可见虹膜中心高差依次由 9、8.5、14、14.5、13 变为 6、5.5、6、5.5、5 个画布像素。男02 原差仅 2，整数取整使两种预览相同。眼角采用眼白最外列中点，眉睑采用线稿包围盒，鼻底用阴影，下颌取底部窄带。它们只是对照标记，不是解剖测量或统一阈值。详见 [points](../artifacts/task039/points.json) 与 [review](../artifacts/task039/review.json)。
- [男鼻口](../artifacts/task039/axisM.png)及[女鼻口](../artifacts/task039/axisF.png)在选定眼位下分别模拟原位、嘴右移 6、鼻左移 4 和 8。嘴线靠近鼻底投影后，我判断五套新脸的短嘴线或笑弧与下颌更协调。左移鼻部会改变首件和鼻梁与远眼的连线，未见一致优势。仅五套新脸采用嘴右移 6。四套冻结脸保持原样。
- [B03 档位](../artifacts/task039/locate.png)以 1024 原生纹理像素计，最终左 18 上 21，B04 单独左 2 上 3。只移动网格和图集定位，保留纹理。按男 F01、02、03、05、06 顺序，嘴部区域 (480,565,715,646) 线稿与须图 alpha ≥128 的交集占嘴部笔画比例，B03 原约 41/80/61/90/60%，B04 原约 10/0/0/0/9%，重载后十组均为 0%。不排除鼻影贴合和卷须主观偏斜。
- 14 款非空胡须与 5 套脸共 70 组筛查。B05、06、10–14 优先后查，浓须遮唇可能符合设计。另测原生男04、07、09、12，B03 上移扩大部分旧脸鼻口间隙。建议先适配旧嘴线再扩大使用。H31 原有额头横向阴影可见，未重画。优先评审绿色组合、女眼位及旧脸代价。

## 复现与安全

项目根目录执行。仅从当前安装读取哈希受控的 resources.assets 伴随元数据，原版 S1/S2 和流走 Task029 备份。依赖原有虚拟环境、历史脚本、Task022 验证包、Task036 生产图层和包、Task037 清单。沿用旧脚本片段，若上游改动须复查截取点。

```powershell
foreach ($s in 'base','study','build','review','guide','combat','audit') {
  .\.venv\Scripts\python.exe -B "scripts/task039_$s.py"
  if ($LASTEXITCODE) { throw $s }
}
```

[构建清单](../artifacts/task039/build.json) · [审计](../artifacts/task039/audit.json) · [战斗](../artifacts/task039/combat.json)。仅 S2 资源及纹理流发生变化，纹理限制于五个独占五官图集。序列化改动限制在目标 Sprite 和关联图集。核对 98 个保护 Sprite，四套既有脸与闭眼笑装配未变，五套新脸试色复原、两款胡须换色复原。26 张离线战斗样本、三张绿色待机图与父版匹配，不含动画时间轴。逆差分在内存重建五项并逐项匹配 Task036。回退候选直接选用 Task036 原包。Task039 没有安装授权或原版恢复清单，不能套用 Task037 清单部署新包。
