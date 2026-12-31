# 从速测目录到一次可验证的工坊更新

[接入与兼容](integration.md) · [两章共区](campaign-sequel.md) · [交接模板](../HANDOFF.md)

《锈港》有一次只想修待机。为了看清前后两种形态，临时把开场遭遇换成了两名裁缝。实测里两人正常出现，恰好证明这份测试目录**不能直接上传**。

## 发什么，先写出来

| 环节 | 先保留什么 | 哪种差异应当停下来查 |
| --- | --- | --- |
| 锁定旧版 | 订阅端已经下完的文件清单、每项大小及 SHA-256、版本、目标游戏和现有工坊条目 | 远端已经被更新、目录和上次交付不一致、混入其他本地覆盖 |
| 制作候选 | 从干净副本开始，只放入确认的文件。若改一个待机骨架，预期仅有对应 `.skel`、`project.xml` 和 `modfiles.txt` | 出现英雄属性、全局速度、HUD、遭遇表、预览稿、调试日志、存档或打包脚本 |
| 临时测试 | 独立目录和专用槽位。备份后对照标记、文件名及哈希。验证实际读到的模组目录和当前地图 | 隔离失效、用户接管输入、测试程序异常退出。先停止输入，确认游戏退出后再恢复临时槽并核对 |
| 交付 | 逐一核对临时样本与候选的已知差异。补做成品目录的加载与清单检查 | 依赖了只在测试包存在的资源，或测试的骨架和待发文件哈希不同 |

**保留资产来源。** 试玩包可留给作者，制作工程和旧版回滚副本放在发布目录之外。共享地牢、事件和本地化的章节要核对共同依赖。删图时先解析所有 atlas 页名和直接引用，分清页面、附件名和编辑器中间图。处理透明边要按加载器的预乘方式验收。音乐压缩单独核对解码、寻址与接缝，见[声音回归](audio-release.md)。

## 两次检查用同一份输入

先在仓库根目录执行 `python -X utf8 scripts/audit_package.py "候选目录" --game "游戏根目录"`。脚本检查清单里列出的文件、音库与事件，提示需要人工复核的玩法定义。它不会证明所有实际文件都已入清单，更不能证明某招打到了谁。

再将下面保存为工作目录外的 `compare.py`。两个参数都指向**同一种发行格式**的数据根，勿将整个游戏目录或试玩合集作为参数。此例针对含清单的直接内容包。它拒绝链接、误写的相对路径、同名覆盖、清单遗漏和大小不符。全程只读。

```python
import hashlib
import sys
from pathlib import Path

def inventory(folder):
    root = Path(folder).resolve(strict=True)
    entries = {}
    for line in (root / "modfiles.txt").read_text("utf-8-sig").splitlines():
        if not line.strip():
            continue
        name, size = line.rsplit(None, 1)
        name = name.replace("\\", "/")
        if (":" in name or any(x in ("", ".", "..") for x in name.split("/"))
                or name in entries):
            raise ValueError(name)
        entries[name] = int(size)
    found, digest, seen = {}, {}, set()
    for f in root.rglob("*"):
        if f.is_symlink() or f.resolve() != f:
            raise ValueError(f"link: {f}")
        if not f.is_file():
            continue
        key = f.relative_to(root).as_posix()
        if key.casefold() in seen:
            raise ValueError(key)
        seen.add(key.casefold())
        if key != "modfiles.txt":
            found[key] = f.stat().st_size
        h = hashlib.sha256()
        with f.open("rb") as stream:
            for block in iter(lambda: stream.read(1048576), b""):
                h.update(block)
        digest[key] = h.hexdigest()
    if not entries or found != entries:
        bad = sorted(k for k in found.keys() | entries.keys()
                     if found.get(k) != entries.get(k))
        raise ValueError(f"empty or inconsistent manifest: {bad[:10]}")
    return digest

a, b = map(inventory, sys.argv[1:])
changed = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
print(len(a), len(b), len(changed))
for path in changed:
    print("+" if path not in a else "-" if path not in b else "*", path)
sys.exit(int(bool(changed)))
```

- 上传前运行 `python compare.py 上一版 候选`，有差异会返回 1。对照预期逐项解释。这个例子预期是两个 839 文件的目录和 3 项差异。
- 发布后运行 `python compare.py 候选 订阅回下载`，本例预期为 `839 839 0`。确认订阅已结束下载，使用实际落盘的副本。不要把候选复制回订阅目录来制造通过结果。
- 若封装工具会改文件名或补元数据，先保留工具最终产物。这个项目的工坊副本使用带条目编号前缀的 `.loc2`，本地开发包没有前缀。先查上次成功的订阅副本及当前工具做了什么，避免重复添加编号。

## 已授权覆盖时怎样避免误发

1. 核对目标游戏、原条目、所有者、当前版本和可见性。只提交用户授权的内容，保留未要求改动的标题、图集、说明、可见性。开发目录里的旧项目字段可能和线上状态不同。
2. 保存第一次请求与回执。遇到超时或网络错误，先看客户端日志和远端更新时间。有一次更新在下载旧清单时收到 HTTP 502，确认远端仍是原版本后才重试。若已有成功回执，只重做查询与订阅核验。
3. 读取完整简介。简略查询可能把换行折成空格，让校验误判。另核对条目及可见性，并比对订阅内容。
4. 最终记录分开写明离线验证、临时遭遇实测和回下载一致性。并排放了两个形态，只能证明它们能显示，仍需在正式编队检查实际切换条件。
