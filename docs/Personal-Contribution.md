# 个人贡献说明与实践总结

> 适用：**团队大作业 任务 3（微型项目实践开发，30%）**；同时可作为个人大作业的实践总结。
> 成员：`zhaoyangchneg-lab`（GitHub 账号；姓名、学号由提交人自行补充）
> 日期：2026-12-24

## 1. 我的任务范围

在团队大作业中，我承担的是 **任务 3：微型项目实践开发**。本仓库的微型项目 `resume_gen` 由我完成：需求沉淀、原型与设计、代码实现、版本管理、自动化测试、CI 与代码审查、交付说明。团队大作业的任务 1（工作流设计）、任务 2（工具链组合）、任务 4（团队反思报告）不属于这次个人提交的范围；本仓库中的 `docs/` 是围绕个人大作业与任务 3 的过程记录。

## 2. 在任务 3 中完成的具体工作

| 任务 3 要求 | 我的具体工作与证据 |
|---|---|
| 完整开发一个微型 Web 应用或 CLI 工具 | 选择并完成 Python 3.12 命令行工具 `resume_gen`（JSON → Markdown 简历）：`src/resume_gen/{loader,renderer,cli}.py`；可安装、可运行，README 有启动 / 测试 / 验收说明 |
| 需求沉淀：GitHub Issues 或 README 中结构化需求契约（含 Given-When-Then） | 用 FlowKit 完成情景问答 → 生成 2,238 字符需求契约 → 创建真实 **GitHub Issue #1** 并粘贴原文；补充 `docs/requirements.md` 与 `prompt_contract.md`（D1–D9 冻结决策）；契约含 7 条 GWT 验收标准 |
| 规范提交：≥5 次 Conventional Commits 小步提交 | 在 `feat/issue-1` 上完成 7 个规范提交：`chore:` 初始化、`feat:` ×3（校验 / 渲染 / 稳定排序）、`fix:` CLI 错误中止与不覆盖、`test:` 测试与文档、`ci:` Actions 工作流；详见 `git log --oneline main..feat/issue-1` 或 PR #2 的 Commits |
| 分支与合并：≥1 次特性分支 → PR → main；PR 描述含 AI 贡献比例 | 从 `main` 创建并推送 `feat/issue-1`；创建 **PR #2**，正文由 FlowKit 生成、人工核实更新，写入 `Closes #1`、实现、测试、人工验收清单、AI ≈ 75% / 人工 ≈ 25%；经审查后以 **Create a merge commit** 合并（`730eb56…`） |
| 自动化测试：AI 辅助编写 ≥3 个核心逻辑单元测试并在 GitHub Actions 跑通 | 共 8 个 pytest 用例（校验 2、渲染 4、CLI 2），覆盖全部 7 条验收标准；PR 上 CI run 51555447575 success（`8 passed in 0.04s`，Python 3.12.16）；main push run 51555704545 success |

## 3. 关键产出链接

- 仓库：https://github.com/zhaoyangchneg-lab/resume-gen
- 需求契约 Issue #1：https://github.com/zhaoyangchneg-lab/resume-gen/issues/1 （closed / completed）
- 重建后的 GitHub Actions 运行（success）：https://github.com/zhaoyangchneg-lab/resume-gen/actions/runs/51735410529
- 原 Pull Request #2 正文（离线原文）：`evidence/pr-body.md`
- 原代码审查（离线原文）：`evidence/code-review.md`
- 历史 CI 输出（离线原文）：`evidence/pytest-ci-pr.txt`、`evidence/pytest-local.txt`
- 代码与测试：`src/resume_gen/`、`tests/`、`examples/`、`.github/workflows/ci.yml`
- 说明文档：README、`prompt_contract.md`、`docs/requirements.md`、`docs/design.md`、`docs/workflow.md`、`docs/ai-collaboration.md`、`docs/testing.md`、`docs/Reflection.md`

> 原 PR #2/#3/#4、审查评论与旧 GitHub Actions 的在线页面已随仓库删除重建而失效，不再保留旧链接；对应原文以仓库内 `docs/evidence/` 的离线材料为准。

## 4. 工作量与贡献自评（仅任务 3 范围）

| 工作项 | 我的贡献 / 自评 |
|---|---|
| 选题与需求决策 | 100%：提出 Markdown 简历生成器想法、回答情景问题、补充空值 / 日期 / 覆盖 / 参数等明确要求 |
| 需求契约、原型反馈与开发指令的使用 | 由我在 FlowKit 中驱动生成、核对与冻结；AI（ECNU Max）起草，操作者确认 |
| 代码、测试与文档 | AI 助手按 FlowKit 开发指令生成初稿，我逐步审查 diff、核对测试断言、执行 7 个 Conventional Commits 并推送 |
| GitHub 流程 | 我创建 PR、审查并更新真实 CI 状态、合并并确认 Issue 关闭、同步 main 后回归 |
| 团队任务 3 内贡献比例 | 任务 3 所列的微型项目开发工作由本人完成（100%）；AI 辅助写码约占该工作的 75% 估算，见 PR 正文 |

## 5. 实践收获与不足

**收获**：第一次把“需求契约 → 原型 → 实现 → PR → CI → 合并关闭 Issue”完整跑通。最有价值的不是 AI 生成了多少代码，而是学会用它最擅长的部分（快速起草、穷举情景、整理文档），同时把决策、边界、质量门禁牢牢握在人手里。测试不是最后补的，而是从契约的 Given-When-Then 一路长出来的。

**不足与后续**：本机没有 Copilot 扩展，阶段「VS Code 本地实现」实际由当前 AI 助手执行同一份开发指令；原型阶段只保留了原型提示词，没有另建独立 `prototype.py`；审查提出的 `OSError` 文案与输出路径不可写测试留待后续改进。这些都在文档中如实披露，没有包装成“已完成”。

## 6. 对未来的基本判断

我判断，未来 AI 支持下的软件开发会让编码效率持续提升，但软件工程的核心会进一步转向清晰的需求契约、严谨的质量约束与可追溯的验证体系，工程师将以“问题定义者、架构设计者和结果责任人”的身份参与人机协同。
