# uv 命令使用教程

`uv` 是一个由 Astral（Ruff 的开发团队）开发的极速 Python 包安装器和解析器，使用 Rust 编写。它的目标是作为 `pip`、`pip-tools` 和 `virtualenv` 的直接替代品，速度比它们快 10 到 100 倍。

## 安装 uv

在 macOS 或 Linux 上：
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

在 macOS 上也可以使用 Homebrew：
```bash
brew install uv
```

在 Windows 上：
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

或者使用 `pip`（不推荐作为主要安装方式，因为会将其绑定到特定的 Python 环境）：
```bash
pip install uv
```

## 核心功能与命令使用

`uv` 的命令设计非常直观，且许多命令直接兼容传统的 `pip` 和 `virtualenv` 工作流。

### 1. 虚拟环境管理 (`uv venv`)

替代 `python -m venv` 或 `virtualenv`。

```bash
# 在当前目录下创建一个名为 .venv 的虚拟环境
uv venv

# 指定 Python 版本创建虚拟环境
uv venv --python 3.12

# 激活虚拟环境 (macOS/Linux)
source .venv/bin/activate

# 激活虚拟环境 (Windows)
.venv\Scripts\activate
```

### 2. 包安装与管理 (`uv pip`)

替代普通的 `pip` 命令，但速度极快。请确保在执行前已经激活了虚拟环境，或者使用 `--system` 标志（不推荐）。

```bash
# 安装单个包
uv pip install requests

# 安装多个包
uv pip install fastapi uvicorn

# 从 requirements.txt 安装
uv pip install -r requirements.txt

# 卸载包
uv pip uninstall requests

# 查看已安装的包
uv pip list

# 查看依赖树
uv pip tree
```

### 3. 依赖锁定与解析 (`uv pip compile` 和 `uv pip sync`)

替代 `pip-tools` (`pip-compile` 和 `pip-sync`)。

**生成锁定文件：**
如果你有一个 `requirements.in` 或者 `pyproject.toml`，可以通过 compile 生成带有精确版本的 `requirements.txt`：

```bash
uv pip compile requirements.in -o requirements.txt

# 或者从 pyproject.toml 生成
uv pip compile pyproject.toml -o requirements.txt
```

**同步环境：**
确保你的虚拟环境和 `requirements.txt` 保持完全一致（会安装缺失的包，卸载多余的包）：

```bash
uv pip sync requirements.txt
```

### 4. 项目与工作区管理 (uv 较新特性)

类似于 `Poetry` 或 `Rye`，`uv` 现在也原生支持项目管理。

```bash
# 初始化一个新项目（生成 pyproject.toml 等文件）
uv init my_project
cd my_project

# 添加依赖并更新 pyproject.toml 和 uv.lock
uv add requests

# 运行项目中的脚本（uv 会自动管理并使用环境，无需手动激活）
uv run python main.py

# 移除依赖
uv remove requests
```

### 5. 工具和全局脚本运行 (`uv tool` 和 `uvx`)

替代 `pipx`，用于在隔离环境中安装和运行 Python 命令行工具。

```bash
# 运行一个工具，而不需要显式安装它 (相当于 npx 或 pipx run)
uvx ruff check .
# 或者
uv run --with ruff ruff check .

# 全局安装一个工具 (相当于 pipx install)
uv tool install ruff
```

## 为什么选择 uv？

1. **极致的速度**：这是最大的卖点。依赖解析和安装通常在毫秒到几秒之间完成。
2. **全局缓存**：`uv` 维护一个全局的包缓存。如果你在多个项目中使用了相同版本的同一个包，它会直接从缓存中硬链接，极大节省磁盘空间和网络带宽。
3. **Rust 编写**：没有鸡生蛋蛋生鸡的问题（不需要先有 Python 环境再去装包管理工具本身，独立二进制文件即可运行）。
4. **兼容性强**：无缝替代现有的 `pip` 和 `pip-tools` 脚本。

## 常用进阶标志参数

- `-v` 或 `--verbose`：显示详细日志信息。
- `--no-cache`：禁用缓存。
- `--python <version>`：强制指定特定的 Python 版本执行操作。
- `--resolution=lowest`：解析最低支持的依赖版本（常用于测试包向后兼容性）。

希望这份教程能帮助你快速上手并利用 `uv` 加速你的 Python 开发流程！
