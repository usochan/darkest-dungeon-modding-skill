# 英雄示例 · Grok 大小姐替换恶女

[技能入口](../../SKILL.md) · [术语与第一套资源](../../references/first-build.md) · [机器可读技能表](case.json) · [跛行者与小鲸案例](../whale-shambler/README.md)

**目标**　仍由 `hellion` 占用原恶女的职业位置。保留技能效果、升级、数值和美德概率。改变角色外观、施放特效、图标和文本。下图来自项目离线渲染，左边看持柄与呼吸，右边看脚和衣摆。

| 战斗待机 | 行走 |
| :---: | :---: |
| ![肩部随呼吸起伏，斧柄和手保持接触](combat.gif) | ![行走时两腿交替，裙边和手腕独立摆动](walk.gif) |

![固定地线下的两个待机帧和两个行走帧](idle-frames.png)

不会读 GIF 时，先放大这张静帧。帧号来自 30 帧每秒的源渲染。第一、二格看肩膀与鞋底高度差。第三、四格看两脚谁在前面、后侧头发是否被握柄带走。

## 1　先把身体接到正确的职业

从游戏的 `heroes/hellion/hellion.art.darkest` 读动作，从 `hellion.info.darkest` 读技能排位。新人物的名字只进入文本，保留 `hellion` 路径。本例发布包没有额外的职业定义。下面是战斗待机与第二招的路径节选。

```text
heroes/hellion/
  anim/hellion.sprite.combat.skel
  anim/hellion.sprite.combat.atlas
  hellion_A/anim/hellion.sprite.combat.png
  hellion_B/anim/hellion.sprite.combat.png
  hellion_C/anim/hellion.sprite.combat.png
  hellion_D/anim/hellion.sprite.combat.png
  anim/hellion.sprite.attack_leap.skel
  anim/hellion.sprite.attack_leap.atlas
  hellion_A/anim/hellion.sprite.attack_leap.png
  fx/hellion.sprite.iron_swan.skel
  fx/hellion.sprite.iron_swan.atlas
  fx/hellion.sprite.iron_swan.png
  hellion.ability.two.png
```

第二招的 PNG 也要覆盖 B、C、D。此项目四槽共用骨架。改了某一页的布局，就要逐槽核对对应的 atlas。只测 A，不能证明另外三套都正常。

## 2　先做一轮有重量的待机

| 顺序 | 具体怎么做 | 单独播放时看什么 |
| --- | --- | --- |
| 1　地线与轮廓 | 脚跟、前掌、髋、锁骨和眼线各取一个参考点。把皇冠、发梢和斧尖排除在身高判断之外 | 鞋底压在同一地线，眼线和肩宽能与队友比较 |
| 2　主干 | 让 `hips` 带动 `waist` 与 `chest`，颈部只补少量转角。先关闭头发和裙摆 | 呼吸有升降，腰带宽度不周期变化 |
| 3　手与道具 | `polearm` 保持刚性，让握点和 `grip` 对齐。袖子、手指和发卷分别检查 | 单播道具，左侧发梢留在发层。握柄从手心穿过，手指压在柄前 |
| 4　腿与裙 | `leg_back`、`leg_front` 和 `overskirt` 分层。先做双脚微调，再加入外裙和红色内衬 | 冻结腿，单播裙角，袜子纹理和鞋扣都应停住 |
| 5　表情与配色 | 保留微笑和小虎牙，检查眼皮、脸、手和发丝的颜色同步。回到暗背景看一次 | 面部还能看见五官轮廓，发色没有压成灰色 |

本例战斗待机有 46 根骨骼。按同一坐标系量一轮 `head` 的最高值减最低值，修订前约 2.62，修订后约 5.12。前后脚竖向行程都小于 0.2。这里测的是骨骼坐标。新角色先测自己的原版基准，避免把这些数直接当像素或通用幅度。

**行走复测**　按 0、8、16、24 帧看一轮 32 帧步态。每次先找承重脚，再看骨盆是否有跟随，检查膝盖、鞋尖和裙边。把发梢和斧柄的轨道分开播一次。若只有一步看起来腿长，先量两段腿长与落脚线，再考虑改裙长。

<a id="detail"></a>

