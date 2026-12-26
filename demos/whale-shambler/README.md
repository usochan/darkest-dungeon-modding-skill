# 跛行者 · 大肥鱼与小鲸

[技能入口](../../SKILL.md) · [第一次换皮](../../references/first-build.md) · [48 槽绑定表](layers.csv) · [四招调用表](case.json)

“大肥鱼爬爬”是 `Whale-Shambler` 0.12。它把跛行者 `shambler` 换成端着烛盘的鲸女仆，把召唤物 `shambler_tentacle` 换成小鲸。保留原版技能、召唤、掉落和音效。这里用公开包的 Spine 2.1.27 骨架与贴图离线渲染，项目标注的 TargetBuild 为 28385。

| 大肥鱼 · 盯住托盘，再看腹口 | 小鲸 · 看触须根部和第二次眨眼 |
| :---: | :---: |
| ![大肥鱼一轮战斗待机](combat.gif) | ![小鲸一轮战斗待机](calf.gif) |

两条循环各 8 秒。预览各抽 120 帧，分开取景。按同一世界尺度测首帧，去影后本体约 526 × 441，小鲸约 149 × 142。先做小鲸这六个槽，再给本体加权重和局部换帧。

## 1　先做能眨眼的小鲸

![同帧分组渲染。上排为大肥鱼的身体、腹口、脸与光、合成。下排为小鲸的附肢、身体、眼睑、合成](binding.png)

在 [layers.csv](layers.csv) 筛选 `actor = shambler_tentacle`，按 `order` 从后向前画。下排取第 154 帧，时间从零开始，按 30 Hz 计。

1. 把影子 `shadow` 留在 `root`。在身下加 `floating`，让身体 `calf` 和眼睑 `lids` 共用它。只转这根骨，眼睑应始终盖准眼睛，地面影子保持不动。
2. 把 `tip`、`feeler`、`tail` 分给 `floating` 下的三个子骨 `joint_tip`、`joint_feeler`、`joint_tail`。枢轴放在各自和身体相接处，根部多画一截藏在身体背后。先把一根触须转到两端，检查接缝，再让另一根晚一点摆动。
3. 用 `lids` 槽的透明度做眨眼。在 1.39、5.02、5.43 秒分别开始，持续 0.27、0.24、0.20 秒。最后两次之间要能看到睁眼。若整只小鲸忽明忽暗，先查透明度键打在哪个槽。

## 2　再做大肥鱼的腹口和烛光

上排取第 136 帧。待机骨架有 **74 根骨、42 个槽、41 个图集区域**。图集为 2036 × 2044。先关掉第 4–42 槽，观察身体原画中已有的星光，再按下表逐组打开。

| 绘制顺序 | 做法 | 单独检查 |
| --- | --- | --- |
| 1–3 | 先画影子，再画身体。`mantle_0` 与 `mantle_1` 共用 `mantle_art`，按三角形分成两片带权网格 | 两槽都挂在 `root`。查 `weight_bones` 能看到前一片用到 `saucer` 和 `flame`，后一片用到 `jaw` 和 `ground`。拖下颌时看接地处和分片接缝 |
| 4–27 | `deep000` 到 `deep023` 是腹内深空。偶数槽在下，奇数槽在上。各用 16 × 12 格网格，即 221 个顶点、384 个三角形 | 口沿由 `apron`、`jaw`、`waist` 带动，中心主要跟 `mantle`。最大开口时星点应保持形状，齿根不能露底 |
| 28–31 | `drift0–2` 叠加漂移星点，`rim_occlusion` 跟 `apron` 压住上缘 | 遮住星点层，先查围裙下缘的接触阴影是否滑开 |
| 32–36 | `glance0–4` 分别控制尾根五只眼 | 单播眼睛，检查眨动时是否滑出尾根 |
| 37–42 | `blue_face`、`umbra`、`warm_bounce` 跟 `maid`，盘边光 `rim_light` 跟 `saucer`，`lamplight` 和 `lit_wick` 跟 `flame` | 先稳住托盘再晃火苗。脸上的反光可变亮，别让整张脸随火苗摆动 |

**试做一次无黑缝的换帧。** 8 秒分成 24 段，每段 10 帧。第 0 帧显示 `deep000`，上层 `deep001` 已挂上但透明。到第 10 帧，001 完全盖住底层，底层换成 002。再用 10 帧淡出 001，露出 002。保持底层不透明，重复到 023 回接 000。表中 `first_attached_30hz` 记首次挂载帧，完全透明也算挂载。`order` 是绘制顺序，和编号顺序不同。

**复验一圈。** 固定原点，按 30 Hz 取 0–240 帧。比较 0 和 240，再连续看 238、239、0、1。两套成品的首尾渲染一致。播放时只放 0–239，避免重复终点。改网格后还要逐帧比较同一三角形的有向面积，接近零或符号反转时优先查权重和枢轴。

## 3　从前冲追到小鲸出手

![左上双掌前冲，右上后撤喷孢，左下巨眼拍地，右下小鲸两轮波纹](attack.gif)

[放大看第 6 帧](skills.png) · 四格用各自的攻击定格叠施放端特效，小鲸放大 2.25 倍。特效按 30 Hz 取 0–56 帧，末尾稍停便于重看。图中没有目标、队列位移、镜头或公共特效。

