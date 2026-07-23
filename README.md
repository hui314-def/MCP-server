# MCP 工具集服务器

基于 [FastMCP](https://github.com/jlowin/fastmcp) 构建的 MCP (Model Context Protocol) 工具集合服务器，为 LLM 提供 **Python 代码执行**、**文件管理**、**系统信息监控**、**Tavily 网络搜索** 和 **键鼠自动化操作** 五类工具能力。

## 📁 项目结构

```text
.
├── mcp集合/
│   ├── python代码运行工具.py     # Python 代码执行 & Conda 环境管理
│   ├── 文件管理.py               # 文件 CRUD 操作
│   ├── 系统信息.py               # 系统硬件/网络信息查询
│   ├── tavily调用api.py          # Tavily 搜索/提取/爬取 API 封装
│   ├── 键鼠自动化操作.py          # 独立 MCP 服务器 — 桌面键鼠 GUI 自动化（PyAutoGUI）
│   └── .env                      # 环境变量配置（TAVILY_API_KEY）
├── requirements.txt
└── README.md
```

## 🚀 快速开始

### 环境要求

- Python ≥ 3.10
- Conda / Miniconda（可选，用于环境管理工具）

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

编辑 `mcp集合/.env`，填入你的 Tavily API Key：

```ini
TAVILY_API_KEY=your-api-key-here
```

> 🔑 免费获取 Tavily API Key：[https://tavily.com](https://tavily.com)

### 3. 启动服务器

```bash
python "MCP服务器搭建.py"
```

### 4. 配置到 Claude Code

在 Claude Code 中添加 MCP 服务器（示例，实际情况按需修改）：

```json
{
  "mcpServers": {
    "tools": {
      "command": "python",
      "args": ["./your/path/to/the/MCP-server.py"]
    }
  }
}
```

## 🧰 工具列表

### 一、Python 代码运行工具

| 工具名 | 功能 | 说明 |
| --- | --- | --- |
| `run_python_code` | 执行 Python 代码 | 传入代码字符串，返回执行结果 |
| `run_python_file` | 执行 Python 文件 | 传入文件路径，读取并执行 |
| `run_python_with_input` | 带输入的执行 | 执行代码的同时注入变量数据 |
| `setup_python_environment` | 安装 Python 包 | 批量 pip install |
| `list_installed_packages` | 列出已安装包 | 返回所有 `pkg_resources` 已知的包 |
| `get_python_version` | 获取 Python 版本 | 返回当前解释器版本 |
| `get_conda_environments` | 列出 Conda 环境 | 返回所有已创建的 conda 环境名称和路径 |
| `switch_conda_environment` | 切换 Conda 环境 | 修改环境变量切换到指定 conda 环境 |

### 二、文件管理工具

| 工具名 | 功能 |
| --- | --- |
| `get_file_info` | 获取文件/目录详细信息（大小、创建/修改时间、类型） |
| `create_file` | 创建文件并写入内容 |
| `read_file` | 读取文件内容 |
| `delete_file` | 删除文件或目录（支持递归删除） |
| `list_dir` | 列出目录内容 |

### 三、系统信息工具

| 工具名 | 功能 |
| --- | --- |
| `get_system_info` | 获取全面的系统信息，支持按类别查询 |

**支持的查询类别**：

| 类别 | 内容 |
| --- | --- |
| `os` | 操作系统、版本、Python 版本 |
| `cpu` | CPU 型号、架构、物理/逻辑核心数、使用率、频率、温度、每核使用率 |
| `memory` | 内存总量/可用/已用/空闲、交换分区信息（含可读格式） |
| `disks` | 所有磁盘分区信息（设备、挂载点、容量、使用率） |
| `gpu` | GPU 型号、驱动版本、显存（总量/使用/空闲/使用率）、GPU 利用率、温度 |
| `network` | 主机名、IP 地址、各网卡地址/状态/速率、流量统计 |
| `user` | 当前用户名、主机名、IP、系统启动时间 |

**调用示例**：

```python
# 查询全部信息
get_system_info()

# 只查询 CPU 和内存
get_system_info(info=["cpu", "memory"])

# 兼容单个字符串
get_system_info(info="gpu")
```

### 四、Tavily 网络搜索工具

| 工具名 | 功能 |
| --- | --- |
| `tavily_search` | 网络搜索，返回相关网页结果 |
| `tavily_extract` | 从指定 URL 提取清洗后的网页内容（Markdown/Text） |
| `tavily_crawl` | 从起始 URL 开始图遍历式爬取网站内容 |

**搜索深度选项**：

| 模式 | 说明 |
| --- | --- |
| `basic` | 基础搜索（1 积分） |
| `fast` | 快速搜索（1 积分） |
| `ultra-fast` | 极速搜索（1 积分） |
| `advanced` | 高级搜索（2 积分），结果更深入 |

**爬取工具支持**：

- 路径/域名过滤（正则表达式）
- 自定义爬取深度（1-5）和广度（1-500）
- 自然语言指令导航
- 外部链接控制

### 五、键鼠自动化操作工具

> 🖥️ 独立 MCP 服务器（`mcp-ui-automation`），基于 [PyAutoGUI](https://github.com/asweigart/pyautogui) 实现桌面 GUI 自动化。

| 工具名 | 功能 | 说明 |
| --- | --- | --- |
| `auto_keyboard_input` | 键盘输入 | 传入按键列表，支持普通按键和组合键（如 `['ctrl+c', 'enter']`） |
| `auto_key_press` | 单键按压 | 按下指定按键，支持连续多次按压 |
| `auto_hotkey` | 组合键 | 多键同时按下，如 `['win', 'shift', 's']` |
| `auto_text_type` | 文本输入 | 逐字符模拟键盘输入一段文本 |
| `auto_mouse_click` | 鼠标点击 | 支持指定坐标/当前位置、左/右/中键、连击 |
| `auto_mouse_move` | 鼠标移动 | 移动鼠标到指定坐标，支持过渡动画时长 |
| `auto_mouse_scroll` | 滚轮滚动 | 正数向上滚、负数向下滚，支持指定位置 |
| `auto_mouse_drag` | 鼠标拖拽 | 从起点拖到终点，支持自定义按住键和耗时 |
| `auto_mouse_position` | 获取鼠标位置 | 返回当前鼠标的 (x, y) 坐标 |
| `auto_screenshot` | 屏幕截图 | 全屏或区域截图，保存为 PNG |
| `auto_get_screen_size` | 获取屏幕分辨率 | 返回屏幕宽高（像素） |
| `auto_wait` | 延时等待 | 在操作之间插入等待时间 |

**安全特性**：

- `FAILSAFE = True`：将鼠标快速移到屏幕 **左上角** 可紧急中断任何操作
- 所有函数返回 `{"success": bool, "message": str}` 统一格式，含完整异常捕获

**调用示例**：

```python
# 截图查看屏幕内容
auto_screenshot()

# 移动鼠标到 (500, 300) 然后点击
auto_mouse_move(x=500, y=300)
auto_mouse_click(button='left')

# 输入文本
auto_text_type("Hello World!")

# 复制粘贴快捷键
auto_hotkey(keys=['ctrl', 'c'])
auto_hotkey(keys=['ctrl', 'v'])

# 获取当前鼠标位置
auto_mouse_position()  # => {"position": {"x": 800, "y": 600}}
```

**配置到 Claude Code**：

```json
{
  "mcpServers": {
    "ui-automation": {
      "command": "python",
      "args": ["mcp集合/键鼠自动化操作.py"]
    }
  }
}
```

## 🔧 技术架构

- **框架**：[FastMCP](https://github.com/jlowin/fastmcp) — Python MCP 服务器框架
- **服务器模式**：`FileSystemProvider` — 自动扫描 `mcp集合/` 目录下的 `@tool` 装饰函数；键鼠自动化为独立 `FastMCP("mcp-ui-automation")` 服务器
- **搜索引擎**：[Tavily](https://tavily.com) — 专为 LLM 优化的搜索 API
- **系统监控**：[psutil](https://github.com/giampaolo/psutil) — 跨平台系统信息库
- **GUI 自动化**：[PyAutoGUI](https://github.com/asweigart/pyautogui) — 跨平台键鼠模拟库

## ⚠️ 安全注意事项

1. **API Key 保护**：确保`.env` 文件中的 `TAVILY_API_KEY` 不泄露。
2. **代码执行风险**：`run_python_code` 等工具有任意代码执行能力，请仅在受信任的环境中使用。
3. **文件操作边界**：文件管理工具可读写任意路径，建议限制 MCP 服务器的运行权限。

## 📄 License

MIT

## 😎 开发者的话

代码会随着我的需求不断开发和完善，如果有什么实用的功能设想欢迎联系我
