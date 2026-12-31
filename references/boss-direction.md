# Boss 出招、回镜和锁格预警

[制作入口](../SKILL.md) · [怪物决策基础](encounters.md) · [动作排查](motion.md) · [音效与 FMOD](audio.md)

先做一招能打乱队形的单体攻击和一次全队攻击。录下从待机到下一人行动的全过程。盖住技能名和跳字后，仍能看出谁主动发力、打到了谁、谁躲开了，再把这个动作推广到其他形态。

下文用《锈港》0.40 的本地成品举例。内部 ID 只供定位。仓库不含游戏文件，校验需要另有完整模组。其他项目应先按 [技能调用表](encounters.md#在正式包追一招) 找到自己的数据。

## 1　近景打得重，为什么一回去就像瞬移

同一次出招，截**出招前宽镜、接触近景、拉回后仍保持攻击的宽镜、待机首帧**。最有用的是第三张。近景和第三张可能仍是同一握拳姿势，镜头已经变了。第三张和第四张的差异才能说明角色切换时跳了多少。

| 症状 | 先查哪里 | 试一次最小改动 |
| --- | --- | --- |
| 近景武器够长，本体却倒退到画面边缘 | 用同一目标对比受击和出招近景。查 `.art.darkest` 的 `.area_pos_offset`、`.target_area_pos_offset`、`defending_area_pos_offset: .offset`，再看根骨和头骨 | 先让身体回到能发力的位置。距离过长时缩短攻击物、调整尖端角度，保留朝向目标的头肩前压 |
| 拉远后本体跳回去 | 在两张宽镜上量固定点。地面怪量承重脚、髋、眼睛，悬空怪量吊点、眼睛、口缘 | 关键打击姿势保持住，只在收尾调整偏得最远的主体部位。检验武器有没有被拖回去 |
| 接触点来回蹭，像打了两次 | 暂关施放特效，逐帧看武器尖端或腕部在世界坐标中的轨迹 | 锁住末端的世界位置和角度，父骨回正时反算子骨局部变换。局部轨道写死会让末端跟父骨一起退 |
| 进入下一形态后整个场地跟着动 | 把远景上的一个固定亮点与怪物的吊点分别标出，看它们是否同步摇摆 | 固定场景用 `.info.darkest` 的 `battle_backdrop:`，核对 `.background_name`、`.animation` 和 `.isFlat`。本例从开战即换景，战斗中只改变角色与局部光效 |

**一次有效的收尾调整。** 本例五个攻击片段长约 1.867 动画秒。保留开头至 1.467 秒的动作，随后用约 0.186 秒把头骨移向同形态待机眼位，约 1.653 秒停稳，剩下约 0.214 秒保持。吊索近头端跟随，远端固定。伸手攻击另把腕部保持在校正开始时的世界位置。若有 1.5 倍加速，校正和停稳分别只剩约 124 和 142 毫秒。先看实速，再慢放定位。

把同一个眼角在两张宽镜上的距离记为 `hypot(x末 - x待机, y末 - y待机)`。一次 1280 宽的离线对照中，`attack_erase` 的眼位差从 32.5 降至 0.5 像素，口缘仍差 21.4 像素。换一招 `attack_cry`，眼位只有 1.3 像素，口缘却从 11.8 增至 15.6。两处都要看。张口本身允许有差异，铰链脱开、眼睛换了朝向、轮廓突然变小都要返工。这些数字仅用于比较同一投影下的前后版本。

## 2　玩家要看见力传到目标

沿着一条动作画出**身体发力 → 武器离开身体 → 接触目标 → 目标反应**。例如突刺先让视线、头部、刺尖指向同一人。伸手攻击要能从身体内部一路看见前臂接到手掌，检查最张开的一帧和回镜时的遮挡。只用一张强姿势也可以，避免把攻击倒放一遍当收招。

- **单体**　技能行的 `.anim` 选择攻击身体，`.targchestfx "blood_splatter"` 把命中反馈挂在目标胸口。英雄受击时可能弯腰，胸口和站位中心会错开。用近战、后排各试一次，别在攻击图固定画一团血。
- **群体**　复测一次全中和一次一、四号中、二、三号闪避。曾有一号位跳出伤害却看不见血花，巨大的攻击轮廓挡住了前排。先在同帧单看英雄和目标效果，再叠回身体。调整两侧构图后还要看中央目标。额外叠全屏血花会让闪避者也像被打中。
- **声音**　记录出招声、接触重音、受击反应的时间。先静音判断方向，再闭眼听能否区分蓄力、击中、擦空。落空保留怪物发力声和破空声，去掉肉体受击重音。核对 `audio/*.campaign.guid_overrides.json` 中的 `event_id`、`guid_override` 和实际音库。该包还覆盖了带模式后缀的命中、`_miss` 分支。写有映射的分支仍需验证是否会触发。

## 3　转阶段后，连受击和死亡也要跟着换

[女仆案例](encounters.md)用 `.set_monster_class_id` 换类。这里沿用同一怪物类，按下表分开检查战斗规则和显示。

| 查哪层 | 具体做法 |
| --- | --- |
| 规则 | 从 `monsters/air2_clerk/air2_clerk_B/` 的 `.info.darkest` 查默认 `mode`、每招 `.valid_modes` 和 `.effect`。在 `effects/air2_ledger.effects.darkest` 与 `effects/air2lament22.effects.darkest` 找施放者的 `.set_mode`。本例切模式设置了 `.on_hit true .on_miss true .apply_once true .queue false`，用全闪避和群攻多次命中分别查是否只推进一步 |
| 待机 | 同目录 `.art.darkest` 的 `.custom_idle_anim_name` 指向 `anim/air2_clerk.sprite.combat.skel` 内的片段，另查 `.custom_idle_round_duration`。多个模式可以共用一个待机，不能由待机名反推下一招 |
| 受击与死亡 | 本例 `air2_clerk.sprite.defend.skel` 同时装有 `defend_<模式>` 和 `death_<模式>`。新增 `redfocus`、`redpin`、`redwave`、`redbeam` 时，两类片段都要有对应项。每个中间模式分别打一次普通伤害和致死伤害，看是否闪回旧形态。另核对 `commonfx: .deathfx` 及实际尸体规则 |
| 阈值 | 脑表的 `performer_health_ratio_min/max` 使用 0.6。满血 172 时验 104 与 103。再测持续伤害跨线、跨线时被晕、恢复后首动。换成能整除的血量上限，另验恰好等于阈值时有无重复候选 |

## 4　锁第三格，让玩家有一次能改变结果的选择

先写玩家可以怎样应对。第三格亮起后，换人接招，或守护当前第三格的英雄。原先站在第三格的人走开，警告应留在原处。**预警、选中、实际承伤、清标**分别记录，守护者代受时尤其容易误判落点。

1. **预警。** 本例 `air2_clerk_focus` 用 `.target 3` 指定格子，`.dmg 0 0`，不允许反击，附原版 `Rank Target Enemy 1`。在游戏根 `effects/base.effects.darkest` 查 `.performer_rank_target 1`。名字末尾的 1 不能用来推断攻击第一格。另对照原版先知的 `prophet_mark`，它还有额外选人的设置，固定单格时不要照搬。
2. **留时间。** 该怪每轮两动。`raid/ai/air2_ledger.monster_brains.json` 的 `bonus_initiative_desires` 用 `last_skill`、`is_post_turn` 和 `combat_skill_id_override` 在特定动作后尝试追加预警。预警本身也有普通行动路径。两种情况都检查。正常流程在预警和释放之间安排三次首领常规行动，给英雄留出一整轮行动机会。测本轮末动、下轮抢先的最紧情况，另记眩晕影响。不能把两次敌方行动直接当成两轮。
3. **释放。** `air2_clerk_beam` 再写 `.target 3`，预警和释放分别限 `.per_battle_limit 1`。这条路径靠固定目标范围选格，脑表目标类型仍是 `random_target`。普通标记、跟随某人的贴图都不能替代这个限制。复查只有真正释放的技能使用 `attack_beam`，中途攻击应有不同轮廓和声音。
4. **退路。** 预警前只剩一两人时走 `lament_safe`，不亮第三格。已亮起后减员，在 `redpin`、`redwave` 或 `redbeam` 检查 `abort`。它改打前排，使用另一种身体动作。释放和取消两条路径都调用 `Clear Enemy Rank Target With Result`，对应原版 `.clear_rank_target 1234 .apply_with_result true`。核对结果出现后光柱消失，并在下一位行动时再查一次。撤退、击杀、重进单测。

## 5　把缺员当成常规测试

先按 `.valid_modes`、血量、存活人数和次数筛技能，再用 `.launch`、`.target` 与 `target_selection_desires` 验证还有合法目标。一个例子是本作 `hand` 模式在高血量时，四人、三人、两人、一人分别用 `~34`、`~23`、`~12` 和 `1`。即使共用同一攻击动作，每个技能 ID 也要有目标规则。只有一人时测试一次先闪避，下一动应仍能继续。

### 只读练习

进入含 `monsters` 和 `raid` 的**模组数据根**，在 PowerShell 用 Python 3 运行。这个例子按 0.40 的单行字段格式读取。只推演两个按人数分支的模式，按该例 `specific_skill` 中同技能的正负权重相加，假定场上英雄从前排连续站位。其他脑表有冷却、多种欲望、体型或额外限制时，先扩充条件。通用性检查见[资源接入](integration.md)。

```powershell
@'
from pathlib import Path
from collections import Counter
import json, re

root = Path("monsters/air2_clerk")
actor = "air2_clerk_B"
def index(ext):
    text = (root / actor / f"{actor}.{ext}.darkest").read_text("utf-8-sig")
    return dict(re.findall(r'^skill: \.id "([^"]+)" (.*)$', text, re.M))

info, art = index("info"), index("art")
ai = json.loads(Path("raid/ai/air2_ledger.monster_brains.json").read_bytes())
brain, = [b for b in ai["monster_brains"] if b["id"] == actor]
rules = [r["data"] for r in brain["skill_selection_desires"]]
targets = {r["data"]["specific_combat_skill_id"] for r in brain["target_selection_desires"]}
assert info.keys() == art.keys() == targets == {r["combat_skill_id"] for r in rules}
for key, row in art.items():
    name = re.search(r'\.anim "([^"]+)"', row)[1]
    assert (root / "anim" / f"{root.name}.sprite.{name}.skel").is_file(), key

clear = '"Clear Enemy Rank Target With Result"'
for k in ("focus", "beam"):
    row = info["air2_clerk_" + k]
    assert re.search(r'\.target 3\b', row) and re.search(r'\.per_battle_limit 1\b', row), k
assert [k for k, row in art.items() if '.anim "attack_beam"' in row] == ["air2_clerk_beam"]
assert '"Rank Target Enemy 1"' in info["air2_clerk_focus"]
assert {k for k, row in info.items() if clear in row} == {"air2_clerk_beam", "air2_clerk_abort"}
for n in (4, 3, 2, 1):
    weights = Counter()
    for d in rules:
        if d.get("heroes_min", 1) <= n:
            weights[d["combat_skill_id"]] += d["base_chance"]
    for mode, primary, fallback in [("redfocus", "focus", "lament_safe"),
                                  ("redbeam", "beam", "abort")]:
        chosen = [k for k, row in info.items() if weights[k] > 0
                  and f'"{mode}"' in row.split(".valid_modes ")[1].split(" .")[0]]
        assert chosen == ["air2_clerk_" + (primary if n >= 3 else fallback)], (mode, n, chosen)
        print(n, mode, chosen[0])
'@ | python -B -X utf8 -
```

预期输出八行。四人、三人时两行分别选 `focus`、`beam`，两人、一人时分别选 `lament_safe`、`abort`。这只验证数据之间能对应。实际是否留足操作时间、柱子有没有跟人移动、守护是否转伤和声音是否准时，都要实机验证。

按 [交接模板](../HANDOFF.md) 记录一条最不利的实测。写明游戏速度、每轮行动顺序、预警出现和消失时的站位、选中者与实际承伤者，附回镜前后两张宽镜图。只跑过脚本的项目保留“实机待测”。
