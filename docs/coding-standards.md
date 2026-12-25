# 编码规范、AI 参与方式与代码审核约定

> 对应：**个人大作业 任务一「编码实现」**——「制定编码规范，说明 AI 如何参与开发、由谁审核代码」。
> 适用代码：`src/resume_gen/`、`tests/`、`examples/`、`.github/workflows/`。本规范与实际代码保持一致；最后更新于 2026-12-25。

## 1. 基本原则

1. **可读优先于技巧**：函数短小、单一职责、名字表达意图；不写“聪明但难懂”的一行式。
2. **契约是唯一事实来源**：实现与测试以 Issue #1 的需求契约和 `prompt_contract.md` 的 D1–D9 为准；AI 输出的任何与之冲突的细节都不采纳。
3. **显式失败**：不静默忽略非法输入，不吞异常；错误消息包含可定位的字段路径与期望格式。
4. **先验证、后副作用**：所有校验与渲染完成前绝不打开输出文件（D8）。
5. **运行时零第三方依赖**：只用 Python 3.12 标准库；`pytest` 只出现在开发依赖中。
6. **确定性**：相同输入必得相同输出；不依赖系统时间、随机数、网络或当前目录以外的隐式状态（CLI 的默认输出路径除外）。

## 2. 代码风格与命名

| 项目 | 约定（实际执行） |
|---|---|
| 语言 / 语法 | Python 3.12；每个模块顶部 `from __future__ import annotations`；使用现代类型标注（`list[str]`、`str \| None`、`Sequence[str] \| None`） |
| 编码 / 换行 | UTF-8、LF（`.gitattributes` 强制 `eol=lf`），文件末尾一个换行 |
| 缩进 / 行宽 | 4 个空格；参考 PEP 8；当前 `src/` 与 `tests/` 实际最长行 101 字符（`loader.py` 的 JSON 解析错误消息） |
| 模块与函数命名 | 模块 `snake_case`；公共函数 `snake_case`；内部辅助函数以 `_` 开头（`_text`、`_iter_entries`、`_heading`、`_entry_blocks`、`_validate_highlights`）；常量 UPPER_SNAKE_CASE（`DATE_PATTERN`、`TEXT_FIELDS`、`INFO_SEPARATOR` 等） |
| 导入 | 标准库 → 第三方（仅测试中的 `pytest`）→ 本项目相对导入；按组排列 |
| 文件路径 | 统一使用 `pathlib.Path`，不用字符串拼接路径 |
| 字符串 | 错误消息和文档用中文；代码标识符用英文；格式化优先 f-string |
| 文档字符串 | 公共模块、类、函数写简要中文 docstring，说明目的与关键约束；复杂规则在函数体内用行内注释说明理由（如“完全为空的条目整条忽略”） |

示例（`cli.py` 关键句）：

```python
if not isinstance(profile, dict):
    raise ValidationError([_error("<顶层>", profile, "对象")])
```

## 3. 模块边界与接口约定

- **`loader.py`**：只负责读取与校验，不渲染、不写文件。对外：`ValidationError(errors)`、`is_blank(value)`、`load_profile(path)`、`validate_profile(profile)`。
- **`renderer.py`**：只负责过滤、稳定排序与渲染，不做 I/O。对外：`sort_by_start(entries)`、`render(profile)`。
- **`cli.py`**：唯一负责参数解析、调用链顺序、异常捕获、退出码与写文件的模块。对外：`build_parser()`、`main(argv=None) -> int`。
- **`__main__.py`**：只做入口：`from .cli import main` + `raise SystemExit(main())`。
- 私有辅助函数不跨模块导入；`renderer` 只复用 `loader.is_blank` 这一公共规则函数，避免复制“空值”定义。
- 返回约定：`validate_profile` 成功时返回原对象；失败时抛带 `.errors` 的 `ValidationError`。`sort_by_start` 返回新列表，不修改入参。

## 4. 错误处理与消息格式

- 统一抛出 / 捕获 `ValidationError`、`OSError` 这类具体异常；不使用裸 `except:`；不把异常静默吞掉。
- `ValidationError.errors` 保存“逐条可直接打印”的完整错误行；`cli.main` 用 `print(message, file=sys.stderr)` 一行一条。
- 字段级错误格式固定为：`resume_gen: 输入错误: <路径> = <值>，期望格式 <期望>`（D7）；路径如 `experience[1].start`、`education[0].end`；值用 `json.dumps(..., ensure_ascii=False)` 呈现，便于用户定位。
- `validate_profile` 尽量收集**全部**错误再一次性抛出，不“第一条就返回”。
- 校验失败一律 `return 2`，不得创建或截断输出文件；`OSError` 同样返回 2。
- 不把未经验证的值用于路径或拼接命令；不执行用户输入中的代码。

## 5. 测试代码规范

- 命名：测试文件名 `test_<module>.py`；函数 `test_<behavior>`；每个测试只验证一个行为族，但可在同一函数内覆盖补充边界。
- 结构：准备输入（优先仓库内虚构样例或内联字典）→ 执行被测函数 / `cli.main([...])` → 断言返回值、输出、stderr 或文件内容。
- 隔离：不访问网络；不读写当前工作目录之外的固定路径；CLI 测试用 `tmp_path`、`monkeypatch.chdir`、`capsys`；通过 `builtins.input` 桩证明 CLI 不询问。
- 不使用 `skip` / `xfail`；不通过删除断言、放宽期望或 mock 掉核心逻辑让测试通过。
- 发现缺陷时先补可复现的回归测试，再改实现，然后重跑全部测试。
- 测试与契约对应：8 个用例覆盖 AC-01–AC-07，详见 [testing.md](testing.md) 第 3 节。
- 夹具集中在 `tests/conftest.py`，只读取仓库内 `examples/` 的虚构数据。

