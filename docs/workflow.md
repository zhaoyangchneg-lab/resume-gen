# 工作流设计：AI 时代的个性化软件开发工作流

> 对应：**个人大作业 任务一（40%）**；本文档同时说明团队大作业任务 3 所使用的工作流。
> 项目：Markdown 简历生成器 `resume_gen`（v0.1.0）　｜　日期：2026-12-24

## 1. 设计思路

本工作流围绕五条原则搭建：

1. **先契约、后开发**：先把模糊想法收敛成可验证的需求契约（Prompt as Contract、数据结构、正常 / 缺失 / 边界验收标准），再写代码。
2. **AI 起草，人把关**：AI 负责生成需求分析、契约初稿、原型提示词、开发指令、PR 文案与缺陷分析；每个阶段的产出都要由人（操作者）核对后才能进入下一步。
3. **小步提交、分支隔离**：所有实现都在特性分支 `feat/issue-1` 上完成，用 7 个 Conventional Commits 记录小步演进，再通过 Pull Request 合入受保护的主线 `main`。
4. **自动化验证 + 证据留痕**：pytest 用例与 GitHub Actions 自动运行；FlowKit 导出、Issue、PR、审查记录、CI 日志都可复查。
5. **出错可回退**：契约有缺口就回到需求阶段；实现与测试不符合契约就回到本地实现阶段；CI 失败就在同一分支修复并重新触发流水线。

工具上选用课程提供的 **FlowKit 开发工作台**（http://10.24.68.82:8790/）作为流程载体：它在浏览器中保存项目资料，能把当前阶段资料发送给 **ECNU Max** 生成下一阶段的文本产物；GitHub 负责需求、协作与流水线；本机负责实现与测试。

## 2. 工作流程图

FlowKit 内置工作流程图（2026-12-24 访问 `/map` 导出，原图为 2588 × 5044）：

![FlowKit 工作流程图](assets/flowkit-workflow.png)

为便于阅读，下面用 Mermaid 给出本项目的实际执行路径与人 / AI 分工：

```mermaid
flowchart TB
    S0["阶段 0 · 项目设置<br/>项目名：Markdown 简历生成器<br/>仓库：zhaoyangchneg-lab/resume-gen"]
    S1["阶段 1 · 需求分析与契约化<br/>AI：分析想法 / 提 3 个情景问题 / 起草需求契约<br/>人：回答确认、核对、将契约写入 GitHub Issue #1"]
    S2["阶段 2 · 原型与设计<br/>AI：按契约与反馈生成原型提示词<br/>人：填写设计偏好与试用反馈、确认设计"]
    S3["阶段 3 · VS Code 本地实现<br/>AI：生成开发指令、按指令编写代码与测试初稿<br/>人：审查 diff、核对断言、Conventional Commits 提交"]
    S4["阶段 4 · Git 与 GitHub 协作<br/>AI：按实际 diff 生成 PR 正文<br/>人：推送分支、核对正文、创建 PR #2"]
    S5["阶段 5 · 测试与质量保障<br/>自动：GitHub Actions 跑 pytest<br/>人：审查、确认 CI 通过、Create a merge commit"]
    D["交付<br/>main 上可运行的 Python 3.12 包<br/>README + prompt_contract.md + docs/"]
    R1["回到需求：契约缺口 / 业务规则变化"]
    R2["回到本地实现：实现偏差 / CI 失败 / 审查意见"]

    S0 --> S1 --> S2 --> S3 --> S4 --> S5 --> D
    S2 -. "反馈不满足预期：调整布局或交互后重新生成" .-> S2
    S3 -. "发现契约缺口" .-> R1 --> S1
    S5 -. "失败或需要修改：同一分支修复、复测并推送" .-> R2 --> S3
```

## 3. 各阶段的输入、操作、输出与验收条件

### 阶段 0 · 项目设置

