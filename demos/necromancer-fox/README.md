# Boss 示例 · 亡灵法师小狐狸

[技能入口](../../SKILL.md) · [第一次绑定](../../references/first-build.md) · [调用表](case.json) · [分层表](layers.csv) · [英雄案例](../grok/README.md)

项目名「死灵法师 · 小狐狸」，游戏内搜索 `necromancer`。这次只换遗迹 Boss 的外观和施放端表现，保留原版召唤、数值、目标端效果、音效与音乐。先看卷轴、两只耳朵和白尾尖，再看外袍下边缘。

![狐狸持卷待机，外袍下沿整体移动，耳尖错开](combat.gif)

![同一镜头下的四个采样时刻](idle-frames.png)

源渲染按每秒 30 帧采样，一圈取 34 帧。第 0、8、17、25 帧用于比较。把四张图的下摆对齐观察，重点看垂下的卷轴顶端是否离手、施法侧手指是否牵动袖口、尾根是否与腰断开。网页 GIF 为缩小预览，精确取帧请用自己的骨骼渲染。

## 1　先找到三种难度和共用资源

进入游戏目录 `monsters/necromancer/`。分别查看 `necromancer_A`、`necromancer_B`、`necromancer_C`。对各自的 `.art.darkest` 逐行比较，再在对应 `.info.darkest` 看技能 ID 与召唤关系。本例三种难度使用相同的身体和施放端文件。

```text
monsters/necromancer/
  necromancer_A/necromancer_A.art.darkest
  necromancer_B/necromancer_B.art.darkest
  necromancer_C/necromancer_C.art.darkest
  anim/necromancer.sprite.combat.atlas
  anim/necromancer.sprite.combat.skel
  anim/necromancer.sprite.combat.png
  anim/necromancer.sprite.attack_melee.{atlas,skel,png}
  anim/necromancer.sprite.attack_ranged.{atlas,skel,png}
  anim/necromancer.sprite.defend.{atlas,skel,png}
  fx/necromancer.sprite.smite.{atlas,skel,png}
  fx/necromancer.sprite.judgement.{atlas,skel,png}
  fx/necromancer.sprite.curse.{atlas,skel,png}
```

花括号表示分别存在这三个扩展名。先做 `combat` 的三件套。这个项目的 PNG 与 atlas 在同一个目录。完整包共 4 组身体、3 组施放特效和 3 份美术定义，共 24 个怪物资源文件。

三个难度的美术定义与原版逐行比较，都增加了 `rendering: .sort_position_z_rank_override -1`，用于控制显示前后关系。复用时先看召唤物与尾部的重叠情况。若你的目标没有遮挡问题，保留它原来的排序。不要把数值定义或为了直达 Boss 制作的遭遇地图打入皮肤包。

## 2　从一张持卷立绘拆出 13 个部件

**最容易弄错的地方是旧名字。** 本项目保留原槽位和附件名，给它们换了图并重新绑定。因此图集里搜 `head` 可能找不到新脸。先读 [layers.csv](layers.csv)，第一列从零计数，第二列是实际图集区域，第三列是制作稿中的含义，第四列是控制它的新骨骼。

| 原槽序号 | 旧区域 | 新画面 | 操作 |
| --- | --- | --- | --- |
| 0、1 | `shadow` 与 `combat` 槽 | 原阴影与原有空槽 | 保留顺序，不拿来挂耳朵 |
| 2 | `robes` | 主袍、背发和衣领 | 用上身、腰、下裙三段骨控制同一张网格 |
| 3 | `scroll_tube03` | 尾巴 | 接腰，测试时单播尾尖 |
| 4、5 | `scroll_tube01`、`scroll_tube02` | 抬起的袖子、握卷手与长卷 | 肩带袖，腕点带卷。上端跟手，下端保留垂感 |
| 6、7 | `chain_belt02`、`chain_belt01` | 施法侧袖子、手掌 | 袖口先落到腕点，再接手掌 |
| 8 至 11 | 见表中四行 | 食指、中指、无名指、小指 | 先整掌转，再叠各指相对弯曲 |
| 12 | `right_arm` | 头和面罩 | 随颈点小幅点头。面罩轮廓不拉长 |
| 13、14 | `cowl`、`ring` | 左右耳 | 耳根跟头，各自延迟少许 |

一张主袍用三根新增骨，另外 12 层各用一根，共增加 15 根 `scribe_` 骨。成品战斗待机解析出 157 根骨骼，包含沿用的原骨架。这个数量只用于复查这份案例。新项目按实际可动部位拆层。