## 6. Git 提交、分支与 PR 规范

### 6.1 提交信息

采用 Conventional Commits：`<type>: <中文摘要>`，type 使用：

| type | 使用场景 | 本项目实例 |
|---|---|---|
| `chore` | 工程骨架、依赖声明 | `chore: 初始化 resume_gen 项目骨架与依赖声明` |
| `feat` | 新增用户可感知能力 | `feat: 加载并校验简历 JSON，报告精确字段路径`；`feat: 渲染 Markdown 简历并隐藏空栏目`；`feat: 按 start 稳定倒序排列经历条目` |
| `fix` | 修复缺陷 / 保障失败安全 | `fix: 输入非法时中止写入并保留已有输出文件` |
| `test` | 测试与使用文档 | `test: 覆盖全部验收标准并补充使用文档` |
| `ci` | CI 配置 | `ci: 添加 GitHub Actions 自动化测试工作流` |
| `docs` | 过程文档（后续追加） | `docs: 添加工作流设计、需求规格与软件设计说明书` 等 |

规则：一次提交只做一件可描述的小事；标题准确描述改动，不写“update”“修改一下”；提交前先看 `git diff --stat` 与 `git status`，只暂存相关文件；不把 `.venv/`、日志、密钥提交入库。

### 6.2 分支与合并

- `main` 为可交付主线；每个功能或文档从最新 `main` 拉出特性分支（功能用 `feat/issue-1`，文档追加用 `docs/…`）。
- 不在 `main` 上直接开发；通过 PR（base `main`）合入。
- PR 正文必须写 `Closes #<Issue 编号>`（如有对应需求）、实际实现、测试方式与人工验收结果、AI 工作与贡献比例；未知状态标“待填”，不得假设已通过。
- 至少一名人审核（本人操作者复核）：逐项核对契约、diff、测试断言与文档；审查意见写入 PR review，并在合并前给出处理结果。
- 合并策略：**Create a merge commit**（保留分支历史），合并后确认关联 Issue 自动关闭，并同步本地 `main` 回归测试。
- 不强制推送、不改写已推送历史、不在 `main` 强推。

### 6.3 提交前检查清单

- [ ] `git status` 只包含本次相关文件；无 `.venv/`、缓存、日志、凭据。
- [ ] `.venv\Scripts\python.exe -m pytest -q` 全绿（当前 8 个）。
- [ ] 新增/修改行为有对应测试或说明；未删除有效断言。
- [ ] 错误消息、退出码符合 D7/D8；文档与实际一致（未知不写“已通过”）。
- [ ] 提交信息符合 Conventional Commits；一行说明“做了什么”。

## 7. AI 如何参与开发、由谁审核代码

| 环节 | AI 做什么 | 人做什么 | 证据 |
|---|---|---|---|
| 需求 | FlowKit / ECNU Max 分析想法、提 3 个情景问题、起草契约 | 选题、逐题回答、补充边界、确认并写入 Issue #1 | `docs/evidence/flowkit-final.json` |
| 设计 / 原型 | 生成原型提示词 | 填写偏好与反馈；确定模块边界与接口（`docs/design.md`） | 同上；`docs/design.md` |
| 编码 | 生成约 9k 字开发指令；AI 编程助手按指令起草 `loader/renderer/cli`、测试、文档 | 逐步查看 diff 与测试断言；检查契约符合性；决定采纳与否；执行 `git add/commit/push` | `docs/evidence/dev-instruction.md`；7 个 Conventional Commits |
| 协作 | 起草 PR 正文 | 核实事实、移除外层代码围栏、补标题、创建 PR、写审查记录 | PR #2；`docs/evidence/pr-body.md`；`docs/evidence/code-review.md` |
| 测试 / 质量 | 按指令生成测试初稿；若 CI 失败可按日志生成最小修复指令 | 实际运行 pytest 与人工验收；看 Checks；决定合并；确认 Issue 关闭与 main 回归 | `docs/testing.md`；GitHub Actions 运行 |

**审核责任**：AI 是“第一作者 / 初稿提供者”，不能成为最终责任人。开发指令要求 AI 不自行 commit / push；操作者（人）对提交、PR、审查结论与合并承担最终责任。本机没有 Copilot 扩展，实际编码 AI 助手为 DeepSeek Harness（已在 PR 与 `docs/workflow.md` 披露），贡献估算为 AI ≈ 75%、人工 ≈ 25%。

**AI 使用红线**：提示词与仓库不含密钥 / 个人隐私；不将 AI 生成的未经验证内容写成“已通过”；不在未读输出时直接执行可疑命令（实际剔除过一条无关的 `tar -N ''` 行）；AI 生成内容与契约冲突时以契约为准并更新上下文。

## 8. 质量约束机制（已落地）

1. 需求契约 + D1–D9 冻结决策作为可验证 oracle；
2. 8 个 pytest 用例（本地）与 GitHub Actions（PR / main push）自动运行；
3. PR 必须看最新 CI 结果，失败则同一分支修复重跑（禁止删除测试）；
4. 人工代码审查与审查记录（通过，无阻塞；2 条建议进入后续）；
5. 合并后用 `git pull --ff-only` 同步 main 并本地回归 `8 passed`；
6. `.gitattributes` 强制 LF，`.gitignore` 排除虚拟环境 / 日志 / 缓存；仓库不含凭据。

**当前尚未自动化的部分（如实）**：未配置 ruff / black / mypy 等 linter 与类型检查，也没有覆盖率阈值门禁；代码风格与类型主要由上述规范、开发者自查与评审保证。后续可以在 CI 中增加 `ruff check`、`mypy` 与 coverage 阈值。

