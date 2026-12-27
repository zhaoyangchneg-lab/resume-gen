# AI 协作规范、关键提示词与交互记录

> 对应：**个人大作业 提交要求**「AI 协作规范、关键提示词和交互记录」「AI 应用效果及个人反思」。
> 制度性规范与冻结契约见 [prompt_contract.md](../prompt_contract.md)；本文记录实际怎么用 AI、用了哪些提示词、得到了什么、人怎么审核。

## 1. AI 协作规范（摘要）

| 维度 | 约定 |
|---|---|
| AI 的角色 | 需求分析初稿、契约 / 原型提示词 / 开发指令 / PR 文案 / 失败分析文本的起草者；按已确认契约编写代码与测试初稿 |
| 人的角色 | 需求方与最终决策者：选题、回答问题、设定边界、核对样例与验收标准；代码审核者、提交者、合并批准者 |
| 先契约后编码 | 任何代码不得先于冻结的需求契约（Issue #1）和 `prompt_contract.md` 的 D1–D9；生成内容与契约冲突时以契约为准 |
| AI 不直接做 Git 操作 | FlowKit 生成的开发指令明确要求 AI「不得执行 `git add` / `git commit` / `git push`」，只给出建议消息；提交由操作者审核后执行 |
| 不虚构结果 | 未运行的命令不得声称通过；PR 中未知项先标“待填”，实际 CI 通过后才用真实链接与结果更新 |
| 人必须逐阶段确认 | FlowKit 每个阶段有“人工确认”checkbox；需求契约还要保存到真实 GitHub Issue 才能进入下一阶段 |
| 边界与安全 | 不把密钥、令牌、隐私资料写入提示词或仓库；本项目的生成资料只包含虚构简历样例和公开的工程信息 |
| 可追溯 | 关键 AI 输出保存在 FlowKit 导出记录或 `docs/evidence/`，与 GitHub 上的 Issue / PR / CI 记录可互相核对 |

## 2. FlowKit / ECNU Max 的关键任务提示词

FlowKit 的每个「生成」按钮都会把下表的任务提示词与当前项目的相关资料（JSON）一起 POST 到 `/ai`（ECNU Max）。下面是本次实际页面版本的任务提示词（按页面脚本转录，资料上下文按阶段注入）：

| 阶段 / 动作 | 任务提示词（系统给 ECNU Max 的指令） | 注入的项目资料 |
|---|---|---|
| 1 · 分析需求 | 分析想法，列出已明确要求，用三个具体情景提问，每题给出两种结果和推荐默认值，面向非专业用户，限350字 | 项目名、目标（想法） |
| 1 · 生成需求契约 | 根据用户确认写可直接粘贴到 GitHub Issue 的 Markdown 需求契约。包括目标、范围、Prompt as Contract、输入输出 JSON Schema、正常/缺失/边界的 Given-When-Then 验收标准和样例。列出未决事项。技术栈 Python 3.12 + pytest，限900字。 | 目标、questions、answer、项目名 |
| 2 · 生成原型提示词 | 只输出给 VS Code Copilot 的原型提示词，按契约和反馈要求生成独立可运行的 prototype.html 或 prototype.py，虚构数据，包含三个试用场景和启动说明。限450字。 | project 名、契约、feedback |
| 3 · 生成开发指令 | 只输出交给 VS Code Copilot Agent 的详细开发指令。按确认的原型和契约实现 Python 3.12 项目，包含 src、requirements.txt、tests、prompt_contract.md、README 和至少3个 pytest 核心测试，逐步实现，每步停下供人检查并在源代码管理中提交，安排至少5个有意义的 Conventional Commits，给出对应消息。不得自行提交推送。包含启动、测试和人工验收命令。若有失败日志则优先修复。 | 契约、prototype、feedback、fix（如有）、项目名 |
| 4 · 生成 PR 正文 | 根据用户提供的实际改动与验证记录生成可粘贴的 Markdown PR 正文，包含 Closes #编号、实现、测试、人工验收、AI工作及贡献比例。未知标待填，禁止假设已通过。 | Issue 编号、diff 字段（实际提交/改动/验证/贡献估算）、local 字段 |
| 5 · 分析并生成修复指令 | 根据日志解释失败原因，给出在 GitHub 或 VS Code 的具体排查顺序及可复制到 Copilot 的最小修复指令和复测命令。不得通过删除测试解决。 | 契约、log（错误日志或审查意见） |

> 以上是 FlowKit 给 ECNU Max 的**任务提示词**；阶段 3 生成出来的约 9k 字详细开发指令全文见 [evidence/dev-instruction.md](evidence/dev-instruction.md)。阶段 1 的 questions / answer / contract、阶段 2 的 feedback / prototype、阶段 4 的 diff / pr、最终 links 的全文都在 [evidence/flowkit-final.json](evidence/flowkit-final.json)。

## 3. 实际交互记录

### 3.1 项目与工具