| 项目 | 内容 |
|---|---|
| 输入 | 选题：把 JSON 个人资料转成 Markdown 简历的 CLI；GitHub 账号 `zhaoyangchneg-lab` |
| 操作 | 在 GitHub 创建公开仓库并初始化 README（默认分支 `main`）；在 FlowKit 项目设置中填写项目名与仓库 `zhaoyangchneg-lab/resume-gen` |
| 输出 | 公开仓库、`main` 分支、FlowKit 项目记录（`name`、`repo` 字段） |
| 验收 | 仓库可公开访问；默认分支为 `main`；FlowKit 中能生成仓库克隆地址与 PR 链接 |
| AI / 人 | 人选题、建仓库并确认范围；本阶段不调用 AI |

### 阶段 1 · 需求分析与契约化（需求管理）

| 项目 | 内容 |
|---|---|
| 输入 | 一句话想法：“读取 JSON 个人资料，生成 Markdown 简历；空栏目隐藏；经历倒序；输出 `.md`；命令行运行” |
| 操作（AI） | ① 分析想法，列出已明确要求，并用 3 个具体情景提问（每题给出两种结果与推荐默认值）；② 依据人的回答起草可直接粘贴进 GitHub Issue 的需求契约（目标、范围、Prompt as Contract、输入 Schema、正常/缺失/边界 Given-When-Then、样例、未决事项） |
| 操作（人） | 逐题回答并补充要求：空值判定、`YYYY-MM` 严格日期、默认覆盖 `resume.md`、支持 `--input/--output`、三类经历稳定倒序；核对契约后写入 **GitHub Issue #1** |
| 输出 | FlowKit：`questions`、`answer`、`contract`（2,238 字符）；GitHub Issue #1：需求契约 |
| 验收 | 范围（In / Out）明确；输入输出 Schema 与样例齐全；正常 / 缺失 / 边界三类 GWT 验收标准可测试；未决事项列出；人工确认后进入下一阶段 |
| AI / 人 | AI 生成初稿，人是需求决策者与最终确认人；有歧义时回到情景问题重新确认 |

> Issue #1：https://github.com/zhaoyangchneg-lab/resume-gen/issues/1

### 阶段 2 · 原型与设计

| 项目 | 内容 |
|---|---|
| 输入 | 冻结前需求契约 + 人的设计偏好 / 试用反馈（3 组虚构样例、错误信息要指出具体条目、写前中止、不覆盖 `resume.md`） |
| 操作（AI） | 按契约与反馈生成给 VS Code Copilot 的**原型提示词**：单文件 `prototype.py`（仅标准库）+ 静态 `prototype.html`；三组样例覆盖正常、缺失、边界；HTML 展示三种试用效果 |
| 操作（人） | 填写反馈；核对原型是否覆盖契约；确认设计后进入本地实现 |
| 输出 | FlowKit：`feedback`（303 字符）、`prototype`（563 字符）；软件设计文档与架构图见 [design.md](design.md) |
| 验收 | 原型范围与契约一致（不实现 Out 范围）；覆盖完整 / 缺失 / 报错三种试用路径；人能读懂并确认 |
| AI / 人 | AI 出方案与提示词；人决定设计取舍（日期严格要求、覆盖策略、错误提示位置） |

> 本次实际生成的是**原型提示词**（完整的原型交互与 CLI 样例见 [design.md](design.md) 第 5 节）；没有把原型提示词另行落成独立的 `prototype.py` 文件，这是试跑中的实际范围，不影响后续阶段对冻结契约的实现。

### 阶段 3 · VS Code 本地实现（编码实现）

