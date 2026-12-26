# 从怪物画稿到能打完的一场战斗

[女仆和工人](../demos/rustport/README.md) · [地图](campaign.md) · [骨架](rigging.md) · [音效](audio.md)

## 一只怪先做什么

给它一个能让玩家改变决策的动作。锈港第一场有三个工人和一个女仆。她伸出的是一截上发条用的钥匙。先打工人、先碰女仆、留下女仆一人，应该能观察到不同情况。做设计草图时放在三名队友旁边，缩成实机大小，盖住文字让人猜谁给谁上发条。如果读成开枪，先改钥匙头、手势与目标身上的特效。

先做待机、最难的一招、受击回位。再把普通攻击、变身、死亡、尸体、特效、音效、名字和词条补齐。每加一个形态就记录它的占位、可行动次数、可选目标、是否保留状态和退场方法。故事上是同一人，游戏里可能用两个怪物类。不要按文件名后缀猜难度。

## 在正式包追一招

从 `monsters/airift_maid/airift_maid_B/` 的同名 `.info.darkest` 和 `.art.darkest` 开始。前者给出规则和 `monster_brain`，后者选择身体与两端特效。查 `raid/ai/airift13.monster_brains.json`、`effects/*.effects.darkest`，最后去 `monsters/airift_maid/anim` 和 `fx` 核对图集与骨架。可先在数据根运行以下 PowerShell。

```powershell
Get-ChildItem monsters/airift_maid,raid/ai,effects -File -Recurse -Include *.darkest,*.json |
  Select-String -SimpleMatch -Pattern 'airift_wind','airift13_wind','airift16maid_rage','airift33_protect_me'
```

| 状态与规则 ID | 身体 | 施放侧 / 目标侧 | 实际要看 |
| --- | --- | --- | --- |
| B · `airift_summon_worker` | `attack_summon_worker` | `airift_summon_worker` / 无显式目标 FX | 满场、空位、再次召唤 |
| B · `airift_wind` | `attack_wind` | `airift_wind` / `airift_wind_target` | 钥匙尖与工人身上的转动是否连续 |
| B · `airift_maid_wait` | `attack_maid_wait` | 两端均未显式指定 | 定义隐藏技能名，另查是否有分支选到它 |
| B · `airift_maid_crack` | `attack_maid_crack` | 两端均未显式指定 | 无工人在场时能否独自变身 |
| B · `airift33_protect_me` | 同上 | 无 / `airift37_neck_clasp` | 变身时谁得到守护，扣件落在谁身上 |
| E · `airift_harpoon` | `attack_harpoon` | `airift_harpoon` / `airift21_harpoon_target` | 后排、拉动、出血与落空 |
| E · `airift_backlash` | `attack_backlash` | `airift_backlash` / `airift21_backlash_target` | 前两位、位移后的回位与下次行动 |

这七个定义共用六个技能身体名。`attack_wind` 的 atlas 实际页名为 `airift11_55f67864f0a2206e.png`。仅凭 skel 的文件名拼一个同名 PNG 会漏包。`airift_wind` 的规则效果是 `airift13_wind`，还要查 buff_ids 和持续时间。别把同名 FX 当增益来源。

普通破相和带守护的破相虽然共用身体，目标演出与部分重置选项不同。两者都会走 `airift16maid_rage`，表中对 performer 设置 `.set_monster_class_id airift_maid_E`，重置血量和重置增益两项均为 false。E 的 art 额外有 `display_modifier: .anim_override rage`。B 每轮一次，E 每轮两次。切换当轮实际行动数还受时机和额外先手机制影响，要记录回合序号、行动者和转换前后的行动条。

## 怎么写可复测的敌方决策

给每个分支写两行。第一行说“现在想用哪一招”，第二行列“这一招现在能打到谁”。再查站位、存活、体型、目标限制、冷却、战斗次数和守护。一个权重很高的技能仍可能找不到接收者。以下是测试输入，预期依据定义推导，使用者需自行填观察结果。

| 输入 | 先查哪一条 | 抓哪两帧 |
| --- | --- | --- |
| 女仆满血，工人在 | B 的 `ally_alive_skill` 提高上发条倾向。该技能另有随机选友方目标，排除自身 | 举钥匙、目标生效。混编时别假定只会选工人 |
| 满血、无工人、有位置 | 召唤有场上尺寸条件、一次上限及冷却 | 召唤前后的队列，再杀工人看会否重复 |
| 受伤、有工人 | `airift33_protect_me` 有工人专属目标偏好，`airift33_guard` 交换施受方 | 护卫标志出现时、下一次单体攻击结算时 |
| 受伤、无工人 | 普通破相不应等待一个已死的友方 | 变身最后一帧和 E 的待机首帧 |
| E 面对两名英雄且后排为空 | 鱼叉仅向 34，近战另有前排范围 | 技能选择和回位，查有无无效跳过 |
| 先杀女仆，再分别保留或清掉唱名吏 | 工人脑表中女仆死亡和其他监工存活会同时影响意愿 | 锤子是否放下、剩余敌人是否继续行动 |

把 `performer_health_ratio_min/max` 的 0.99 看成原例的边界。不要原样套到另一只怪。不同血量上限可能根本取不到该比值。测试边界两侧，记录剩余 HP、DOT 和回合开始时刻。把各条件互相冲突的队形另列一行。

**锈港双唱名吏的回归例**　只剩三名英雄，唯一后排已经有标记，两名唱名吏先后行动。旧版会跳过，技能名还留在屏幕上。修订 38 补齐两名唱名吏各自的唱名目标权重。复测时换成未标记、受守护、后排为空、四人满队，分别看技能与目标。不必为了修一组目标而放宽全局眩晕、删除守护或改变所有英雄。

## 做 Boss 的交付线

1. 写出转场触发者。锈港双使结束后可以调查裂钟，召唤掌索者。女仆却是战斗中换类。前者测房间和目标进度，后者测行动队列。不要把两套方法混用。
2. 先让危险动作在没有特效和文字时也可读。受力点、目光、索子方向给出预警；名牌和状态再补充规则。攻击接触点、目标受击、音效和压力跳字各记一帧。落空另验。满屏背景动效要能独立关闭检查，主体不能依赖镜头旋转来表现力度。
3. 把演示专用逻辑列入差异表。项目试玩曾用外部工具表现技能封锁，工坊版采用原生喊话和压力。交付前用发布副本核对说明、截图和实际机制。保留失败分支、撤退、重进、任务奖励一次性和返镇事件的证据。
