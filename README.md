# 小米电脑管家 · 隐藏电池性能模式卡片

在 Windows 版小米电脑管家的托盘控制中心折叠「电池性能模式」卡片，下方的设备栏和快捷按钮会自动上移。仅修改界面显示，保留原来的电源策略和投屏组件。

非官方工具。仓库包含工具源码、合成测试用例和脱敏效果图，不分发小米软件。

## 效果对比

| 隐藏前 | 隐藏后 |
| :---: | :---: |
| <img src="docs/images/before.webp" alt="隐藏前：电池性能模式卡片可见" width="320"> | <img src="docs/images/after.webp" alt="隐藏后：电池性能模式卡片已移除，设备栏和快捷按钮上移" width="320"> |

*截图中的账号信息、头像及设备预览均已脱敏。*

## 使用方法

需要 Windows 和 Python 3.9 或更高版本，无需第三方库。在本项目目录中打开 PowerShell，先检查布局。

```powershell
py -3 panel.py
```

输出 `visible` 表示识别到原始布局，`hidden` 表示识别到本工具的折叠布局。当前只允许目录版本 `6.0.2.47`，并核对已验证 DLL 的 SHA-256。无法唯一匹配、版本或摘要不符时会停止。

**修改会使有效的数字签名失效，可能导致管家无法启动或在更新时被覆盖。** 先另存一份原件。若接受风险，请从托盘彻底退出管家，在管理员 PowerShell 中运行以下命令，然后重新启动管家。

```powershell
py -3 panel.py hide
```

默认扫描 `%ProgramFiles%MIXiaomiPCManager*XiaomiPCManager.dll`。若有多个版本或使用自定义安装目录，可在命令后追加 `--dll "D:AppsXiaomiPCManagerXiaomiPCManager.dll"` 指定实际文件。

## 恢复

退出管家，再以管理员权限执行以下命令。

```powershell
py -3 panel.py restore
```

首次隐藏会在组件旁创建 `XiaomiPCManager.dll.performance-card.bak`。工具仅在还原结果与这份备份逐字节一致时才写入。备份冲突时请先核实版本，不要用旧版文件覆盖新版。文件占用时请退出相关程序后重试。若备份丢失，可使用官方安装包修复。

## 实现与测试

工具通过相邻控件标识定位 WPF BAML 中的可见性绑定，等长替换为 `Collapsed`，随后在同一目录中用临时文件替换目标。工具不会联网、自动提权、停止服务或结束进程。

运行 `py -3 -m unittest` 可在临时目录测试隐藏、还原、重复运行、布局歧义和备份冲突，无需安装管家。

MIT 许可证仅适用于本项目代码。小米及相关商标归各自权利人所有。
