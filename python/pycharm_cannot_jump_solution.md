# 解决 PyCharm 安装依赖后无法跳转（Go to Definition 失效）的问题

在使用 `uv`、`pip`、`poetry` 等工具安装完 Python 依赖包后，如果遇到 PyCharm 代码无法跳转、代码飘红或没有代码提示的情况，通常是因为 **PyCharm 没有识别到安装这些包的虚拟环境**。

以下是排查和修复的步骤：

## 1. 配置正确的 Python 解释器（最常见原因）

`uv` 或其他工具通常会在项目根目录创建一个虚拟环境（如 `.venv`）。你需要让 PyCharm 使用这个环境：

1. 打开 PyCharm 设置：
   - Mac: `PyCharm` -> `Settings...` (或 `Cmd + ,`)
   - Windows/Linux: `File` -> `Settings...`
2. 导航到 `Project: <你的项目名>` -> **`Python Interpreter`**。
3. 检查当前的 Interpreter 是否指向项目内的虚拟环境。如果不是：
   - 点击下拉框旁的 **`Add Interpreter`** -> **`Add Local Interpreter...`**
   - 选择 **`Virtualenv Environment`** (或 `Existing environment`)。
   - 勾选 **`Existing`**。
   - 浏览并选择项目根目录下的 `.venv` 中的 Python 可执行文件：
     - **Mac/Linux:** `项目路径/.venv/bin/python`
     - **Windows:** `项目路径\.venv\Scripts\python.exe`
   - 点击 `OK` 保存。
4. 确保在包列表中能看到新安装的依赖，点击 `Apply` 和 `OK`。

*等待 PyCharm 底部状态栏的 "Updating skeletons" 或 "Indexing..." 完成，跳转功能即可恢复。*

## 2. 清除 PyCharm 缓存并重启

如果环境配置正确但仍无法跳转，可能是 PyCharm 索引卡住：

1. 点击顶部菜单栏 **`File`** -> **`Invalidate Caches...`**。
2. 勾选所有选项（特别是 `Clear file system cache and Local History`）。
3. 点击 **`Invalidate and Restart`**。
4. 等待 PyCharm 重启并重新建立索引即可。

## 3. 验证依赖是否安装到本地虚拟环境

确保包没有被错误安装到全局环境：

1. 打开 PyCharm 底部的 **Terminal（终端）**（通常会自动激活 `.venv`）。
2. 输入 `uv pip list` 或 `pip list`，检查需要的包是否存在。
3. 如果不存在，请在当前项目目录下重新执行安装命令（如 `uv sync`）。

## 4. 标记源码目录（Sources Root）

如果无法跳转的是你自己编写的模块代码：

1. 在左侧项目目录树中，找到存放源码的文件夹（如 `src`）。
2. 右键点击该文件夹 -> **`Mark Directory as`** -> **`Sources Root`**。
