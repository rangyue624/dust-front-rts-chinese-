# Dust Front RTS Demo 汉化工具

这是一个用于 `Dust Front RTS Demo` 的中文汉化工具仓库。

项目会读取 Unity `resources.assets` 中的本地化文本资源，为游戏增加 `Chinese` 语言列，并写入中文翻译内容。应用补丁后，可以在游戏语言菜单中选择中文。

## 适合小白用户的使用方式

下载仓库后，直接双击下面这些文件即可：

- `apply_translation.bat`：一键汉化
- `restore_original.bat`：一键还原
- `check_status.bat`：查看当前状态
- `install_runtime.bat`：安装或修复运行环境
- `start_tool.bat`：打开菜单版工具

这些脚本会自动：

- 检测本机是否安装 Python
- 自动创建本地 `.venv` 运行环境
- 自动安装依赖 `UnityPy`
- 自动调用汉化、还原、状态检查命令

如果电脑里没有 Python，工具会给出清晰提示，并引导用户安装 Python 3.12 或更高版本。

## 功能特点

- 自动定位常见安装路径下的 `Dust Front RTS Demo`
- 支持一键汉化、一键还原、状态查看、环境修复
- 首次生成补丁时自动备份原始 `resources.assets`
- 翻译数据集中在 `translate.py`，便于继续补充和校对

## 环境要求

- Windows
- Python 3.12 或更高版本

## 命令行使用方式

### 1. 安装依赖

```bash
python -m pip install -r requirements.txt
```

### 2. 查看当前状态

```bash
python run.py status
```

### 3. 一步完成汉化

```bash
python run.py translate
```

### 4. 分步生成和应用补丁

```bash
python run.py patch
python run.py apply
```

### 5. 恢复原版文件

```bash
python run.py restore
```

## 工作流程

`run.py` 提供以下命令：

- `status`：检查游戏资源文件、备份文件和补丁文件状态
- `patch`：读取原始资源并生成 `resources.assets.patched`
- `apply`：将补丁文件替换为当前生效的 `resources.assets`
- `translate`：自动执行 `patch + apply`
- `restore`：将游戏资源恢复为应用补丁前的版本

执行 `patch` 后会生成：

- `resources.assets.bak`：首次备份的原始文件
- `resources.assets.patched`：生成好的汉化补丁文件

执行 `apply` 后会生成：

- `resources.assets.orig`：应用补丁前的当前资源文件

## 自动路径识别

脚本会优先按以下方式寻找游戏目录：

1. 环境变量 `DUST_FRONT_RTS_DATA_PATH`
2. 仓库上一级目录中的 `Dust Front RTS_Data`
3. 常见 Steam 或联想软件商店安装路径

如果你的游戏安装在其他位置，可以手动设置环境变量：

```powershell
$env:DUST_FRONT_RTS_DATA_PATH = "D:\YourGame\Dust Front RTS_Data"
python run.py status
```

## 项目结构

```text
dust-front-rts-chinese/
|-- README.md
|-- requirements.txt
|-- pyproject.toml
|-- launcher.ps1
|-- start_tool.bat
|-- apply_translation.bat
|-- restore_original.bat
|-- check_status.bat
|-- install_runtime.bat
|-- run.py
|-- patch_assets.py
|-- translate.py
|-- LICENSE
```

## 文件说明

- `launcher.ps1`：一键工具主逻辑
- `start_tool.bat`：菜单入口
- `apply_translation.bat`：一键汉化入口
- `restore_original.bat`：一键还原入口
- `check_status.bat`：状态检查入口
- `install_runtime.bat`：环境修复入口
- `run.py`：主入口脚本
- `patch_assets.py`：兼容入口，内部复用 `run.py`
- `translate.py`：中文翻译字典

## 翻译范围

当前共整理约 679 条文本，覆盖内容包括：

- 主菜单与设置界面
- 资源、建筑、单位、武器属性
- 任务目标与结算信息
- 教程、提示与操作说明
- 阵营与单位描述

## 注意事项

- 应用补丁前请先关闭游戏
- 游戏更新后，建议重新执行一键汉化
- 如果翻译内容需要调整，直接修改 `translate.py` 中的 `TRANSLATIONS`
- 请保留备份文件，便于恢复原版

## 许可证

本项目基于 [MIT License](LICENSE) 发布。
