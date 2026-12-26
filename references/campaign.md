# 从城镇到返镇 · 固定地图实作

[锈港示范](../demos/rustport/README.md) · [读图脚本](../scripts/check_route.py) · [接入与发布](integration.md)

## 先做一段走得通的路

给新地区定一个不撞名的前缀。把想让人记住的画面标在格子上，再给每场战斗写一条玩家能学会的应对。第一版只留入口、几格走廊、一个调查物、一间有敌人的房。用现成且允许使用的占位图接通选任务、进本、移动、开战、结束和返镇。能重开再添岔道、演出和多阶段 Boss。

以下路径相对模组数据根。标识来自《第三声》正式包，供检索。建新包时一起更名，注意不要改到原版的通用类型。

| 从哪里看 | 本例读到什么 | 故障时验证 |
| --- | --- | --- |
| `campaign/town_events/airift.town_events.events.json` | `airift_letter` 的 data 指向 `plot_quest → plot_airift_01`。最低名册要求为 1 名决心 4 级，唯一，优先级 high | 达标仍要等事件选取。分开测正常抽取和强制触发，后者只验证后半段 |
| `campaign/quest/airift.quest.plot_quests.json` | `is_started_by_event`，`quest.dungeon=airift`，`difficulty=3`，`map_name=airift_01`，`goal_ids` 含 `kill_airift_arbiter_B` | 若城镇有信却没任务，查任务 ID、启动方式、地区可见性、选图布局、旧档的剧情进度 |
| `campaign/quest/airift.quest.types.json` | 目标为 `kill_monster`，`monster_class_ids` 包含 `airift_arbiter_B`，数量 1 | 把剧情目标和实际出场的怪物类 ID 对上，区分基础类与后缀 |
| `dungeons/airift/airift.dungeon.json` 与 `airift.props.darkest` | 前者登记区域及任务显示条件，后者配置走廊、房间物件等 | 对比同构建成功样本，查索引冲突、DLC 和使用的地区名。勿把样本的索引 10 当空位 |
| `maps/airift_01.csv` 和同名 `.dm` | 前者为编辑源，后者为导出物 | 修改 CSV 后重新导出，在部署副本确认时间、摘要和实际走到的内容 |
| 任务的 `town_event_result_id_on_complete` | `airift_answer`，即「酒钱已付」，酒馆三个活动免费 | 结果事件本身基础权重为 0。先查完成回调，再看冲突和顺延 |

![空椅子、两只杯子和已付的钱](../demos/rustport/return.png)

返镇图把结算结果画进场景。看图就能找到椅子和桌上的钱。后续章节如果依赖这一关，准备两份隔离存档，一份还没打完，一份早已完成。让旧档也有机会触发，别只把入口绑到一次性结算回调。

## 看懂一个单元格

打开[原 CSV](../demos/rustport/route/maps/airift_01.csv)和[具名遭遇](../demos/rustport/route/dungeons/airift/named.airift.3.mash.darkest)。逗号分格，分号分同一格内的属性。表头与图例占前两行。用正常的 CSV 读写器保留空格子、空行和末尾空列。下面是从 1 起计的文件行列。

| 第 5 行 | 该格的作用 |
| --- | --- |
| C3 → C5 → C7 | 入口、缺口杯、三名工人和机械女仆。先允许玩家观察，再进第一战 |
| C9 → C12 | 缝死的袖口、第二战。撤掉一个工人，加入唱名吏 |
| C14 → C16 | 回信、两个唱名吏同场。实际测试只剩一名合法后排时选谁 |
| C20 → C22 | 饭匣与工钱簿。`room_wall.winch` 是背景，本格没有 `mash=airift_winch` |
| C24 | 同一间房先打双使，再通过裂钟召出掌索者 |

最后一格原文如下。

```text
room;mash=airift_tribunal;texture=room_wall.heart;curio=airift_bell
```

- `mash` 查 `named.airift.3.mash.darkest` 的 `.name`，找到 `airift_listener_B airift_speaker_B`。另有 `airift.3.mash.darkest` 的普通分类池，不能按文件顺序把所有定义算成固定战斗。
- `texture` 对应 `dungeons/airift/airift.room_wall.heart.png`。走廊同理。先画一张灰度墙和一扇门，把前景、脚底、人物头肩和技能名放进去。缩小到游戏尺寸，墙上的强亮点避开武器尖端与敌人脸，门框亮度从走廊尽头也能认出。重复墙面轮换时对齐地平线、梁高与光向。分别验移动中景层、停步、进门和战斗镜头。
- `curio` 先查[物件表](../demos/rustport/route/curios/airift_curio_props.csv)的道具名与类型，再到[互动表](../demos/rustport/route/curios/airift_curio_type_library.csv)找对应区块。这里 `Summon` 第一结果为 `airift_apex`，再回具名遭遇查到目标 `airift_arbiter_B`。拒绝互动、退回后再进、召唤后撤退都应列入试玩。

## 两次练习

```sh
python -X utf8 scripts/check_route.py --goal airift_arbiter_B
python -X utf8 scripts/check_route.py "锈港完整数据根" --files --goal airift_arbiter_B
```

第一条不需要游戏，应看到 6 个房间格、16 个走廊格、5 次遭遇引用，其中 1 次是 Summon。复制 `route` 到练习目录，只把互动表里 `airift_apex` 改成 `typo`，将练习目录作为脚本第一个参数，应该报 `R5C24 missing named mash`。恢复后把 C20 的背景改名，比较静态表检查和完整包文件检查各能查出什么。

换项目用 `--map 地图名 --zone 地区名 --difficulty 3`。脚本按本例表头、单个具名遭遇文件、四邻格和互动第一召唤结果追踪，按文件顺序打印。数值索引、随机池、多结果、特殊图例或外部模组提供的素材另查。`--files` 期望资源在本包，按末尾下划线分离怪物类后缀，核对 DM、明示贴图和直接引用怪物的 info/art 文件非空。它不读取 DM 内部，也不证明岔路可回、任务能结算。

## 从编辑源到试玩

1. 比照安装构建适用的[官方制图与导出说明](https://steamcommunity.com/sharedfiles/filedetails/?id=819597757)中 Hand-Designed Dungeons 一节。用同版本有效地图模板，保留图例。在隔离的构建副本里由匹配的导出器把地图 CSV 编为 DM，记录导出日志和前后摘要。先确认所用工具本地构建与上传的边界。若流程会真实更新工坊，未经授权停在本地检查。
2. 在副本只改一个容易辨认的标记，例如第二间房的墙。检查输出文件、清单和实际加载目录，重新进本看这一处。看见旧墙先排查旧 DM、旧副本或根本没进入这条任务。
3. 加分支时给每个岔口标出进路、回路、回头所需火把和食物、必须触发的调查物。测左先、右先、只打一边、清场后折返。若使用三件保护道具，额外测未装备、少人、统一发放失败与撤退重试。
4. 交付时区分编辑源、导出副本、隔离实机、订阅回归。核对 `modfiles.txt`、双语 loc2、DM、首尾事件、奖励以及脚本辅助是否只在试玩可用。正式构建不要依赖测试档路径、演示用进程或临时加速。