### 实例复盘 · 呼吸幅度不变，脸和裙摆怎么修

![第 21 帧和第 49 帧分别按旧版、修订版排列，比较眼线、嘴角与刘海](face-check.png)

**先看上图。** 每两格是同一帧。先按接近录像中约 285 像素的全身高度渲染，再放大脸部供检查。旧版第 21 帧的眉眼有碎点，到第 49 帧，嘴角也变得难辨。四格的眼神和头部轨迹相同。原画很大，缩小后睫毛却只占几列像素，细节会随位置变化忽明忽暗。

1. 保留一份旧包。分别读取 `combat` 的 `face`、`smirk`、`eyelids` 和 `idle`、`walk` 的 `head`。先核对图集矩形和网格，嘴角与眼皮各有自己的贴图比例。
2. 在发布副本里按每层的显示倍率预过滤缩小时容易跳变的细线，限制在各自矩形内。保留眼线和嘴角的明暗差，给亮场留一点肤色层次。对预乘透明度的贴图，颜色和透明度一起处理，避免边缘漏出邻图颜色。
3. 头部骨骼和眨眼时序保持原样。对照第 21、49 帧，再逐帧看第 60～65 帧的闭眼和睁眼，检查眼皮有无色块。红色高领在尖耳下方，用对比色背景看整轮，确认领口没有透出背景。
4. 四个皮肤槽都要替换对应页。同一视角看明暗场景，最后回到正常播放速度。上面的静帧只供定位，单帧无法判断闪烁。

**再看裙摆。** 旧版腰一抬，裙边几乎整片一起上升。下表按 30 帧每秒离线采样，取一轮世界坐标 Y 的最大值减最小值，单位为骨骼坐标。数值只用于同一角色前后比较。

| 观察点 | 这轮修改前 | 修改后 | 改动或保留原因 |
| --- | ---: | ---: | --- |
| 头部 `head` | 5.12 | 5.12 | 保留之前确认的呼吸 |
| 髋部 `hips` | 3.68 | 3.68 | 腰带继续跟随重心 |
| 后裙片 `rear_flare` | 4.22 | 1.90 | 降低整片上提，延迟回落 |
| 红内衬 `red_tip` | 3.73 | 1.29 | 让内衬稍晚落稳 |
| 前裙片 `front_tip` | 3.17 | 1.08 | 给前膝留出轮廓 |
| 前脚、后脚 `front_foot`、`rear_foot` | 0.18、0.12 | 0.18、0.12 | 保留鞋底轨迹 |

复做时先锁定两只鞋，让前膝在身体落到最低点前略微弯曲，后腿稍晚跟上。只在膝盖上方把腿部权重逐渐移交给髋部。再从裙腰向裙角逐层减少同步升降，独立调整外裙和内衬的回落。单播裙摆时看看袜子是否被拉走，单播腿部时检查裙下有无缺口。最后叠回所有层，检查最低点、换向和循环接缝。

### 折磨与美德

![左侧折磨，右侧美德。两者均为第 25 帧的离线渲染](resolve.png)

左侧是 `afflicted`，右侧是 `heroic`。从原版读取各自的动作时序，在案例贴图中分别检查背景、头后光圈和半身像。先关掉半身像找光圈中心，再叠回去看皇冠、手指和脸的遮挡。这里展示的是约 0.83 秒处的渲染，实机还要检查判定文字。两种演出的贴图和骨架不决定美德概率。

## 3　七个技能实际只用六种攻击姿势

![从左到右依次是原版技能顺序一到七和受击，第二、五格含自制施放光](skills.png)

下表序号按技能定义顺序。实战快捷栏可另选四招。`.anim` 指向 `anim/`，`.fx` 指向 `fx/`。图中只有 02 和 05 叠加了施放光，其他格展示身体姿势。