| 项目 | 内容 |
|---|---|
| 输入 | 冻结契约 + 原型提示词 + 反馈 + FlowKit 生成的约 9k 字开发指令 |
| 操作（AI） | 按指令实现：`loader.py`（读取、校验、错误收集）、`renderer.py`（过滤、稳定倒序、Markdown 渲染）、`cli.py` / `__main__.py`（argparse、退出码、写文件）；编写 8 个 pytest 用例、3 个虚构样例、`README.md`、`prompt_contract.md` 与 CI 配置。编码规范见 [coding-standards.md](coding-standards.md) |
| 操作（人） | 在特性分支 `feat/issue-1` 上逐小步审查 diff；核对测试断言是否真的覆盖契约；按建议信息执行 Conventional Commits 提交；本地运行 `pytest -q` 与样例核对 |
| 输出 | 7 个 Conventional Commits（从 `chore:` 到 `ci:`）；19 个文件，+1033 / −1；本地 `8 passed`；FlowKit `local` 字段记录实测结果 |
| 验收 | `pytest -q` 全绿；至少 3 个核心逻辑测试；本地样例满足 7 条验收标准；不实现 Out 范围；字面契约 D1–D9 与代码一致 |
| AI / 人 | AI 主要执行编码与测试初稿；人是审核者、提交者与结果确认者（开发指令明确要求 AI 不自行 commit / push） |

### 阶段 4 · Git 与 GitHub 协作（版本管理）

| 项目 | 内容 |
|---|---|
| 输入 | 干净的 `feat/issue-1` 分支、7 个提交、实际 diff 统计与本地验证记录 |
| 操作（AI） | 读取实际改动、人工验证及贡献估算，生成可粘贴的 Markdown PR 正文（含 `Closes #1`、实现、测试、人工验收清单、AI 工作及贡献比例） |
| 操作（人） | 运行 `git status` / `git log --oneline main..HEAD` / `git diff --stat main...HEAD`；推送分支；核对正文后创建 base=`main`、compare=`feat/issue-1` 的 PR #2；提交代码审查记录 |
| 输出 | PR #2：https://github.com/zhaoyangchneg-lab/resume-gen/pull/2 ；PR 正文最终版见 [evidence/pr-body.md](evidence/pr-body.md)；审查记录见 [evidence/code-review.md](evidence/code-review.md) |
| 验收 | ≥5 个有意义的 Conventional Commits；一次从特性分支经 PR 合入 `main`；PR 描述说明 AI 贡献比例（估算 AI ≈ 75%、人工 ≈ 25%）；审查意见有处理结果 |
| AI / 人 | AI 起草 PR 文案；人核实事实（未知处标“待填”，CI 通过后才改为已完成的勾选）并控制合并 |

### 阶段 5 · 测试与质量保障

| 项目 | 内容 |
|---|---|
| 输入 | PR #2 最新提交 `d867315`、GitHub Actions 工作流结果、PR 审查意见 |
| 操作（自动） | 在 `pull_request`（目标 `main`）与 `push`（`main`）时自动运行 `.github/workflows/ci.yml`：checkout → setup-python 3.12 → `pip install -r requirements.txt pytest` → `python -m pytest -q` |
| 操作（人） | 查看 PR → Checks；核对绿色运行与日志；确认审查通过；选择 **Create a merge commit** 合并 PR；确认 Issue #1 自动关闭；同步本地 `main` 后回归测试 |
| 输出 | PR CI：run #51555447575 success（`8 passed in 0.04s`）；合并后 main CI：run #51555704545 success；合并提交 `730eb56fd6807365bc4451678636af3332abc014`；Issue #1 closed / completed |
| 验收 | 最新 CI 通过（非跳过的真实通过记录）；人工审查完成；按 merge commit 合并；Issue 已关闭；本地 `main` 回归 `8 passed in 0.04s` |
| AI / 人 | CI 自动执行测试；如失败，FlowKit 可据日志生成修复指令（本次未出现失败）；最终合并由人决定 |

### 阶段 6 · 软件交付与复盘

| 项目 | 内容 |
|---|---|
| 输入 | 合并后的 `main`、CI 与审查记录、FlowKit 导出记录 |
| 操作 | 在仓库根目录按 [README](../README.md) 完成安装、启动、测试与人工验收；补齐过程性文档；导出最终 FlowKit 项目记录；开展个人反思 |
| 输出 | 可运行软件 + 安装/部署/使用说明 + 过程性文件（本文档、[requirements.md](requirements.md)、[design.md](design.md)、[ai-collaboration.md](ai-collaboration.md)、[testing.md](testing.md)、[Reflection.md](Reflection.md)、[Personal-Contribution.md](Personal-Contribution.md)） |
| 验收 | 新用户能照 README 运行并看到预期输出；所有过程文件与最终软件在同一公开仓库；文档可追溯至 Issue / PR / CI / 提交 |