在原版 `monsters/shambler/shambler_A/shambler_A.art.darkest` 找 `skill:`，再打开同目录的 `shambler_A.info.darkest`。对小鲸用同样的路径结构，把三处 `shambler` 都换成 `shambler_tentacle`。两种怪物各查 **A、B、C、E** 四份定义。效果表另有 `SummonTentacle D`，不能据此补出 D 档美术文件。

| 技能 ID | 身体 `.anim` | 施放 `.fx` | 目标 `.targchestfx` | 施放区 / 目标区偏移 |
| --- | --- | --- | --- | --- |
| `shamble_fwd` | `attack_tentacle` | `tentacle` | `blood_splatter` | (−100, 0) / 未写 |
| `shamble_back` | `attack_spores` | `spores` | `blood_splatter` | (−150, −75) / (150, 0) |
| `shambler_howl` | `attack_howl` | `howl` | `stress_cloud` | (−150, 0) / (150, 0) |
| `tentacle_slap` | `attack_melee` | `slap` | `blood_splatter` | 未写 / 未写 |

- **前冲与后撤**分别写有 `.move 0 1` 和 `.move 1 0`。先检查触腕上的两道弧光和从腹口飞出的六颗星孢。定格中已画好六颗黑色内核，只让 `corona_1–6` 和 `pollen_1–6` 叠加光晕和花粉，避免重复画一套星孢。跨格位移交给技能，避免又在根骨上平移一次。若身体和特效一起偏，查 `.area_pos_offset` 与 `.target_area_pos_offset`。若只有光偏，先看 `fxskill` 和 FX 自身坐标。
- **召唤链**从前两招的 `.effect "SummonTentacle A"` 进入 `effects/base.effects.darkest`。找同名效果，检查 `.summon_count 2`、`.summon_monsters shambler_tentacle_A` 以及命中和落空两个开关。换档时按后缀对应。分别记录满场、留空位、命中、落空时的实际入场数。
- **嚎叫**原地转尾，检查裂光是否接地、巨眼是否可见。目标胸部用压力云。**小鲸拍击**看 `slap` 中 `pulse_0–2` 的两轮波纹。第一圈在第 3 和 18 帧出现两个亮度峰。追查自身强化时读 `TentacleBuffSelf`，伤害次数看战斗记录。

## 4　把动作放进两个目录

每个名字对应同一前缀下的 `.atlas`、`.skel`、`.png` 三件组。例如 `monsters/shambler/fx/shambler.sprite.spores.atlas`。这个包直接沿用原版定义，未打包 `.art.darkest` 和 `.info.darkest`。

| 相对目录 | 文件前缀 | 后缀名 |
| --- | --- | --- |
| `monsters/shambler/anim/` | `shambler.sprite.` | `combat`、`attack_tentacle`、`attack_spores`、`attack_howl`、`defend`、`dead` |
| `monsters/shambler/fx/` | `shambler.sprite.` | `tentacle`、`spores`、`howl` |
| `monsters/shambler_tentacle/anim/` | `shambler_tentacle.sprite.` | `combat`、`attack_melee`、`defend` |
| `monsters/shambler_tentacle/fx/` | `shambler_tentacle.sprite.` | `slap` |

![本体、小鲸受击与遗骸。右列是同一遗骸的两个片段](defense.png)

**9 个身体文件里有 12 条片段。** 四个攻击姿势都是零时长定格，另播约 1.87 秒的施放 FX。两份 `defend` 都含 `defend` 和 `death`，本体 `dead` 另含 `dead` 和 `death`。中列和右下是各自 `death` 的 0.40 秒。右列只展示包内资源，实际尸体类型仍要查 `death_class` 和实机触发。

![同一地线与尺度，左右小鲸保持原位，中间从待机切到遗骸](ground.png)

**查落地和占位。** 按本例制作时的离线对照，把两只小鲸的原点放在本体左右各 231 个世界单位处，固定地线和缩放。先看左图哪只触须会挡住邻位，再切到右图。遗骸单独用一条窄影子，能看清烛盘落在地上。若影子仍铺到两只小鲸身下，检查是否误用了待机的阴影。这个间距只用来复现这张对照图。

## 5　运行检查

在仓库根目录运行。使用 Python 3.9+ 和标准库。第三条的两个路径可分开提供，第四条用临时样本跑回归测试。

```sh
python -X utf8 scripts/check_case.py whale-shambler
python -X utf8 scripts/check_case.py whale-shambler --plan
python -X utf8 scripts/check_case.py whale-shambler --game "游戏根目录" --package "Whale-Shambler 完整包根目录"
python -X utf8 -m unittest discover -s tests
```

- 默认核对媒体、两组技能与 42 + 6 个槽的顺序和绑定字段。`--plan` 输出四行，按 `actor` 区分角色，四栏证据从 TODO 起填。
- `--game` 对照八份美术定义的 ID、身体、施放端、目标胸部和两种偏移。数值、召唤链和目标资源仍需按第 3 节手查。
- `--package` 核对 13 组三件组的页名、PNG 头尺寸、非空骨架，检查两个怪物目录有无意外覆盖美术或数值定义。脚本不解析骨架内部。完整包和原画不随教程分发。

本例的绑定表与画面来自 0.12 公开包。原版调用按制作时留存的定义记录整理。实机触发、目标落点、声音和订阅副本另按[交接表](../../HANDOFF.md)记录。
