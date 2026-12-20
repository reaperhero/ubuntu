# Alfred 使用文档

Alfred 是 macOS 上常用的效率启动器，可以用来快速打开应用、查找文件、执行系统命令、搜索网页、管理剪贴板，以及通过 Workflow 扩展自动化能力。

## 安装

1. 访问 Alfred 官网下载并安装。
2. 打开 Alfred 后，在 `System Settings` -> `Privacy & Security` 中授予必要权限：
   - `Accessibility`：允许 Alfred 执行系统级操作。
   - `Full Disk Access`：允许 Alfred 搜索更多文件路径。
   - `Automation`：允许 Alfred 调用其他应用。
3. 在 Alfred 设置中确认默认唤起快捷键，常用设置为 `Option + Space`。

## 基础使用

按下 Alfred 唤起快捷键后，可以直接输入关键字：

| 场景 | 示例 | 说明 |
| --- | --- | --- |
| 打开应用 | `chrome` | 搜索并打开 Google Chrome |
| 查找文件 | `open README` | 搜索并打开文件 |
| 网页搜索 | `google alfred workflow` | 使用 Google 搜索 |
| 计算器 | `1024 / 8` | 直接返回计算结果 |
| 字典查询 | `define cache` | 查询英文单词含义 |
| 系统命令 | `sleep`、`restart`、`shutdown` | 执行睡眠、重启、关机等操作 |

## 常用快捷键

Alfred 的快捷键大多可以在 `Alfred Preferences` 中自定义。下面是常见默认或推荐配置。

| 快捷键 | 功能 | 说明 |
| --- | --- | --- |
| `Option + Space` | 唤起 Alfred | 最常用入口，可在 `General` 中修改 |
| `Command + ,` | 打开 Alfred 设置 | 在 Alfred 输入框激活时使用 |
| `Enter` | 执行当前选中项 | 打开应用、文件或执行命令 |
| `Command + Enter` | 显示文件操作菜单 | 对文件执行复制、移动、删除、邮件发送等操作 |
| `Option + Enter` | 使用备用动作 | 具体行为取决于当前条目类型 |
| `Command + 数字` | 选择对应搜索结果 | 例如 `Command + 1` 打开第 1 个结果 |
| `Command + C` | 复制当前结果 | 复制选中结果的名称或路径 |
| `Command + L` | 大字显示 | 将当前输入或结果以大字方式显示 |
| `Command + Y` | 快速预览 | 使用 macOS Quick Look 预览文件 |
| `Esc` | 关闭 Alfred | 退出当前输入框 |
| `↑` / `↓` | 切换结果 | 在搜索结果中上下移动 |
| `Tab` | 自动补全 | 补全当前关键字或进入下一层 |

## 文件搜索

Alfred 支持通过关键字查找文件、目录和内容。

| 关键字 | 用法 | 说明 |
| --- | --- | --- |
| `open` | `open nginx.conf` | 查找并打开文件 |
| `find` | `find nginx.conf` | 在 Finder 中定位文件 |
| `in` | `in error message` | 搜索文件内容 |
| `tags` | `tags important` | 按 Finder 标签搜索 |

常用操作：

1. 搜索到文件后按 `Enter` 打开。
2. 按 `Command + Enter` 进入文件操作菜单。
3. 按 `Command + Y` 快速预览文件内容。
4. 按 `Command + C` 复制文件路径或文件名。

## 网页搜索

Alfred 内置多个网页搜索入口，也可以自定义搜索。

| 关键字 | 示例 | 说明 |
| --- | --- | --- |
| `google` | `google golang context` | Google 搜索 |
| `wiki` | `wiki linux` | Wikipedia 搜索 |
| `maps` | `maps shanghai` | 地图搜索 |
| `translate` | `translate hello` | 翻译搜索，取决于配置 |

自定义搜索路径：

1. 打开 `Alfred Preferences`。
2. 进入 `Features` -> `Web Search`。
3. 点击 `Add Custom Search`。
4. 配置搜索 URL、标题和关键字。

示例 URL：

```text
https://www.google.com/search?q={query}
```

## 剪贴板历史

剪贴板历史属于 Powerpack 功能。

推荐快捷键：