## 4. 工具链、插件（自动化入口）与环境配置

### 4.1 工具链清单

| 环节 | 工具 / 版本 | 用途与衔接 |
|---|---|---|
| 流程载体与 AI 生成 | FlowKit 开发工作台（课程提供） → ECNU Max | 浏览器中完成 5 个阶段的引导；`分析需求`、`生成需求契约`、`生成原型提示词`、`生成开发指令`、`生成 PR 正文`、`分析并生成修复指令` 六个 AI 入口；每阶段的“人工确认”checkbox 是进入下一阶段的门栓 |
| 需求与任务管理 | GitHub Issues | Issue #1 保存已确认的需求契约；合并 PR 后自动关闭，形成需求 → 实现 → 验收的闭环 |
| 代码托管与协作 | GitHub（public 仓库） | README 初始化 `main`；特性分支 + PR #2；代码审查记录；合并记录 |
| 版本管理 | Git 2.56.1.windows.2（Git for Windows）+ Git Credential Manager 3.1.0 | 小步提交、分支、diff 检查、推送；GCM 通过 GitHub Device Flow 授权，凭据由系统凭据管理器保存 |
| 本地实现环境 | Windows + Python 3.12.14 | 运行时仅用标准库；项目虚拟环境位于 `resume-gen/.venv` |
| 本地编辑器 | VS Code 1.151.1（已安装，路径 `D:\Microsoft VS Code`） | 该阶段在工作流中命名为「VS Code 本地实现」；本次受环境限制未在 VS Code 窗口内调用 Copilot Agent，实际编码与终端命令由当前 AI 助手（DeepSeek Harness）完成，见下方“偏差说明” |
| AI 编程助手（实际） | DeepSeek Harness | 读取 FlowKit 开发指令，按小步实现 `src/`、`tests/`、文档，并运行测试；不负责需求决策与最终合并 |
| 测试框架 | pytest 9.2.0（本地与 CI 相同） | 单元测试 + CLI 行为测试，共 8 个用例 |
| 持续集成 | GitHub Actions（`ubuntu-latest`，Python 3.12.16） | `.github/workflows/ci.yml` 在 PR 更新与 main push 时自动运行测试 |
| 记录导出 | FlowKit 本地存储 + 「导出项目记录」 | 最终记录：[evidence/flowkit-final.json](evidence/flowkit-final.json)（包含两轮生成的需求分析、契约、原型提示词、开发指令、PR 正文、最终链接） |

### 4.2 插件 / 扩展

| 类别 | 实际情况 |
|---|---|
| FlowKit 自动化入口 | 不依赖浏览器插件；页面内置按钮调用 `/ai`（ECNU Max），数据保存在当前浏览器 `localStorage` |
| GitHub 自动化 | 仓库内置 Actions，无第三方 Marketplace Action（只使用官方 `actions/checkout@v4`、`actions/setup-python@v5`） |
| VS Code 扩展 | 本机 `.vscode/extensions` 中已安装 Python / Pylance / debugpy 等，但**没有 GitHub Copilot 扩展**；本次没有依赖 VS Code 扩展执行自动化 |
| Git hook / 机器人 | 未配置。质量门禁由 PR + GitHub Actions + 人工审查承担 |
| 外部依赖 | 运行时零第三方依赖（`[project] dependencies = []`）；`requirements.txt` 只有 `pytest>=8.0` 开发依赖 |

### 4.3 环境配置与复现

```powershell
# 1) Python 3.12 虚拟环境（已在 resume-gen\.venv 中创建）
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2) 安装开发 / 测试依赖
python -m pip install -r requirements.txt
# 可选：使 src 布局无需 PYTHONPATH 即可导入
python -m pip install -e .

# 3) 运行与测试
python -m resume_gen --input examples/profile_full.json --output resume.md
python -m pytest -q
```

