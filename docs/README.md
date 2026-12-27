# 课程作业过程文档索引

本仓库的交付范围：**团队大作业「任务 3 · 微型项目实践开发（30%）」** 与 **个人大作业「AI 时代的软件开发工作流构建与实践」（100%）**。

微型项目：`resume_gen` v0.1.0 —— 把 JSON 个人资料转换为 Markdown 简历的 Python 3.12 命令行工具。
公开仓库：https://github.com/zhaoyangchneg-lab/resume-gen

> **2026-12-27 新增**：本地 Web 界面 `python -m resume_gen.web`（内置标准库 HTTP 服务 + 浏览器编辑/实时预览），启动说明见根 [README.md](../README.md)「网页界面」；测试增至 12 个（新增 `tests/test_web.py` 4 个）。

> **历史记录说明（2026-12-25）**：仓库曾删除后重建，原 PR #2/#3/#4、审查与旧 CI 的 GitHub 网页记录已无法恢复，也不再保留旧链接；对应原文以 `evidence/` 中的离线材料为准。当前可用的线上入口见第 5 节。

## 1. 文档导航

| 文档 | 内容 | 适用考核点 |
|---|---|---|
| [workflow.md](workflow.md) | 个性化软件开发工作流：流程图、每阶段输入/操作/输出/验收条件、人工与 AI 分工、工具链 / 插件清单 / 环境配置、自动化程度 | 个人大作业 任务一（工作流设计 15 + 工具链自动化 15 + 软件工程规范与质量约束 10） |
| [requirements.md](requirements.md) | 需求规格说明书：背景、范围、用户场景、功能需求 FR-01–FR-12、数据结构、非功能需求、冻结决策 D1–D9、7 条 Given-When-Then 验收标准与测试追踪 | 个人大作业 任务一 / 任务二；团队任务 3「需求沉淀」 |
| [design.md](design.md) | 软件设计说明书：设计目标、架构图、数据流、模块职责、接口签名、渲染规则、CLI 设计、原型（CLI 交互与三组样例）、取舍与风险 | 个人大作业 任务一「软件设计」 |
| [coding-standards.md](coding-standards.md) | 编码规范、模块边界与错误处理约定、测试与 Git 规范、AI 参与方式、由谁审核、已落地的质量约束与尚未自动化的部分 | 个人大作业 任务一「编码实现」「软件工程规范与质量约束机制」 |
| [ai-collaboration.md](ai-collaboration.md) | AI 协作规范摘要、FlowKit / ECNU Max 的关键任务提示词、真实交互时间线、人工审核纠正实例、AI 贡献估算、记录索引 | 个人大作业提交要求「AI 协作规范、关键提示词和交互记录」「AI 应用效果」 |
| [testing.md](testing.md) | 测试策略、环境、8 个自动化用例清单与断言、本地输出、7 项人工验收实测、GitHub Actions 两次真实运行记录、代码审查 / 缺陷 / 处理结果、验收结论 | 个人大作业 任务一「软件测试」「质量保障」、任务二「软件测试与质量保障」；团队任务 3「自动化测试」 |
| [Reflection.md](Reflection.md) | 项目实践总结与个人反思：提效分析、翻车（AI 幻觉）记录与纠正、角色认知、对未来的基本判断（文末） | 个人大作业「项目实践总结与个人反思」「AI 应用效果及个人反思」；AI 反思 10 分 |
| [Personal-Contribution.md](Personal-Contribution.md) | 个人贡献说明与实践总结（在团队大作业中承担任务 3）；工作量自评、不足与后续 | 个人大作业「小组合作时每位同学须独立提交个人贡献说明及实践总结」；团队任务 3 |
| `evidence/` | 原始过程证据：FlowKit 最终导出、开发指令全文、最终 PR 正文、代码审查、GitHub API 最终状态、pytest 输出 | 过程性文件完整性、可追溯 |
| `assets/` | 架构图 `architecture.png`、FlowKit 工作流图 `flowkit-workflow.png`、FlowKit 五阶段完成截图 `flowkit-complete.jpg` | 图片链接 |

入口文档：[README.md](../README.md)　·　全局 AI 协作规范与冻结契约：[prompt_contract.md](../prompt_contract.md)

## 2. 个人大作业提交要求对照