| 快捷键 | 功能 |
| --- | --- |
| `Command + Option + C` | 打开剪贴板历史 |
| `Enter` | 粘贴选中记录 |
| `Command + C` | 复制选中记录 |
| `Delete` | 删除选中记录 |

配置路径：

```text
Alfred Preferences -> Features -> Clipboard History
```

建议开启：

- 文本剪贴板历史。
- 图片剪贴板历史。
- 剪贴板合并。

## Snippets

Snippets 用来快速输入固定文本，例如命令、邮箱、地址、模板内容。

配置路径：

```text
Alfred Preferences -> Features -> Snippets
```

示例：

| 关键字 | 展开内容 |
| --- | --- |
| `;mail` | 常用邮箱地址 |
| `;date` | 当前日期模板 |
| `;sig` | 邮件签名 |

建议给 Snippet 统一加前缀，例如 `;`，避免和正常输入冲突。

## Workflow

Workflow 是 Alfred 的核心扩展能力，属于 Powerpack 功能。常见用途包括：

- 查询翻译。
- 搜索 GitHub 仓库。
- 控制终端命令。
- 打开项目目录。
- 连接 API。
- 自动化常见脚本。

常见 Workflow 入口：

1. 打开 `Alfred Preferences`。
2. 进入 `Workflows`。
3. 点击左下角 `+` 新建 Workflow。
4. 选择 Trigger、Input、Action、Output 组件。

简单示例：通过关键字打开项目目录。

1. 添加 `Keyword`，关键字设置为 `proj`。
2. 添加 `Open File` 或 `Run Script`。
3. 将项目目录作为打开目标。
4. 输入 `proj` 后按 `Enter`，即可打开对应目录。

## 系统命令

Alfred 可以直接执行 macOS 系统命令。

| 命令 | 说明 |
| --- | --- |
| `sleep` | 睡眠 |
| `lock` | 锁屏 |
| `restart` | 重启 |
| `shutdown` | 关机 |
| `logout` | 退出登录 |
| `emptytrash` | 清空废纸篓 |
| `eject` | 弹出磁盘 |

如果命令不可用，可以在以下位置检查是否开启：

```text
Alfred Preferences -> Features -> System
```

## 推荐设置

| 设置项 | 推荐值 | 说明 |
| --- | --- | --- |
| Alfred Hotkey | `Option + Space` | 避免和 Spotlight 冲突 |
| Where are you | 选择所在国家或地区 | 影响搜索结果和默认服务 |
| Fallback Searches | Google、DuckDuckGo、Wikipedia | 无本地结果时自动搜索 |
| Clipboard History | 开启 | 提升文本复用效率 |
| Snippets Auto Expansion | 开启 | 快速展开固定文本 |
| Terminal | 选择常用终端 | 例如 Terminal、iTerm2、Warp |

## 常见问题

### 搜不到应用

1. 打开 `Alfred Preferences` -> `Features` -> `Default Results`。
2. 确认 `Applications` 已勾选。
3. 点击 `Advanced`，检查搜索路径是否包含 `/Applications`。
4. 必要时点击 `Reload macOS Metadata`。

### 搜不到文件

1. 确认 Alfred 已获得 `Full Disk Access`。
2. 检查 `Features` -> `Default Results` 中的搜索范围。
3. 使用 `find 文件名` 或 `open 文件名` 进行文件搜索。
4. 重新构建 Spotlight 索引。

### 快捷键冲突

1. 打开 `System Settings` -> `Keyboard` -> `Keyboard Shortcuts`。
2. 检查 Spotlight、输入法、窗口管理工具是否占用了同样快捷键。
3. 在 Alfred `General` 中重新设置 Hotkey。

### Workflow 不执行

1. 确认 Workflow 脚本有执行权限。
2. 检查脚本解释器路径，例如 `/bin/zsh`、`/usr/bin/python3`。
3. 在 Workflow Debugger 中查看错误输出。
4. 确认 Alfred 已获得必要的系统权限。

## 使用建议

1. 先把 Alfred 当作应用启动器使用，熟悉 `Option + Space` -> 输入应用名 -> `Enter`。
2. 再逐步启用文件搜索、网页搜索、剪贴板历史和 Snippets。
3. 高频重复操作再做成 Workflow，不要一开始就堆太多插件。
4. 快捷键保持少而固定，避免和系统、IDE、输入法冲突。
