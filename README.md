# resume-gen

Markdown 简历生成器：读取一份 JSON 个人资料，输出排版整洁的 Markdown 简历。

本项目是软件工程课程大作业的微型实践项目，按 FlowKit 的五阶段工作流（需求契约 → 原型 → 本地实现 → GitHub 协作 → 测试与质量保障）完成。评分重点不在业务复杂度，而在于需求契约、规范提交、PR、自动化测试与 CI 的真实落地。

交付范围：**团队大作业 任务 3（微型项目实践开发）** 与 **个人大作业（AI 时代的软件开发工作流构建与实践）**。全部过程文档见 [docs/README.md](docs/README.md)。

## 功能

- 输入单个 JSON 文件，输出 UTF-8、LF 行尾的纯 Markdown 简历。
- 空栏目（`null`、空串、纯空白、空数组、空对象）整节隐藏，不输出「暂无」。
- 教育、工作经历、项目分别按 `start` 从新到旧**稳定**排序；同月开始时间保持输入顺序。
- `start` 与 `end` 只接受 `YYYY-MM`（`end` 额外允许 `至今`）；非法时给出具体字段路径并以退出码 2 中止。
- 校验全部通过后才渲染并写文件：任何输入错误都不会创建或覆盖输出文件。
- 默认输出到当前目录 `resume.md`，已存在则静默覆盖；支持 `--output` 指定路径。
- **本地 Web 界面（2026-12-27 新增）**：在浏览器中填写资料、增删经历、实时预览排版与 Markdown 源码、复制/下载 `resume.md`、导入/导出 JSON；数据仅在本机处理。

## 工作流与工具链

