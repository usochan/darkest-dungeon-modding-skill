# Darkest Dungeon Modding Skill

给《暗黑地牢》一代模组作者和接手制作的 AI。[SKILL.md](SKILL.md) 按任务导航。没有安装游戏也能试关节和地图练习。

## 《锈港》第二章 · 从玩家指出的一根线查起

[![同一帧的旧版与修订版，注意顶针、袖口和左边裙褶](demos/rustport/thread.gif)](references/thread-rig.md)

左手捻线，发梢和裙子却同时往外鼓。用 [96 段采样与脚本](references/thread-rig.md) 找出最难看的一帧，再看为什么只减小摆幅会把问题挪到袖口。

```sh
python -X utf8 scripts/check_deformation.py
```

- [Boss 出招与回镜](references/boss-direction.md)　近景看着很重，拉远却瞬移。还要查预警到底跟位置还是跟人。
- [同一地区接两章](references/campaign-sequel.md)　如何让已通关的旧存档接上续章，怎样发现速测档还在用旧地图。
- [合包后的声音](references/audio-release.md)　落空也要听见怪物发力。查字幕首词、共用地区串曲和压缩后的循环。
- [从试玩到工坊](references/release-delta.md)　把临时遭遇挡在发布包外，核对订阅端实际收到的文件。

## [制作篇 · 《第三声》机械女仆与锈港](demos/rustport/README.md)

| 常态 · 左为着色，右为同帧分层 | 破相 · 看镜片、弹簧和小腿 |
| --- | --- |
| ![女仆常态](demos/rustport/maid.gif) | ![女仆破相](demos/rustport/maid_broken.gif) |

从[一张图绑出会提裙的女仆](references/rigging.md)，再看[七招与两种形态](references/encounters.md)、[六个房间如何安排五场战斗](references/campaign.md)、[配乐换相与配音](references/score-voice.md)。附 [关节表](demos/rustport/maid.csv)、[终战试听](demos/rustport/transition.mp3) 和 [英文干声](demos/rustport/voice-04.wav)。

```sh
python -X utf8 scripts/rig_lab.py maid --html maid.html
python -X utf8 scripts/check_route.py --goal airift_arbiter_B
```

用浏览器打开新生成的 `maid.html`，选中 `key`，拖动滑条看钥匙轴。第二条命令沿调查表追到最后一战。完整步骤和适用范围在[制作示范](demos/rustport/README.md)。

## 换皮篇 · 英雄和 Boss

| 英雄 · [Grok 大小姐替换恶女](demos/grok/README.md) | Boss · [跛行者 · 大肥鱼与小鲸](demos/whale-shambler/README.md) |
| :---: | :---: |
| ![Grok 战斗待机，注意肩上的长柄和鞋底](demos/grok/combat.gif) | ![大肥鱼战斗待机，观察烛火、腹口与触须](demos/whale-shambler/combat.gif) |
| [七招与受击](demos/grok/skills.png) · [行走](demos/grok/walk.gif) · [图标与城镇](demos/grok/town.png) | [四招动图](demos/whale-shambler/attack.gif) · [拆层图](demos/whale-shambler/binding.png) · [48 槽绑定表](demos/whale-shambler/layers.csv) |
| 练习同一姿势配不同特效，检查四套皮肤槽位 | 练习腹口开合与烛光跟随，沿召唤链检查[小鲸](demos/whale-shambler/calf.gif) |

Grok 更新了待机与行走。可以从[同一张脸为什么动起来发虚](demos/grok/README.md#detail)开始，试着定位裙摆突然上提的原因，再看[折磨与美德的演出](demos/grok/resolve.png)。

### 把这一段发给 AI

> 先读仓库根目录 SKILL.md 和最接近我目标的一个案例。我要把〔原职业或 Boss〕换成〔新形象〕，保留原玩法。先查我这台电脑里的原版调用，给出实际文件路径、需要画的姿势、复用的特效和还缺的材料。先做战斗待机和最难的一招，交付同尺度动图、关键帧和自查结果。看不到的资源写待确认，没进游戏测过的项目保留待测。

### 先跑一次无需游戏的练习

在克隆目录打开终端，使用 Python 3.9 或更新版本。脚本只用标准库。

```sh
python -X utf8 scripts/check_case.py grok
python -X utf8 scripts/check_case.py whale-shambler
python -X utf8 scripts/check_case.py grok --plan
```

前两条核对案例目录，第三条输出可复制的逐招验收表。只有提供游戏路径或完整包路径，脚本才会检查相应实物。示例是作者项目的离线渲染和教学数据，仓库不附完整模组、游戏资源包、存档或上传凭据。

[第一次做换皮](references/first-build.md) · [动作与防扭曲](references/motion.md) · [音效和字幕](references/audio.md) · [接入与发布](references/integration.md) · [交接与复验](HANDOFF.md)