- 项目名：Markdown 简历生成器（FlowKit 内部项目名）；包名 `resume_gen` v0.1.0
- FlowKit：http://10.24.68.82:8790/ （课程提供的开发工作台；状态保存在当前浏览器 `localStorage`）
- AI 生成模型入口：FlowKit 页面标注的 **ECNU Max**
- 实际编码 AI 助手：DeepSeek Harness（无 Copilot 扩展；见 `workflow.md` 偏差说明）
- 日期：2026-12-24（约 16:28—17:31，Asia/Shanghai）

### 3.2 时间线（实际步骤）

| 时间（约） | 阶段 | 人的输入 / 动作 | AI 输出（实测） |
|---|---|---|---|
| 16:28—16:41 | 0 设置 + 1 需求 | 项目名「Markdown 简历生成器」；想法：读取 JSON → 隐藏空栏目 → 经历倒序 → 导出 `.md` → 命令行运行 | ①「分析需求」约 60 秒后返回 3 个情景问题（空栏目显示与否、日期写法、同名文件覆盖）；② 人对三题选择推荐默认值并补充 4 条明确要求；③「生成需求契约」约 40—50 秒后返回 2,238 字符契约 |
| 16:41 | 1 需求 | 把契约原文粘贴为 GitHub Issue #1（真实编号 #1） | — |
| 16:42—16:47 | 2 原型 | 填写设计偏好 / 反馈（303 字符）：单文件 `prototype.py` + `prototype.html`、三组虚构样例、具体错误路径、写前中止 | 期间 FlowKit 服务一度不可达，页面提示 `Failed to fetch`；等待恢复后重试，「生成原型提示词」返回 563 字符（约 16:53 已保存） |
| 16:53—16:58 | 3 实现 | 点击「生成开发指令」；绑定真实仓库 `zhaoyangchneg-lab/resume-gen`（会重置阶段勾选，按流程重新确认） | 约 9,068 字符开发指令，含 D1–D9 冻结决策、模块接口、8 个指定测试、6 个实施步骤与建议提交信息 |
| 16:58—17:24 | 3 实现 | 依次完成 6 步并逐项审查：本地 `pytest -q` → `8 passed`；手工验收正常 / 缺失 / 越界 / 不覆盖 / 默认覆盖；提交 7 个 Conventional Commits（含 CI）并推送 `feat/issue-1` | 代码、测试、README、CI 配置均由 AI 助手按指令生成初稿；操作者核对 diff 与断言后提交 |
| 17:24—17:26 | 4 协作 | 填入 `diff`（实际改动、验证、贡献估算 1,446 字符），点击「生成 PR 正文」 | 约 16 秒后返回 1,989 字符 PR 正文，未知 CI 状态标为“待填”；人工去掉围栏、补标题创建 PR #2 |
| 17:26—17:27 | 5 测试 | 核对 PR #2；查看 PR Checks | GitHub Actions `Python tests`（run 51555447575）自动运行：Python 3.12.16，`8 passed in 0.04s`，success |
| 17:27—17:28 | 5 测试 | 依据真实结果更新 PR 正文中的 CI 勾选；提交代码审查记录（无阻塞，2 条建议记后续） | 审查 review id `6494114773`（COMMENTED）；原网页记录已失效，离线原文见 [evidence/code-review.md](evidence/code-review.md) |
| 17:28 | 5 合并 | 确认最新 CI 通过 + 审查完成 → `Create a merge commit` | merged=True，merge commit `730eb56…`；Issue #1 自动关闭（closed / completed） |
| 17:28—17:30 | 5 验证 | 同步本地 `main` 回归 `8 passed in 0.04s`；填 FlowKit `links` 字段：PR、两次 CI、审查、合并、Issue 关闭、最终验收 | main push CI run 51555704545 success；FlowKit 五个阶段全部 ✓；导出 `flowkit-final.json`（32,536 字节） |
| 17:30—17:31 | 4/5 校验 | 回填最终 PR 正文与 `diff` 中的真实结果（去掉“待执行”措辞），重新确认阶段 4/5 并再导出 | 最终导出记录中 `done0…done4 = true`、`stage = 4`（5/5） |

### 3.3 关键提示词实例

**（1）人的原始想法（仍保留 FlowKit `idea` 字段）：**

> 我想做一个 Markdown 简历生成器：读取一份 JSON 格式的个人资料，自动生成排版整洁的 Markdown 简历。没有填写的栏目自动隐藏；经历按时间倒序排列；可以导出为 .md 文件。希望直接在命令行运行，方便以后更新简历。

**（2）人对 3 个情景问题的回答（保留在 `answer` 字段）：**

- 三题均选推荐默认值：空栏目隐藏；日期严格 `YYYY-MM`；默认直接覆盖 `resume.md`；
- 补充要求：空值包含 `null`/空串/空数组/纯空白；联系方式只输出有值项；错误必须指出具体条目（如 `experience[1].start`）与期望格式并写前中止；支持 `--input` / `--output`；三类经历按 `start` 倒序且同月稳定。