### 实做一遍袖、掌、指

1. 在画稿标出肩点和腕点。隐藏手掌时，袖口有完整内缘。隐藏袖子时，手腕有一段可供覆盖的底色。先不画独立手指的动作。
2. 只开肩与袖的旋转，记录每帧袖口中心。把掌根跟到这个位置。手掌再绕腕点旋转，掌根不能绕远处的肩点转第二次。
3. 记录原版掌骨与指骨在同一坐标系里相对起始姿势的角差。若先把手掌应用给整只手，指根再叠加的量就是 `(指骨转角变化 − 手掌转角变化) × 系数`。本例四指分别取 0.59、0.60、0.52、0.30。已经拿到相对父骨的局部角时，不要再次扣除父骨旋转。
4. 把腕部冻结，只播手指。看到掌面缺口就补底图，整段前臂跟着转就查绑定。再固定指骨，只播掌骨，确认没有双重旋转。

### 实做一次裙摆防扭曲

原稿中自上而下设五排顶点，每排左、右各一点。以下数字是这份画稿的纵坐标，新图要重新标出同样的结构点。

| 纵坐标 | 控制骨 | 目的 |
| --- | --- | --- |
| 顶边、540 | `scribe_torso` | 衣领和肩背同步 |
| 700 | `scribe_waist` | 收腰处过渡 |
| 905、底边 | `scribe_skirt` | 白色前襟、包边和褶皱同时摆动 |

共 10 个顶点，相邻两排构成两片三角形，共 8 片。两条下缘都交给同一根裙骨，弧形花纹就不会一半往左、一半往右。尾巴单独跟腰。把动画停在尾部最左和最右，观察裙边同一个花纹尖角。关掉裙骨后尖角还跟着尾巴走，就检查尾骨权重和漏在尾图中的裙子像素。

## 3　三招只画两张攻击主体

![小狐狸待机、前伸近战、两种同姿势施法、受击和死亡](skills.png)

| 触发 | 身体 | 本例替换的施放端 | 保留的目标端或公共效果 |
| --- | --- | --- | --- |
| `unholy_smite` | `attack_melee` | `smite` 红色爪光 | `.targchestfx blood_splatter` |
| `unholy_judgement` | `attack_ranged` | `judgement` 红光 | `.targfx judgement_target` |
| `unholy_curse` | `attack_ranged` | `curse` 黑白光 | `.targfx curse_target` |
| 挨打 | `defend` 文件里的 `defend` | 检查交叉的袖子 | `fxhead` 对面罩、`fxchest` 对胸口 |
| 死亡 | `defend` 文件里的 `death` | 同一身体渐隐 | `fxdeath` 和 `death_large_boss` |

上图只叠加施放端。右下格是死亡第 8 帧，没有叠加公共死亡特效。画面看起来接近受击，是因为这个文件包含两条动画。不要按动作名凭空创建 `necromancer.sprite.death.skel`。

**遇到旧轮廓发光**　先单播 `attack_ranged`，然后依次叠 `judgement` 和 `curse`。如果只有红光描出旧手指，查 `judgement` 的 `rim_light` 附件。本例先用新手掌位置制作边缘光，再让光和人物共用同一套画稿到场景的换算。修完要回测另一招。

**遇到诅咒偏位**　先读定义。审判的 `.area_pos_offset` 是 `0 -50`，诅咒是 `-150 -50`，还有 `.target_area_pos_offset 225 0`。二者本就不同。先在无镜头运动的预览里核对手和施放光，再实测目标效果。只改出错的一端。

## 4　最短验收路线

1. 离线先按 0、8、17、25 帧检查待机，继续看末帧回首帧。再单独导出三种施放端和两条受击文件内的动画。
2. 遗迹实机从一场正常遭遇开始。三招分别记录是否实际触发，召唤后看前排单位、尾巴与卷轴之间的遮挡。未遇到某招就保留待测。
3. 检查 A、B、C 的美术定义，各难度分别记实机证据。A 难度一次胜利不能证明 B、C 已通过。死亡时检查公共效果和消失时间。
4. 在仓库根执行以下命令。预期 `skills=3 animations=4 custom_fx=3`。第二条命令还会读取三个难度的美术定义。

```sh
python -X utf8 scripts/check_case.py necromancer-fox --plan
python -X utf8 scripts/check_case.py necromancer-fox --game "游戏根目录" --package "完整小狐狸包根目录"
```

[如何交接和复验](../../HANDOFF.md)
