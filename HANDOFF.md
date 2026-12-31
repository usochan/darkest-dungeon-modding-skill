# 新会话接手与复验

仓库入口是 [SKILL.md](SKILL.md)。整章项目先记录正在制作的版本、数据根和最短复现路径。示范链接可以单独发给下一位作者，运行脚本需要仓库的相对目录结构。

| 目标 | 阅读顺序 | 第一项练习 |
| --- | --- | --- |
| 续章与更新 | [接续](references/campaign-sequel.md) → [发布](references/release-delta.md) | 从没有续章记录的旧档返镇，逐项核对发布差异 |
| 局部鼓包和收招跳位 | [捻线](references/thread-rig.md) → [回镜](references/boss-direction.md) | 跑 `python -X utf8 scripts/check_deformation.py`，查最差帧和两张宽镜 |
| 新战役 | [锈港](demos/rustport/README.md) → [地图](references/campaign.md) → [战斗](references/encounters.md) | 追踪裂钟，区分清场和任务完成 |
| 机械女仆 | [绑定](references/rigging.md) → [音乐与配音](references/score-voice.md) | 复算提裙手与裙片距离，再听一次过门 |
| 英雄 | [Grok 大小姐](demos/grok/README.md) → [技能表](demos/grok/case.json) | 找出 01、04 共用的姿势，再列出两套施放特效 |
| Boss | [跛行者 · 大肥鱼与小鲸](demos/whale-shambler/README.md) → [分层表](demos/whale-shambler/layers.csv) | 区分槽骨和权重骨，追踪前冲如何召唤小鲸 |
| 完全从零做 | [第一次绑定](references/first-build.md) → [动作排查](references/motion.md) | 列出待机骨架、图集、贴图路径和一个容易拉扯的关节 |
| 实机排查 | [资源接入](references/integration.md) → [语音与字幕](references/audio.md) | 记录第一条错误、实际加载路径、触发条件及对照组 |

## 可直接粘贴的任务

> 读本仓库 SKILL.md 和对应案例。我希望把〔目标〕替换为〔角色〕。游戏和素材在〔路径〕。先核对本机定义，输出技能、身体、施放特效、目标特效、复用项和验收动作。保留已认可的角色特征。先提交一圈待机、最难一招的关键帧和修改建议。不要编造路径、事件或实测记录。没有完整游戏时列出可做的部分和缺件。

## 三级检查

**第一级，只有仓库。** 在仓库根目录运行，Python 3.9+，无需装第三方库。

```sh
python -X utf8 scripts/check_case.py grok
python -X utf8 scripts/check_case.py whale-shambler
python -X utf8 scripts/check_case.py grok --plan
python -X utf8 scripts/check_case.py whale-shambler --plan
```

前两条检查案例数据与媒体是否存在。后两条把逐招表打印到终端，复制到自己的记录里。四个 TODO 分别是稿件、离线渲染、实机和订阅回归。填证据文件名或复现步骤。另记非主动动作。

**第二级，有游戏或完整模组。** 两个路径参数都可单独用。游戏目录含 `heroes` 和 `monsters`。英雄包根目录含 `heroes/hellion`，Boss 包根目录含 `monsters/shambler` 和 `monsters/shambler_tentacle`。`demos` 不能当作完整包传入。

```sh
python -X utf8 scripts/check_case.py grok --game "游戏根目录" --package "完整英雄包根目录"
python -X utf8 scripts/check_case.py whale-shambler --game "游戏根目录" --package "完整 Whale-Shambler 包根目录"
python -X utf8 scripts/audit_package.py "自己的发布包根目录"
```

Grok 为 7 招、14 组动作、5 组替换特效。跛行者和小鲸合计 4 招、9 组身体、4 组施放特效。用 `--game` 核对 A、B、C、E 共八份美术定义。用 `--package` 检查 13 套三件组，包内若覆盖这两种怪物的美术或数值定义会报错。`check_case.py` 只覆盖案例中的单页布局，检查调用、非空骨架、页名与 PNG 头尺寸。它不会解析骨架内部、检查全部图标或判断动作质量。其他项目先按目标改表与检查逻辑。

`audit_package.py` 另查清单、音库路径和事件映射。ERROR 返回 1，REVIEW 需人工判断。实际遇到过上传器重写元数据后，清单中记录的清单自身或 `project.xml` 大小与磁盘不同。先核对报错的具体文件。若是动作资源缺失、空文件或字节不符，修好后重新制包。不要修改订阅目录来掩盖打包问题。

**第三级，实机。** 先确认待机，再测动作和特效，最后用干净订阅副本复测。明确区分游戏直接加载工坊、测试环境映射到工坊目录、制作包覆盖三种方式。确认游戏读取路径，保留复现条件，视频演示设置与发布包分开。

## 每次交接留下这张表

| 触发和站位 | 文件或事件 | 预期画面 | 实际证据 | 未通过时先查 |
| --- | --- | --- | --- | --- |
| 恶女一号位打四号位 | `attack_leap` + `iron_swan` | 鞋尖短暂离地，弧光对齐 | [离线关键帧](demos/grok/impacts.png) | 单播脚踝和光弧 |
| 跛行者后撤 | `attack_spores` + `spores` | 星孢离开腹口，目标胸部出现血花 | [施放端离线帧](demos/whale-shambler/skills.png)，目标待测 | 分开查施放端、目标端和偏移 |
| 自己的项目 | 填相对路径 | 填可观察的条件 | 待测 | 写下一次只改哪一项 |