| 序号与名称 | 原技能 ID | 身体动画 | 施放特效 | 验收动作 |
| --- | --- | --- | --- | --- |
| 01 月弧劈斩 | `wicked_hack` | `attack_high` | 自制 `wicked_hack` | 打最前方，观察双手、前膝和落点 |
| 02 钢铁天鹅 | `iron_swan` | `attack_leap` | 自制 `iron_swan` | 自己在一号位，敌方四号位有人 |
| 03 大小姐驾到 | `barbaric_yawp` | `attack_ranged` | 自制 `barbaric_yawp` | 看嘴旁双手、袖口和前两名目标 |
| 04 三道血痕 | `if_it_bleeds` | `attack_high` | 自制 `if_it_bleeds` | 与 01 共用姿势，打二、三号位之一，单测特效 |
| 05 破阵舞步 | `breakthru` | `attack_charge` | 自制 `breakthru` | 从二号位出招，看实际前进和回待机 |
| 06 心火复燃 | `adrenaline_rush` | `attack_buff` | 沿用 `adrenaline_rush` | 原版光效落在新人物身上 |
| 07 猩红谢幕 | `bleed_out` | `attack_low` | 沿用 `bleed_out` | 一号位打最前方，低身时脚和后裙层次清楚 |

**逐帧练习**　上下两行分别是钢铁天鹅和破阵舞步。从左到右取源渲染第 2、5、10 帧，约为 67、167、333 毫秒。对比时固定影子位置。仅看这张图无法判断敌人是否真的在同一时刻受击。

![上挑与突进的起势、斧面火星、弧光淡出](impacts.png)

- **02 看上挑。** 抬膝与另一侧脚尖形成高低差，后跟先提，鞋尖只短暂离地。把鞋转动的影响限制在踝部。发现裙边出现竖缝时先关鞋的旋转轨，检查跨过裙边的三角形。
- **05 看前冲。** 先稳定握柄和头部高度，再做约 0.16 秒的向前位移。原版有施放与目标区域偏移，实机复测时要把镜头和站位变化算进去。光带上下断开时先看图集。此例 1440 × 2028 的三块特效分别从 y = 0、676、1352 开始，每块高 676，光不能跨到相邻块。

## 4　别漏掉非攻击资源

![城镇插画、事件图、七个战斗图标、四个扎营图标、五级装备和八个饰品](town.png)

- 动作还要覆盖 `idle`、`walk`、`investigate`、`camp`、`combat`、`defend`、`heroic`、`afflicted`。与六种攻击合计 14 套身体骨架。坐姿检查茶杯、托盘和双手，调查时检查手和地面，美德与折磨分开看头顶装饰。
- 名册头像放 `heroes/hellion/hellion_A/hellion_portrait_roster.png` 等四槽。公会用 `heroes/hellion/hellion_guild_header.png`。城镇事件用 `campaign/town_event/town_event.image_bonus_recruit_hellion.png`。
- 装备在 `heroes/hellion/icons_equip/` 下，从 `eqp_weapon_0.png` 到 `eqp_weapon_4.png`，护甲同理用 `eqp_armour_`。饰品走 `panels/icons_equip/trinket/`。脱下、装备后都要检查边框。
- 四个专属扎营技能依次为 `battle_trance`、`revel`、`reject_the_gods`、`sharpen_spear`，图标在 `raid/camping/skill_icons/camp_skill_<id>.png`。实测时同时核对已购买与已选中两份记录，带食物和柴火进入可扎营的房间。
- 文本源在 `localization/grok_hellion.string_table.xml`。职业名键 `hero_class_name_hellion`，技能显示键 `combat_skill_name_hellion_iron_swan` 与升级键 `upgrade_tree_name_hellion.iron_swan` 要一致。`hellion+str_critbyhero` 池中有六个不同候选，其中一个是「已找到片！」。候选数不能证明实际触发概率。编译后再看游戏读取的语言包。

## 5　实机怎么测

1. 先在一号位选 01、02、05、03。找有四名敌人的遭遇测 02。让二号位强盗用决斗突刺前进，Grok 退到二号位后用 05 返回，检查是否重复位移。
2. 战斗外换上 04、06、07，留一个常用技能作对照。额外观察挨打、停止行走、扎营和调查。双人同职业测试时可用不同皮肤槽位，确认四槽兼容。
3. 本例技能清单检查预期为 `skills=7 animations=14 custom_fx=5`。实机验收另填。下列路径换成本机根目录。

```sh
python -X utf8 scripts/check_case.py grok --plan
python -X utf8 scripts/check_case.py grok --game "游戏根目录" --package "完整英雄包根目录"
```

[下一步看验收与交接](../../HANDOFF.md)
