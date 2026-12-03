# 语音、音效和 FMOD

## 从游戏触发点追到能听见的声音

1. 原样录一次短基线，在视频时间轴标明谁行动、技能名、命中或落空、怪物受击、字幕和环境尾音出现的时刻。同一瞬间很可能触发多个事件。把语音、字幕、角色拟音、命中特效音和共用提示音分行。
2. 在匹配这份游戏构建的事件表、声音工程或已有模组的 GUID 清单里查实际 event path。记录事件分支与宿主 bank。先关掉新包做 A，再启用新包重复做 B。游戏有随机变体时连续触发几次。
3. 选录音时登记来源与可用范围、原片入出点、准备用于哪个事件、是否有音乐或原声串入。提供命中、落空独立 WAV。保留准备音、接触瞬态和衰减尾音，按原版参考匹配声道、采样率和有效响度。试听时把游戏音乐、环境和同回合其他人物打开。
4. 用与目标运行时兼容的 FMOD 工具构建自己的 bank。按同版本成功样包设置目录和清单，让 override 指向新 bank 里真正存在的事件 GUID。编辑多条有共用声源的事件时，先确定能否仅替换其中一层。不同项目不能直接套用另一包的 GUID。
5. 离线先验证 bank 可以装载、列出的事件存在并可启动。进游戏再听实际触发、左右声像、延迟、字幕同步与尾音。加载日志只证明游戏读到了资源。共用美德、折磨、死亡之门、环境音乐各做一次对照，确认改动范围。

## 可复现的事件清单

| 包 | 原事件 | 覆盖理由 |
| --- | --- | --- |
| 小鲸鱼 | `event:/char/ally/abomination_manacles_human` | 尾巴击中。保留接触重量，追加水声回响 |
| 小鲸鱼 | `event:/char/ally/abomination_manacles_miss_human` | 尾巴落空。挥动可闻，少了命中的低频撞击 |
| 先祖 | `event:/vo/neutral/darkest_04_obstacle_01` 至 `_03` | 三段终章障碍旁白 |
| 先祖 | `event:/vo/bad/darkest_boss_01` 至 `_04` | 四段终战旁白。失败旁白 darkest_fail 保留原声 |

两个案例的实际加载关系相同。小鲸鱼的 `audio/fishmaid_tail.campaign.load_order.json` 中，`load_order` 列出 `secondary_banks/fishmaid_tail.bank`，相对于 audio 目录。相邻的 `fishmaid_tail.campaign.guid_overrides.json` 使用 `event_guid_overrides` 数组，每项有原 `event_id` 和新 `guid_override`。先祖对应的文件前缀为 `shinku_dd4`。按这个结构理解清单，再从**自己刚构建的 bank**取真实 GUID。多个模组改同一事件时还要检查加载顺序。

## 听起来不对时

- **变成一串呜声**：与原版按同起点、同感知音量切换试听。先还原呼吸起势、咬字或声带冲击、空间衰减，再评价音色。改过的版本经试玩仍较弱可以留用原声。
- **命中听不清**：检查命中和落空是否绑反，分听瞬态与尾音。适当缩短铺在前面的水噪，把拍击对齐画面接触点，再回游戏听。只把整段推响容易压住队友。
- **字幕改了还说旧话**：查字幕键、旁白事件、气泡键三条线。以某个气泡文本搜不到同名录音，并不足以证明这句一定有或没有配音。
- **音库装载失败**：先拿同一游戏版本能用的 bank 做对照，检查构建器和运行时、文件大小、相对路径、GUID 与实际发声事件。官方旧指南和当代 FMOD API 手册分别描述各自的版本。[Red Hook 制作指南](https://steamcommunity.com/sharedfiles/filedetails/?id=819597757) · [FMOD Studio Bank API](https://www.fmod.com/docs/2.04/api/studio-api-bank.html)