**（3）人对原型阶段的反馈（保留在 `feedback` 字段）**：要求单文件 `prototype.py`（仅 Python 3.12 标准库）+ `prototype.html`，三组虚构样例；非法日期在写文件前中止、不覆盖 `resume.md`。该反馈使原型提示词和后续开发指令都写入了“写前校验”的强约束。

**（4）AI 生成的开发指令**：见 [evidence/dev-instruction.md](evidence/dev-instruction.md)（全文 9,068 字符）。其第 3 节冻结的 D1–D9 被抄录到 `prompt_contract.md` 作为契约；第 5 节列出 8 个指定测试；第 6 节给出 6 个步骤的 Conventional Commits。任务提示词要求「不得自行提交推送」，实现时遵守。

**（5）人的 `diff` 输入与 AI 生成的 PR 正文**：`diff` 为 1,446 字符（实际提交列表、19 files / +1033 −1、核心文件、本地验证、AI约75%/人约25%估算）；生成的 PR 正文初稿 1,989 字符，Unknown 项标“待填”。最终实际 PR 正文见 [evidence/pr-body.md](evidence/pr-body.md)（人工核实后把 CI、合并且证实的勾选改为 `[x]`，并补充审查链接）。

**（6）失败日志 / 评审意见**：`log` 字段本次留空 —— CI 一次通过、无阻塞评审意见，因此没有调用「分析并生成修复指令」（该入口保留给后续失败/修改场景）。

## 4. 对 AI 生成内容的审核与纠正

这次实践中 AI 草稿不是直接照单全收；至少有以下人工把关实例：

1. **剥离 PR 正文外层围栏**：FlowKit 把生成的 Markdown 包在 ` ```markdown ` 代码围栏中；创建 PR 前人工去掉围栏，避免 GitHub 渲染成整段代码。
2. **未知值不提前勾选**：生成 PR 正文时 CI 与“合并后回归”仍是“待填”；GitHub Actions 真正 success 后才在 PR 正文里改为 `[x]` 并贴出 run 链接，合并后再补上 merge commit 与 Issue 关闭状态。
3. **剔除 AI 生成的无效命令**：开发指令第 7 节混入一行与本项目无关、也无意义的 `tar -N '' 2>/dev/null || true  # 忽略`；没有执行，也没有写进 README 的人工验收命令。详见 [Reflection.md](Reflection.md) 的“翻车记录”。
4. **修正口径与范围**：开发指令前面写“至少 7 个用例”、后面列了 8 个指定测试；按“必须覆盖列出的 8 个”执行，README 与最终报告统一为 8 个用例。原型阶段最终只生成提示词，未声称已落成独立原型文件（`workflow.md` 已披露）。
5. **冻结未决事项**：需求契约列出 5 个未决事项（`end` 写法、排序键、missing name、highlights 类型、条目字段缺失）；由开发指令第 3 节冻结为 D1–D9，写入 `prompt_contract.md` 后实现与测试都按这个版本。
6. **评审发现而非删除测试**：评审给出两条非阻塞建议（`OSError` 文案仍以“输入错误”开头；可补输出路径不可写测试），记录到 PR 审查与 `docs/evidence/code-review.md`，作为后续改进而不影响本次合并。

## 5. AI 贡献估算（与 PR 一致）

| 角色 | 估计贡献 | 具体工作 |
|---|---|---|
| AI | **约 75%** | FlowKit / ECNU Max：需求分析、2,238 字需求契约、563 字原型提示词、9,068 字开发指令、PR 文案；DeepSeek Harness：按指令编写 `loader/renderer/cli`、8 个测试、文档初稿、执行测试与验收 |
| 人工（操作者） | **约 25%** | 选题、设定范围与边界、回答情景问题、补充 4 条明确要求、填写原型反馈；搭建 Python 3.12 环境与 Git 凭据；逐步审查 diff、核对契约与断言；执行 Conventional Commits、推送、创建 PR、更新正文、提交审查、合并；核对 Issue 关闭与 main 回归 |

说明：比例为估算值，用于满足 PR 描述“说明 AI 的贡献比例”的要求；客观事实（提交、PR、CI、评论、时间戳）均可在 GitHub 与 `docs/evidence/` 中复核。

## 6. 交互记录文件索引

| 文件 | 内容 |
|---|---|
| [evidence/flowkit-final.json](evidence/flowkit-final.json) | 最终 FlowKit 导出：idea、questions、answer、contract、feedback、prototype、dev、local、diff、pr、links；`done0…done4=true` |
| [evidence/dev-instruction.md](evidence/dev-instruction.md) | ECNU Max 生成的完整开发指令（9,068 字符） |
| [evidence/pr-body.md](evidence/pr-body.md) | GitHub PR #2 最终正文（人工核实更新后） |
| [evidence/code-review.md](evidence/code-review.md) | PR 审查意见与处理结果（COMMENTED，通过） |
| [evidence/github-final-state.json](evidence/github-final-state.json) | GitHub API 最终状态快照（repo、PR、Issue、runs、reviews、changed files） |
| assets/flowkit-complete.jpg | FlowKit 五阶段全部 ✓ 的截图（2026-12-24 17:30） |