| 提交要求 | 对应文件 / 证据 |
|---|---|
| 工作流程图及各阶段说明，工具链、插件清单和环境配置说明 | [workflow.md](workflow.md)（含 FlowKit `/map` 工作流图、Mermaid、阶段表、工具链表、环境命令）；`assets/flowkit-workflow.png` |
| 需求规格说明书及验收标准 | [requirements.md](requirements.md)；GitHub Issue #1；[prompt_contract.md](../prompt_contract.md)；7 条 Given-When-Then |
| 软件设计文档和架构图 | [design.md](design.md)（接口签名、模块职责、渲染规则、原型）；`assets/architecture.png` |
| AI 协作规范、关键提示词和交互记录 | [prompt_contract.md](../prompt_contract.md)；[ai-collaboration.md](ai-collaboration.md)（任务提示词、时间线、审核实例）；`evidence/flowkit-final.json`、`evidence/dev-instruction.md` |
| 项目实践总结与个人反思 | [Reflection.md](Reflection.md)；[Personal-Contribution.md](Personal-Contribution.md)（含个人贡献说明） |
| Git 提交、分支与 PR 记录，代码审查意见及处理结果 | 7 个 Conventional Commits（`feat/issue-1`）+ merge commit `730eb56…`；原 PR #2 正文与审查原文见 `evidence/pr-body.md`、`evidence/code-review.md`（网页记录已失效，离线保留）；摘要见 [testing.md](testing.md) 第 6 节 |
| 测试用例、测试报告和 CI 运行记录 | `tests/` 8 个 pytest 用例；[testing.md](testing.md)；`evidence/pytest-local.txt`、`evidence/pytest-ci-pr.txt`、`evidence/github-final-state.json`；历史功能 runs 51555447575（PR）/ 51555704545（main）的离线日志随包保留；重建后新 run 51735410529 success |
| 可运行的软件或可访问的部署地址 | 公开仓库 `main` 分支的 `src/resume_gen/`（README 有启动命令）；纯 CLI 软件无需在线部署，按 README 本地运行即可 |
| 安装、部署及使用说明 | [README.md](../README.md) 的「快速开始」「测试」「人工验收」 |
| 小组合作任务：每人独立提交个人贡献说明及实践总结 | [Personal-Contribution.md](Personal-Contribution.md)；[Reflection.md](Reflection.md) |
| 在每个作业总结文档最后写一句基本判断 | [Reflection.md](Reflection.md) 末尾；[Personal-Contribution.md](Personal-Contribution.md) 末尾 |

## 3. 团队大作业 任务 3 对照