| 阶段 | 工具 | 产物 / 记录 |
|---|---|---|
| 需求分析与契约化 | FlowKit（ECNU Max）+ GitHub Issues | [Issue #1](https://github.com/zhaoyangchneg-lab/resume-gen/issues/1) 中的需求契约、Given-When-Then 验收标准；本仓库 `prompt_contract.md` 的冻结决策 D1–D9 |
| 原型与设计 | FlowKit 生成原型提示词 | 原型提示词与确认反馈保存在 FlowKit 导出记录 |
| 本地实现 | Python 3.12 + Git（FlowKit 阶段名「VS Code 本地实现」） | `src/resume_gen/` 下的 `cli.py`、`loader.py`、`renderer.py`；本机无 Copilot 扩展，开发指令由当前 AI 助手执行，详见 [docs/workflow.md](docs/workflow.md) 的偏差说明 |
| 版本管理与协作 | Git + GitHub | 特性分支 `feat/issue-1`，Conventional Commits，Pull Request 合并到 `main` |
| 测试与质量保障 | pytest + GitHub Actions | `tests/` 下 12 个用例（8 个 CLI 核心用例 + 4 个 Web API 用例）；`.github/workflows/ci.yml` 在 PR/push 到 `main` 时运行 `python -m pytest -q` |
| AI 协作 | FlowKit / ECNU Max（生成契约、原型提示词、开发指令、PR 文案）+ DeepSeek Harness（按指令编码） | `prompt_contract.md`：AI 的职责、边界、审核点与冻结决策；交互记录见 [docs/ai-collaboration.md](docs/ai-collaboration.md) |

> 实现的运行时只依赖 Python 3.12 标准库；`pytest>=8.0` 只是开发/测试依赖。

## 课程作业文档与图示

| 文档 | 内容 |
|---|---|
| [docs/README.md](docs/README.md) | 课程作业文档索引、团队任务 3 验收对照、个人大作业提交要求对照、证据索引 |
| [docs/workflow.md](docs/workflow.md) | 个性化工作流：流程图、阶段输入/操作/输出/验收、工具链 / 插件 / 环境配置、自动化与人工决策点 |
| [docs/requirements.md](docs/requirements.md) | 需求规格说明书（FR / NFR、数据结构、D1–D9、7 条 Given-When-Then 验收标准） |
| [docs/design.md](docs/design.md) | 软件设计说明书：架构、模块职责、接口、渲染规则、原型与设计取舍 |
| [docs/coding-standards.md](docs/coding-standards.md) | 编码规范、错误处理约定、测试 / Git 规范、AI 参与方式与代码审核责任 |
| [docs/ai-collaboration.md](docs/ai-collaboration.md) | AI 协作规范、关键提示词、实际交互时间线、人工审核与纠正 |
| [docs/testing.md](docs/testing.md) | 8 个测试用例与断言、人工验收实测、GitHub Actions 记录、代码审查与缺陷处理 |
| [docs/Reflection.md](docs/Reflection.md) | 项目实践总结与个人反思（提效分析、AI 幻觉纠正、角色认知、对未来的基本判断） |
| [docs/Personal-Contribution.md](docs/Personal-Contribution.md) | 团队任务 3 的个人贡献说明与实践总结 |
| [prompt_contract.md](prompt_contract.md) | 全局 AI 协作规范与冻结的需求契约 D1–D9 |
| 线上可访问 | [Issue #1](https://github.com/zhaoyangchneg-lab/resume-gen/issues/1) · [GitHub Actions](https://github.com/zhaoyangchneg-lab/resume-gen/actions) · [重建后的 CI 运行](https://github.com/zhaoyangchneg-lab/resume-gen/actions/runs/51735410529) | 需求契约、当前 CI 运行状态（success） |
| 离线过程证据 | [PR 正文](docs/evidence/pr-body.md) · [审查记录](docs/evidence/code-review.md) · [CI pytest 输出](docs/evidence/pytest-ci-pr.txt) · [GitHub 快照](docs/evidence/github-final-state.json) | 原 PR #2、代码审查与历史 CI 运行（原网页记录已失效，保留离线原文） |

**架构与数据流**

![resume_gen 架构与数据流](docs/assets/architecture.png)

**FlowKit 工作流程图**（原图较长；缩放显示如下，原始尺寸见 [docs/assets/flowkit-workflow.png](docs/assets/flowkit-workflow.png)，各阶段说明见 [docs/workflow.md](docs/workflow.md)）：

<img src="docs/assets/flowkit-workflow.png" width="560" alt="FlowKit 工作流程图">

**FlowKit 五阶段全部完成截图**

![FlowKit 五阶段完成](docs/assets/flowkit-complete.jpg)

## 目录结构

```text
.
├── pyproject.toml              # 项目元数据、setuptools 与 pytest 配置
├── requirements.txt            # pytest>=8.0（仅开发依赖）
├── README.md                   # 本文件：简介、工具链、运行/测试/人工验收说明
├── prompt_contract.md          # 全局 AI 协作规范与冻结的需求契约
├── .gitattributes              # 强制 LF 行尾
├── .github/workflows/ci.yml    # GitHub Actions：PR/push 时运行 pytest
├── docs/                       # 课程作业过程文档（索引：docs/README.md）
│   ├── README.md               # 文档索引与考核点对照
│   ├── workflow.md             # 工作流设计与工具链 / 环境
│   ├── requirements.md         # 需求规格说明书与验收标准
│   ├── design.md               # 软件设计说明书（架构 / 接口 / 原型）
│   ├── coding-standards.md     # 编码规范、AI 参与方式与代码审核约定
│   ├── ai-collaboration.md     # AI 协作规范、提示词与交互记录
│   ├── testing.md              # 测试用例、报告、CI 与审查 / 缺陷记录
│   ├── Reflection.md           # 项目实践总结与个人反思
│   ├── Personal-Contribution.md # 个人贡献说明
│   ├── assets/                 # architecture.png / flowkit-workflow.png / flowkit-complete.jpg
│   └── evidence/               # FlowKit 最终导出、开发指令、PR 正文、审查、pytest 输出等原始证据
├── examples/
│   ├── profile_full.json       # 完整虚构样例（正常）
│   ├── profile_minimal.json    # 仅姓名+邮箱、空经历（缺失）
│   └── profile_invalid_date.json # experience[1].start 非法（边界）
├── src/resume_gen/
│   ├── __init__.py             # __version__ = "0.1.0"
│   ├── __main__.py             # python -m resume_gen 入口
│   ├── cli.py                  # argparse、退出码、写文件
│   ├── loader.py               # 读取 + 校验（收集所有错误）
│   ├── renderer.py             # 排序 + 渲染 Markdown
│   ├── web.py                  # 本地 Web 服务：静态资源 + /api/render（标准库 http.server）
│   └── web_assets/             # index.html / style.css / app.js / favicon.svg / sample_profile.json
└── tests/
    ├── conftest.py             # 读取仓库内虚构样例的夹具
    ├── test_loader.py          # 日期路径、非法月份/截止日期
    ├── test_renderer.py        # 栏目顺序、隐藏空节、邮箱行、稳定排序
    ├── test_cli.py             # 错误不覆盖、默认输出静默覆盖
    └── test_web.py             # Web API：合法/非法资料、HTTP 静态资源与端到端渲染
```

## 快速开始

要求：Python **3.12** 或更高版本、Git。以下命令均在仓库根目录执行。

```bash
# 1. 创建并激活虚拟环境
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Windows cmd:        .venv\Scripts\activate.bat
# Git Bash / Linux:   source .venv/bin/activate

# 2. 安装开发/测试依赖
python -m pip install -r requirements.txt

# 3. 让 src 布局可被导入（可选；不安装时见下方 PYTHONPATH 方式）
python -m pip install -e .

# 4. 运行：完整样例 → resume.md
python -m resume_gen --input examples/profile_full.json --output resume.md
```

不执行 `pip install -e .` 时，用 `PYTHONPATH` 指向 `src` 即可：

```bash
# Git Bash / Linux / macOS
PYTHONPATH=src python -m resume_gen --input examples/profile_full.json --output resume.md
```

```powershell
# Windows PowerShell
$env:PYTHONPATH = "src"
python -m resume_gen --input examples/profile_full.json --output resume.md
```

命令行只有两个参数：

| 参数 | 必填 | 默认值 | 说明 |
|---|---|---|---|
| `--input` | 是 | — | 输入 JSON 个人资料路径 |
| `--output` | 否 | `resume.md`（当前目录） | 输出 Markdown 路径；存在则直接覆盖，不询问、不备份 |

## 网页界面（本地 Web UI）

2026-12-27 新增。网页与 CLI 共用同一套 `validate_profile()` / `render()`，所以实时预览、空栏目隐藏、稳定倒序与错误提示都和命令行一致。

在仓库根目录启动（已按上方「快速开始」准备好虚拟环境；若没有 `pip install -e .`，先设置 `$env:PYTHONPATH = "src"`）：

```powershell
.\.venv\Scripts\python.exe -m resume_gen.web
# 浏览器打开 http://127.0.0.1:8765/
```

可选参数：

| 参数 | 默认值 | 说明 |
|---|---|---|
| `--port` | `8765` | 监听端口；端口被占用时换一个，例如 `--port 8766` |
| `--host` | `127.0.0.1` | 默认只监听本机；填 `0.0.0.0` 才会对局域网开放（请确认信任网络中的其他设备） |
| `--open` | 关闭 | 启动后在默认浏览器中自动打开界面 |

界面支持：基本信息表单；教育 / 工作 / 项目经历的动态增删；经历亮点的多行输入；实时排版预览与「Markdown 源码」切换；复制 Markdown、下载 `resume.md`；导入 / 导出 JSON；草稿自动保存在当前浏览器；日期或类型错误时逐条显示后端校验消息。运行时目录不写入任何资料，API 只接收并返回文本。

## 测试

```bash
python -m pytest -q
```

本机（Python 3.12.14 + pytest 9.2.0，2026-12-27，含新增 Web 测试）实际运行结果：

```text
............                                                             [100%]
12 passed
```

原 8 个 CLI 核心用例与契约验收标准的对应关系：

| 用例 | 验收点 |
|---|---|
| `test_renderer.py::test_full_profile_section_order` | 1 完整资料栏目顺序 |
| `test_renderer.py::test_stable_desc_sort` | 2 按 `start` 稳定倒序 |
| `test_renderer.py::test_hide_empty_sections` | 3 隐藏空栏目、不出现「暂无」 |
| `test_renderer.py::test_contact_single_email` | 4 仅有邮箱时顶部信息行 |
| `test_loader.py::test_invalid_start_report_path` | 5 非法日期报出精确路径 |
| `test_loader.py::test_invalid_month_13` | 6 非法月份/截止日期报错、`至今` 合法 |
| `test_cli.py::test_cli_error_does_not_overwrite` | 5/7 非法输入退出码 2 且不覆盖已有输出 |
| `test_cli.py::test_cli_default_output_overwrites_silently` | 7 默认 `resume.md` 静默覆盖 |

新增 Web 界面用例（`tests/test_web.py`）：

| 用例 | 验证点 |
|---|---|
| `test_web_render_valid_profile` | `render_payload` 对完整资料返回与 `render()` 完全一致的 Markdown、字节数、行数；空资料返回空字符串和 0 字节 |
| `test_web_render_reports_validation_errors` | 非法日期返回 HTTP 400 风格结果，errors 含 `experience[1].start` 与 `YYYY-MM` |
| `test_web_render_rejects_malformed_payload` | `None` / 列表 / 缺 `profile` / 非对象 profile 等畸形请求返回 400 与错误信息 |
| `test_web_http_end_to_end` | 启动临时 HTTP 服务：首页与静态资源 200；合法 POST `/api/render` 返回 Markdown；非法 POST 返回 HTTP 400 与校验错误 |

## 人工验收（逐条对应契约 7 项）

以下命令使用 Bash 风格路径 `/tmp`（Git Bash、Linux、macOS）；Windows PowerShell 可换成 `.tmp\acceptance\` 等目录。假定当前目录是仓库根目录，并且已激活虚拟环境；若未 `pip install -e .`，每条命令前加 `PYTHONPATH=src`。

### 验收 1：完整资料，栏目顺序

```bash
python -m resume_gen --input examples/profile_full.json --output /tmp/out1.md
cat /tmp/out1.md
```

期望：退出码 0；依次出现 `# 张伟`、信息行、`## 摘要`、`## 教育`、`## 工作经历`、`## 项目`。

### 验收 2：稳定倒序

```bash
python -m resume_gen --input examples/profile_full.json --output /tmp/out2.md
grep -n '^### ' /tmp/out2.md
```

期望工作经历标题顺序：`云帆数据（2021-03）` → `星河科技（2020-01）` → `晨光软件（2020-01）`；两条 `2020-01` 保持输入顺序。

### 验收 3、4：隐藏空节 + 仅邮箱联系方式行

```bash
python -m resume_gen --input examples/profile_minimal.json --output /tmp/out3.md
cat /tmp/out3.md
grep -c '暂无' /tmp/out3.md && echo "不应出现暂无" || echo "OK"
```

期望输出仅两行：`# 李娜` 与 `lina@example.com`；没有 `## 摘要`、`## 教育`、`## 工作经历`、`## 项目`，也不含「暂无」。

### 验收 5、6：非法日期路径与月份，不覆盖已有文件

```bash
printf 'KEEP' > /tmp/keep.md
python -m resume_gen --input examples/profile_invalid_date.json --output /tmp/keep.md ; echo "exit=$?"
cat /tmp/keep.md        # 必须仍为 KEEP，且不是 KEEPKEEP
```

期望：`exit=2`；stderr 含 `resume_gen: 输入错误: experience[1].start = "2023年3月"，期望格式 YYYY-MM`；输出文件仍为 `KEEP`。

月份越界的检查（`2023-13`）与 `end` 为 `2023-06-01` 的检查可用任意 JSON 编辑器把样例中的日期改掉，或直接看 `tests/test_loader.py::test_invalid_month_13`。

### 验收 7：默认输出直接覆盖

```bash
cd /tmp && echo 'OLD' > resume.md && PYTHONPATH=$OLDPWD/src python -m resume_gen --input $OLDPWD/examples/profile_full.json ; echo "exit=$?" && head -1 resume.md
```

期望：`exit=0`，`resume.md` 第一行为 `# 张伟`（原 `OLD` 被静默覆盖，没有任何交互提示）。

## 关键设计说明

- **错误收集**：`validate_profile` 不遇错即停，而是尽量收集全部错误后一次性抛出；`ValidationError.errors` 中每条都是可直接打印到 stderr 的完整消息。
- **空值判定**：统一由 `is_blank()` 实现；完全为空的数组条目被整条忽略，**非空条目**才要求合法 `start`。
- **写前校验**：`cli.main` 只有在 `load_profile → validate_profile → render` 全部完成后才打开输出文件，因此非法输入不会创建或破坏已有输出。
- **AI 贡献与审核**：需求契约、原型提示词与开发指令由 FlowKit 的 ECNU Max 生成；编码由 AI 助手按指令实现，每一步的改动由人（操作者）查看 `git diff`、核对测试断言并提交。`prompt_contract.md` 中的冻结决策是对 AI 生成内容的约束与校正。

## 已知边界与范围变更

原 2026-12-24 需求契约的 Out 范围为：PDF/HTML 导出、自定义样式模板、头像、多语言、Web 界面。
**2026-12-27 应用户要求新增 `python -m resume_gen.web` 本地 Web 界面**（同一份校验 / 渲染逻辑之上的图形编辑器，逐项编辑简历资料，**不是**在线托管服务或账户系统）；原 CLI 的功能契约 D1–D9 保持不变。PDF/HTML 下载、自定义样式模板、头像、多语言仍不在范围内。
