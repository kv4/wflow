# wflow

**保证 AI 任务按指定顺序执行。**

[English](README.md) | [Русский](README.ru.md)

wflow 是 iFlow CLI 的封装器，通过 YAML 格式的声明式工作流文件自动化 AI 任务。它使用 iFlow SDK 与 AI 智能体交互，确保步骤按顺序执行并在它们之间传递上下文。

> 基于 [iFlow CLI](https://cli.iflow.cn/) SDK 构建

## 特性

- **保证执行顺序** — 步骤严格按顺序执行
- **上下文传递** — 前一步骤的结果可在后续步骤中使用
- **交互模式** — 便捷的工作流选择和参数输入
- **灵活配置** — 确认模式、超时、错误处理
- **完全访问 iFlow CLI 工具** — 工作流中可使用所有 AI 智能体工具
- **ACP 服务器自动检测** — 自动查找或启动 iFlow 服务器
- **流水线支持** — 为 CI/CD 集成提供退出码

---

## 目录

- [安装](#安装)
- [快速开始](#快速开始)
- [交互模式](#交互模式)
- [在任何项目中使用](#在任何项目中使用)
- [工作流格式](#工作流格式)
- [CLI 命令](#cli-命令)
- [环境变量](#环境变量)
- [工作流示例](#工作流示例)
- [iFlow CLI 工具](#iflow-cli-工具)
- [调试](#调试)

---

## 安装

### 系统要求

- Python 3.10+
- iFlow CLI（已安装并配置）

### 安装步骤

```bash
# 1. 克隆仓库
git clone <repository-url>
cd workflow-runner

# 2. 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate  # Linux/macOS
# 或
.venv\Scripts\activate     # Windows

# 3. 安装依赖
pip install -r requirements.txt
```

### 依赖项

```
iflow-cli-sdk>=0.1.0
pyyaml>=6.0
python-dotenv>=1.0.0
rich
```

---

## 快速开始

### 运行内置演示工作流

```bash
# 交互模式 - 选择工作流并输入参数
python wflow.py

# 或通过 CLI 传入参数
python wflow.py demo -i user_name=Test -i topic="My topic"
```

### 使用完整路径运行

```bash
python wflow.py workflows/code-review.yaml -i branch=feature/my-feature -i project_path=/var/www/project
```

### 跳过确认

```bash
python wflow.py demo -i user_name=Test -y
```

### 流水线模式（CI/CD）

```bash
# 检查 ACP 服务器是否运行
python wflow.py --check-acp

# 使用退出码运行（适用于 CI/CD）
python wflow.py demo -i user_name=Test --exit-code
# 退出码：0=成功，1=错误，2=ACP 未运行
```

---

## 交互模式

不带参数运行以进行交互式选择：

```
$ python wflow.py

============================================================
wflow - Workflow Runner
============================================================

Configuration:
  PROJECT_ROOT:   /var/www/my-project
  WORKFLOWS_DIR:  /var/www/my-project/.wflow/workflows
  PROMPTS_DIR:    /var/www/my-project/.wflow/prompts
  RUNNER_DIR:     /home/user/workflow-runner

============================================================
Available Workflows
============================================================

  [1] code-review — Code Review
      分析代码变更并创建建议...

  [2] demo
      Demo Workflow
      演示工作流的上下文传递...

选择工作流（编号或名称）：2

============================================================
Workflow Inputs
============================================================

  user_name: 你的名字
      Example: Konstantin
    > user_name: Konstantin

  topic: 探索的主题
      Example: Python async programming
    > topic: Python async programming

============================================================
Ready to Execute
============================================================

  Workflow: Demo Workflow
  Steps: 4

  Inputs:
    user_name: Konstantin
    topic: Python async programming

Proceed? [Y/n]: y
```

---

## 在任何项目中使用

### 项目结构

```
my-project/
├── .wflow/
│   ├── .env                    # 配置（可选）
│   ├── workflows/              # 你的工作流
│   │   ├── my-task.yaml
│   │   └── code-review.yaml
│   └── prompts/                # 你的提示词
│       └── conventions.md
└── src/
```

### 从项目运行

```bash
# 从项目根目录
python /path/to/wflow.py

# 或指定项目目录
python /path/to/wflow.py -C /var/www/my-project
```

### 设置别名

```bash
# ~/.bashrc 或 ~/.zshrc
alias wflow='/path/to/workflow-runner/.venv/bin/python /path/to/workflow-runner/wflow.py'

# 使用
cd /var/www/project
wflow
wflow demo -i user_name=Konstantin
```

---

## 工作流格式

### 基本结构

```yaml
# 元数据
name: "Workflow Name"
description: "简要描述"

# 全局设置
timeout: 600                    # 超时（秒）
approval_mode: DEFAULT          # 确认模式

# 环境变量
env:
  PROJECT_ROOT: /var/www/project

# 输入参数
inputs:
  param_name:
    description: "参数描述"
    required: true
    default: "value"
    example: "example"

# 步骤
steps:
  - name: step_name
    prompt: "包含 ${{ inputs.param_name }} 的提示词"
    depends_on: [ previous_step ]
```

### 工作流字段

| 字段            | 类型   | 必填 | 描述                               |
|-----------------|--------|------|------------------------------------|
| `name`          | string | 否   | 工作流名称                         |
| `description`   | string | 否   | 工作流列表中的描述                 |
| `timeout`       | number | 否   | 超时秒数（默认：600）              |
| `approval_mode` | string | 否   | 确认模式（默认：DEFAULT）          |
| `env`           | object | 否   | 全局变量                           |
| `inputs`        | object | 否   | 输入参数                           |
| `steps`         | array  | **是** | 步骤数组                         |

### 输入参数（inputs）

```yaml
inputs:
  component_name:
    description: "snake_case 格式的组件名称"
    required: true
    example: "hero_banner"

  module:
    description: "模块机器名"
    required: false
    default: "custom"
    example: "my_module"
```

| 字段          | 类型     | 描述                     |
|---------------|----------|--------------------------|
| `description` | string   | 参数描述                 |
| `required`    | boolean  | 是否必填（默认：true）   |
| `default`     | string   | 默认值                   |
| `example`     | string   | 示例提示                 |

### 步骤（steps）

```yaml
steps:
  - name: analyze
    description: "分析任务"
    prompt: |
      分析：${{ inputs.task }}
    output_format: json

  - name: implement
    description: "实现代码"
    prompt: |
      根据分析实现：
      ${{ steps.analyze }}
    depends_on:
      - analyze
    approval: auto
    interactive: false
    on_failure:
      retry: 2
      notify: true
```

| 字段            | 类型     | 描述                                        |
|-----------------|----------|---------------------------------------------|
| `name`          | string   | **必填**。步骤标识符                        |
| `description`   | string   | 步骤描述                                    |
| `prompt`        | string   | 提示词文本（prompt 或 prompt_file 二选一）  |
| `prompt_file`   | string   | 提示词文件路径                              |
| `depends_on`    | array    | 依赖列表                                    |
| `context`       | array    | 上下文变量                                  |
| `output_format` | string   | `text` 或 `json`                            |
| `interactive`   | boolean  | 步骤前请求确认                              |
| `approval`      | string   | 步骤确认模式                                |
| `on_failure`    | object   | 错误处理                                    |

### 提示词中的变量

```yaml
# 完整格式（推荐）
${{ inputs.param_name }}      # 输入参数
${{ env.VAR_NAME }}           # 环境变量
${{ steps.step_name }}        # 步骤执行结果
${{ steps.step_name.outputs.field }}  # JSON 结果中的字段

# 简短格式
${param_name}
${PROJECT_ROOT}
```

### 确认模式（approval_mode）

| 模式        | 描述                                     |
|-------------|------------------------------------------|
| `DEFAULT`   | 每个操作都请求确认（安全模式）           |
| `AUTO_EDIT` | 自动文件编辑                             |
| `YOLO`      | 完全自动模式（用于可信工作流）           |
| `PLAN`      | 只读，不做更改                           |

```yaml
# 全局模式
approval_mode: YOLO

steps:
  - name: safe_step
    # 继承全局模式

  - name: dangerous_step
    approval: ask      # 请求确认

  - name: code_gen
    approval: auto     # 自动编辑
```

### 错误处理

```yaml
steps:
  - name: validate
    prompt: "检查代码"
    on_failure:
      retry: 2       # 重试次数
      notify: true   # 错误时显示通知
```

---

## CLI 命令

```bash
# 交互模式（选择工作流并输入参数）
python wflow.py

# 按名称运行工作流
python wflow.py demo -i user_name=Test

# 使用完整路径运行
python wflow.py workflows/code-review.yaml -i branch=feature/my-feature

# 显示配置
python wflow.py --info

# 仅验证不执行
python wflow.py demo --dry-run

# 详细输出（显示提示词）
python wflow.py demo --verbose

# 调试模式（thinking、tools、subagents、planning）
python wflow.py demo --debug

# 跳过确认
python wflow.py demo -i user_name=Test -y

# 从其他目录运行
python wflow.py -C /path/to/project

# 检查 ACP 服务器状态
python wflow.py --check-acp

# 流水线模式（CI/CD 退出码）
python wflow.py demo -i user_name=Test --exit-code
```

### CLI 参数

| 参数                    | 描述                                   |
|-------------------------|----------------------------------------|
| `workflow`              | 工作流 YAML 文件路径或名称             |
| `-i, --input KEY=VALUE` | 输入参数（可多次使用）                 |
| `-v, --verbose`         | 详细输出（显示提示词）                 |
| `-d, --debug`           | 调试模式（thinking、tools、subagents） |
| `--dry-run`             | 仅验证不执行                           |
| `--info`                | 显示配置                               |
| `-C, --directory`       | 项目工作目录                           |
| `-y, --yes`             | 跳过确认                               |
| `--check-acp`           | 检查 ACP 服务器是否运行                |
| `--exit-code`           | 仅输出退出码（用于 CI/CD）             |

### 退出码（用于 CI/CD）

| 码 | 描述                |
|----|---------------------|
| 0  | 成功                |
| 1  | 工作流错误          |
| 2  | ACP 服务器未运行    |

---

## 环境变量

| 变量                  | 描述                    | 默认值            |
|-----------------------|-------------------------|-------------------|
| `WFLOW_PROJECT_ROOT`  | 项目根目录              | `cwd`             |
| `WFLOW_WORKFLOWS_DIR` | 工作流目录              | `.wflow/workflows`|
| `WFLOW_PROMPTS_DIR`   | 提示词目录              | `.wflow/prompts`  |
| `WFLOW_ACP_HOST`      | ACP 服务器主机          | `localhost`       |
| `WFLOW_ACP_PORT`      | ACP 服务器端口          | `8090`            |
| `WFLOW_ACP_AUTO_START`| 未运行时自动启动 iFlow  | `true`            |

### .env 文件

在项目中创建 `.env` 文件进行配置：

```bash
# .wflow/.env
WFLOW_PROJECT_ROOT=/var/www/my-project
WFLOW_WORKFLOWS_DIR=.wflow/workflows
WFLOW_PROMPTS_DIR=.wflow/prompts
WFLOW_ACP_HOST=localhost
WFLOW_ACP_PORT=8090
WFLOW_ACP_AUTO_START=true
```

项目中的 `.env` 文件优先于 runner 目录中的 `.env` 文件。

---

## 工作流示例

### 最小工作流

```yaml
name: "Simple Task"
description: "简单单步工作流"

inputs:
  task:
    description: "要执行的任务"

steps:
  - name: execute
    prompt: "执行：${{ inputs.task }}"
```

### 演示工作流（步骤链）

```yaml
name: "Demo Workflow"
description: "演示步骤间的上下文传递"

inputs:
  user_name:
    description: "你的名字"
    required: true
    example: "Konstantin"

  topic:
    description: "探索的主题"
    required: true
    example: "Python async programming"

timeout: 120
approval_mode: YOLO

steps:
  - name: greeting
    prompt: |
      你好！你的名字是 ${{ inputs.user_name }}。
      今天我们要探索：${{ inputs.topic }}
      用一句话回复。

  - name: analyze
    prompt: |
      主题：${{ inputs.topic }}
      上一个回答：${{ steps.greeting }}
      写出这个主题的 3 个关键方面。
    depends_on: [ greeting ]

  - name: summary
    prompt: |
      总结：
      主题：${{ inputs.topic }}
      方面：${{ steps.analyze }}
    depends_on: [ analyze ]
```

### 代码审查工作流

```yaml
name: "Code Review"
description: "分析代码变更"

inputs:
  project_path:
    description: "项目路径"
    required: true

  branch:
    description: "要分析的分支"
    required: true

timeout: 300
approval_mode: PLAN  # 只读

steps:
  - name: analyze_changes
    prompt: |
      分析项目 ${{ inputs.project_path }} 中的变更。
      分支：${{ inputs.branch }}
      获取 git diff 并确定变更类型。

  - name: security_check
    prompt: |
      检查安全问题：
      ${{ steps.analyze_changes }}
    depends_on: [ analyze_changes ]

  - name: quality_check
    prompt: |
      检查代码质量：
      ${{ steps.analyze_changes }}
    depends_on: [ analyze_changes ]

  - name: report
    prompt: |
      生成最终报告：
      安全：${{ steps.security_check }}
      质量：${{ steps.quality_check }}
    depends_on: [ security_check, quality_check ]
```

---

## iFlow CLI 工具

iFlow CLI AI 智能体可使用以下工具：

### 文件操作

| 工具                  | 描述                                    |
|-----------------------|----------------------------------------|
| `read_file`           | 读取文件（文本、PDF、DOCX、Excel、图片）|
| `write_file`          | 创建/覆盖文件                          |
| `replace`             | 精确文本替换                           |
| `glob`                | 按模式查找文件（`**/*.ts`）            |
| `search_file_content` | 搜索内容（正则）                       |
| `list_directory`      | 列出目录                               |
| `xml_escape`          | 转义 XML/HTML                          |

### 命令执行

| 工具                | 描述                |
|---------------------|---------------------|
| `run_shell_command` | 执行 shell 命令     |
| `ReadCommandOutput` | 读取后台命令输出    |

### 网络

| 工具        | 描述             |
|-------------|------------------|
| `web_search`| 网络搜索         |
| `web_fetch` | 获取并处理 URL   |

### AI 和智能体

| 工具        | 描述                  |
|-------------|----------------------|
| `task`      | 启动子智能体         |
| `image_read`| 分析图片（VL 模型）  |
| `Skill`     | 调用专业技能         |

### 管理

| 工具                | 描述                     |
|---------------------|--------------------------|
| `todo_write`        | 创建任务列表             |
| `todo_read`         | 读取任务列表             |
| `ask_user_question` | 向用户提问               |
| `save_memory`       | 保存到长期记忆           |

### 专用智能体

```yaml
task:
  subagent_type: "general-purpose"   # 通用任务
  subagent_type: "plan-agent"        # 规划
  subagent_type: "explore-agent"     # 代码库探索
  subagent_type: "frontend-tester"   # UI 测试
  subagent_type: "ai-engineer"       # LLM 应用
```

---

## 调试

### 显示配置

```bash
python wflow.py --info
```

### 工作流验证

```bash
python wflow.py workflow.yaml --dry-run
```

### 详细输出

```bash
# 显示提示词
python wflow.py workflow.yaml --verbose
```

### 调试模式

```bash
# 显示 thinking、tool calls、subagents、planning
python wflow.py workflow.yaml --debug
```

### ACP 服务器检查

```bash
# 检查服务器是否运行
python wflow.py --check-acp

# 检查并获取端口（用于脚本）
PORT=$(python wflow.py --check-acp --exit-code)
```

---

## 项目结构

```
workflow-runner/
├── wflow.py               # 主脚本
├── sdk_patches.py         # SDK 补丁
├── .env.example           # 配置示例
├── requirements.txt       # 依赖
├── README.md              # 文档（英文）
├── README.ru.md           # 文档（俄文）
├── README.zh.md           # 文档（中文）
├── workflows/             # 内置工作流
│   ├── demo.yaml          # 演示
│   ├── code-review.yaml   # 代码审查
│   └── workflow-generator.yaml
└── prompts/               # 提示词
    └── workflow-spec.md   # 工作流规范
```

---

## 许可证

MIT