| 任务 3 要求 | 达成情况 | 证据 |
|---|---|---|
| 完整开发一个微型 Web 应用或 CLI 工具 | ✅ CLI 工具 `resume_gen` 已合并到 `main`，可运行 | `src/resume_gen/`、`examples/`、README；PR #2 merged |
| 需求沉淀：GitHub Issues 或 README 结构化需求契约（含 Given-When-Then） | ✅ Issue #1 正文即需求契约，含 7 条 GWT；README 与 `docs/requirements.md` 同步说明 | https://github.com/zhaoyangchneg-lab/resume-gen/issues/1 ；[requirements.md](requirements.md) |
| 规范提交：至少 5 次符合 Conventional Commits 的小步提交 | ✅ `feat/issue-1` 上 **7 个**：`chore` / `feat`×3 / `fix` / `test` / `ci` | `git log --oneline main..feat/issue-1`；PR #2 Commits；[workflow.md](workflow.md) |
| 分支与合并：特性分支 → PR → main，PR 描述说明 AI 贡献比例 | ✅ `feat/issue-1` → PR #2 → `main`（merge commit `730eb56fd6807365bc4451678636af3332abc014`）；PR 正文写入 AI ≈ 75% / 人工 ≈ 25% | 原 PR #2 正文（离线原文）：[evidence/pr-body.md](evidence/pr-body.md)；审查：[evidence/code-review.md](evidence/code-review.md) |
| 自动化测试：AI 辅助编写至少 3 个核心逻辑单元测试，并在 GitHub Actions 跑通 | ✅ 8 个 pytest 用例（核心逻辑 6 个 + CLI 2 个）；历史 PR run 51555447575 success（`8 passed in 0.04s`）；历史 main run 51555704545 success；重建后 main run [51735410529](https://github.com/zhaoyangchneg-lab/resume-gen/actions/runs/51735410529) success | `tests/`、`.github/workflows/ci.yml`、[testing.md](testing.md)；`evidence/pytest-ci-pr.txt`、`evidence/github-final-state.json` |

## 4. 原始证据文件

| 文件 | 说明 |
|---|---|
| [evidence/flowkit-final.json](evidence/flowkit-final.json) | FlowKit 最终导出（32,536 字节）：`stage=4`（第 5/5 阶段），`done0`–`done4` 全为 `true`，`repo=zhaoyangchneg-lab/resume-gen`，`issue=1`；含 idea、questions、answer、contract（2,238 字符）、feedback（303）、prototype（563）、dev（9,068）、local（755）、diff（1,494）、pr（2,774，已同步最终版）、links（1,093） |
| [evidence/dev-instruction.md](evidence/dev-instruction.md) | ECNU Max 生成的完整开发指令（含 D1–D9、模块接口、8 个测试要求、6 个步骤及建议提交信息） |
| [evidence/pr-body.md](evidence/pr-body.md) | PR #2 最终正文（已填充真实 CI、合并、审查、Issue 关闭后的勾选） |
| [evidence/code-review.md](evidence/code-review.md) | 代码审查正文（通过，无阻塞；2 条非阻塞建议记入后续） |
| [evidence/github-final-state.json](evidence/github-final-state.json) | GitHub API 最终状态快照：repo、PR #2、Issue #1、两次 workflow runs、review、changed files |
| [evidence/pytest-local.txt](evidence/pytest-local.txt) | 本地 pytest 实际输出（实现阶段 8 passed in 0.03s；main 回归 8 passed in 0.04s） |
| [evidence/pytest-ci-pr.txt](evidence/pytest-ci-pr.txt) | GitHub Actions PR run 中 `Run python -m pytest -q` 步骤的实际输出（8 passed in 0.04s） |
| `assets/architecture.png` | 自绘架构与数据流图（1800×1160），由 `flowkit-trial/tools/make_architecture.py` 生成 |
| `assets/flowkit-workflow.png` | FlowKit 页面 `/map` 导出的工作流原图（2588×5044，2026-12-24） |
| `assets/flowkit-complete.jpg` | FlowKit 五阶段全部 ✓、已记录合并的页面截图 |

## 5. 关键链接一览

- 仓库：https://github.com/zhaoyangchneg-lab/resume-gen
- Issue #1（需求契约，已恢复并保持关闭）：https://github.com/zhaoyangchneg-lab/resume-gen/issues/1
- GitHub Actions（重建后新运行，success）：https://github.com/zhaoyangchneg-lab/resume-gen/actions/runs/51735410529
- GitHub Actions 列表：https://github.com/zhaoyangchneg-lab/resume-gen/actions
- Merge commit（历史）：`730eb56fd6807365bc4451678636af3332abc014`
- 原 PR #2 正文、审查、历史 CI 日志（原网页记录已失效，仅离线保留）：[evidence/pr-body.md](evidence/pr-body.md)、[evidence/code-review.md](evidence/code-review.md)、[evidence/pytest-ci-pr.txt](evidence/pytest-ci-pr.txt)、[evidence/pytest-local.txt](evidence/pytest-local.txt)

## 6. 如实披露的边界

- 本机未安装 GitHub Copilot 扩展：FlowKit 生成的开发指令由当前 AI 助手（DeepSeek Harness）执行；操作者审查差异、核对测试并完成提交与合并。PR 已披露 AI 约 75% / 人工约 25% 的估算。
- FlowKit 阶段 2 实际产生了「原型提示词」（563 字符），未另行落成独立 `prototype.py` / `prototype.html`；CLI 原型与三组样例见 [design.md](design.md) 第 5 节。
- FlowKit 阶段 5 的「失败日志 / 修改意见」字段留空：本次 CI 一次通过、审查无阻塞意见，未触发「分析并生成修复指令」。
- 新增本 `docs/` 文档的提交位于功能实现 PR #2 合并之后；功能代码与 PR #2/CI 运行记录保持不变。