Git 配置（仓库级，不随仓库分发）：

```text
user.name  = zhaoyangchneg-lab
user.email = 373078028+zhaoyangchneg-lab@users.noreply.github.com
http.curloptResolve = github.com:443:140.82.112.3   # 本机 DNS 选择异常时的网络排障设置，不属于项目交付物
core.autocrlf = false                               # 配合 .gitattributes 保持 LF
```

环境相关的两点如实说明：

- 本机 `py` 启动器指向 Python 3.14 / 3.10 / 3.8，因此创建 `.venv` 时使用的是 Python 3.12.14 的解释器路径；README 中写的是通用的 `python -m venv .venv`。
- 本机 `.venv` 的 `ensurepip` 受环境影响曾失败，`pytest 9.2.0` 是通过同一 Python 3.12 解释器的 `pip --target .venv\Lib\site-packages` 安装进去的；CI 的干净环境安装路径（`pip install -r requirements.txt pytest`）已实际跑通，说明常规环境可复现。

### 4.4 自动化程度与人工决策点

| 环节 | 自动执行 | 人工决策 / 门槛 |
|---|---|---|
| 需求 | AI 自动分析并生成情景问题与契约草稿 | 逐题回答、补充边界；核对范围与验收标准；checkbox 确认并写入 Issue |
| 原型 | AI 自动生成原型提示词 | 给反馈、确认设计；业务规则变化时回到需求阶段 |
| 实现 | AI 按指令生成代码 / 测试初稿 | 每步审查 diff、核对断言、自行 commit / push（指令第 0 节明确禁止 AI 自行提交） |
| 协作 | GitHub 自动维护提交 / PR 页面与合并状态 | 人核对 PR 正文、提交审查、决定合并方式 |
| 测试 | GitHub Actions 在 PR / main push 时自动装依赖并跑 `pytest -q` | 人查看 Checks、确认绿色运行、按 Create a merge commit 合并、确认 Issue 关闭 |
| 缺陷 | FlowKit 可根据失败日志自动生成最小修复指令（本次未触发） | 人决定修复范围；修复必须在同一分支复测并重新触发 CI，不允许删测试绕过 |

> **偏差说明**：FlowKit 的阶段 3 原本假设由 VS Code + Copilot Agent 执行开发指令；本机没有 Copilot 扩展，实际使用当前 AI 助手（DeepSeek Harness）按同一份开发指令完成编码与测试，并由操作者逐步审查、提交。PR 中的贡献比例是据此估算的“AI ≈ 75% / 人工 ≈ 25%”。其余工作流阶段、提交、PR、CI、合并与关闭 Issue 均为真实执行。

## 5. 一次完整的真实闭环（摘要）

```text
想法（16:41 前）
  → FlowKit 分析需求（3 个情景问题）
  → 回答 + 生成需求契约（2,238 字）
  → GitHub Issue #1（真实 Issue）
  → 原型提示词 + 设计反馈
  → 生成开发指令（9,068 字）+ 本地实现 + 8 个 pytest 用例
  → 7 个 Conventional Commits 推送到 feat/issue-1
  → FlowKit 生成 PR 正文 + 人工核实更新 → PR #2
  → GitHub Actions（PR）8 passed in 0.04s / success
  → 审查记录（COMMENTED，通过无阻塞）
  → Create a merge commit（730eb56…）→ Issue #1 自动关闭
  → main push CI success → 本地同步 main 回归 8 passed in 0.04s
  → FlowKit 五个阶段全部 ✓，导出 flowkit-final.json
```

完整时间线与原始记录：

- [evidence/flowkit-final.json](evidence/flowkit-final.json)
- [evidence/dev-instruction.md](evidence/dev-instruction.md)
- [evidence/pr-body.md](evidence/pr-body.md)
- [evidence/code-review.md](evidence/code-review.md)
- [evidence/github-final-state.json](evidence/github-final-state.json)
- 截图：`assets/flowkit-complete.jpg`（FlowKit 五阶段完成）
