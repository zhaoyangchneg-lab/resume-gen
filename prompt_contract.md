# prompt_contract.md — resume_gen 的 AI 协作规范与需求契约

> 本文件是需求契约的冻结版本，也是与 AI 助手协作时必须遵守的全局规范。
> 每次修改代码前，先阅读本文件；如有冲突，以本文件的决策为准。
>
> **范围补充（2026-12-27）**：应用户要求新增本地 Web 界面 `python -m resume_gen.web`（编辑表单 / 实时预览 / 复制下载 / 导入导出 JSON）。Web 层直接复用 `validate_profile` 与 `render`，原 CLI 的冻结决策 **D1–D9 不变**；下文关于「Web 界面」的 Out 描述保留为 2026-12-24 原始契约的历史记录。

## 1. 角色与协作约定

- AI 是实现者：按「先契约、再测试、后实现」的小步方式工作；每次只做一个可复核的改动。
- 人是需求方与审核者：确认需求、审查代码差异、核对测试断言并执行 Git 提交与推送。
- AI 不得执行 `git add` / `git commit` / `git push`，只能给出建议的提交信息。
- 不得虚构执行结果：未实际运行的命令不能声称通过；失败先保留日志原文，再修复、重跑并说明原因。
- 运行时只用 Python 3.12 标准库；`pytest>=8.0` 仅作为开发/测试依赖。
- 所有输出文件使用 UTF-8，行尾 `\n`，文件末尾保留恰好一个换行（空简历为空字符串）。
- 不实现契约「Out」部分：PDF/HTML 导出、样式模板、图片头像、多语言、Web 界面。

## 2. 目标与范围

命令行工具 `resume_gen`：读取单个 JSON 个人资料 → 生成排版整洁的 Markdown 简历 → 写入 `.md` 文件。

- **In**：读取单个 JSON；隐藏空栏目；教育/工作/项目按 `start` 从新到旧稳定排序；写入 `.md`；CLI 参数。
- **Out**：PDF/HTML 导出、样式模板、图片头像、多语言、Web 界面。
- 入口：`python -m resume_gen --input <file> [--output <file>]`；`--input` 必填，`--output` 默认 `resume.md`。

## 3. 冻结的契约决策（实现必须一致）

| 编号 | 决策 |
|---|---|
| D1 | `start` 必须匹配 `^\d{4}-(0[1-9]\|1[0-2])$`；`end` 只接受同格式或字符串 `"至今"`，其他一律报错。 |
| D2 | 排序键为 `start`，倒序，同 `start` 保持输入顺序（稳定排序）。 |
| D3 | `name` 缺失/为空**不报错**，仅省略 `# 姓名` 行；若整个简历没有任何可输出内容，仍写出空字符串文件并退出码 0。 |
| D4 | `highlights` 接受字符串数组；若为单个字符串则视为单元素列表；其它类型报错（路径精确到 `experience[0].highlights`）。数组内 `null`/空串/纯空白项被忽略。 |
| D5 | 条目级：`education`/`experience`/`projects` 的元素必须是 JSON 对象。**完全为空的条目**（所有字段为 `null`、空串、纯空白或空数组）整条忽略、不校验；**非空条目**必须提供合法 `start`，否则报错。条目内其他字段缺失只省略该字段，不报错；若条目所有用于渲染的字段都为空（如只有日期），仍输出标题行但无列表。 |
| D6 | `contact` 仅识别 `email`、`phone`、`location` 三个键，按此固定顺序输出；其他键忽略。 |
| D7 | 错误输出到 `stderr`，格式固定：`resume_gen: 输入错误: <路径> = <值>，期望格式 <期望>`（可输出多条，一条一行）；未捕获的输入类错误（文件不存在、非合法 JSON、顶层不是对象）同样走 `stderr`，退出码 2。成功退出码 0。 |
| D8 | 校验在**全部完成之后**才渲染与写文件；任何错误发生时输出文件不被创建/不被覆盖。 |
| D9 | 节标题固定：`## 摘要`、`## 教育`、`## 工作经历`、`## 项目`。 |

## 4. 模块职责与接口

### 4.1 `src/resume_gen/loader.py`

```python
class ValidationError(Exception):
    def __init__(self, errors: list[str]): ...   # 保留 errors 属性

def load_profile(path: Path) -> dict: ...        # 读文件 + json.loads；失败抛 ValidationError
def validate_profile(profile: object) -> dict: ...  # 收集“所有”错误，非空则抛 ValidationError(errors)
```

`validate_profile` 检查项：

- 顶层必须是 JSON 对象。
- 顶层 `name`/`title`/`summary` 必须是字符串或 `null`；`contact` 必须是对象或 `null`；`education`/`experience`/`projects` 必须是数组或 `null`。
- 各数组元素的日期校验，路径严格为 `education[0].start`、`experience[1].start`、`projects[0].end` 这种形式。
- 空值判定统一由 `is_blank(v)` 实现：`None`、`""`、纯空白字符串、空数组、空对象视为未填写。
- 顶层缺失的数组等同于空数组，缺失的联系方式等同于空对象。

### 4.2 `src/resume_gen/renderer.py`

```python
def sort_by_start(entries: list[dict]) -> list[dict]: ...  # 稳定倒序
def render(profile: dict) -> str: ...
```

输出顺序固定为：姓名标题 → 顶部信息行 → 摘要 → 教育 → 工作经历 → 项目。空节整体不输出，且不出现「暂无」。

- `# {name}`（name 为空则省略）。
- 顶部信息行：`title`、`email`、`phone`、`location` 按此顺序只取有值项，用 ` ｜ `（全角竖线 U+FF5C，两侧各一个空格）连接。
- `## 摘要` + 摘要正文（去除首尾空白，原样保留内部换行）。
- `## 教育`：`### {school} · {degree} · {major}（{start} – {end}）`，缺失字段跳过；`end` 为空时只写 `start`。
- `## 工作经历`：`### {company} · {role}（{start} – {end}）`，下接 `- {highlight}` 列表。
- `## 项目`：`### {name} · {role}（{start} – {end}）`，下接 `- {highlight}` 列表。
- 日期范围用 ` – `（U+2013 两侧空格），括号为全角 `（）`；标签分隔用 ` · `。
- 每个条目之间空一行，`##` 节与上节之间空一行，列表紧跟标题下一行。
- 数组先过滤空条目，再排序，再渲染；过滤后为空则该节不输出。
- 若 `company` 与 `role` 都为空但条目非空（如只有日期），标题退化为 `### （{start} – {end}）`；教育、项目的名称部分同理。

### 4.3 `src/resume_gen/cli.py` / `__main__.py`

- `argparse`：`--input`（必填，`Path`）、`--output`（默认 `resume.md`，`Path`），不提供其他参数。
- 流程：解析参数 → `load_profile` → `validate_profile` → `render` → 写文件（覆盖，无提示，无备份）→ 返回 0。
- 捕获 `ValidationError` 与 `OSError`：逐条打印到 `stderr`，返回 2，**不触碰输出文件**。
- `__main__.py`：`from .cli import main` + `raise SystemExit(main())`。

## 5. 验收标准（Given-When-Then）

1. **完整资料顺序**：Given 完整资料，When 执行 CLI，Then 生成的文件依次包含姓名、信息行、摘要、教育、工作经历、项目。
2. **稳定倒序**：Given 三条工作经历 `start` 依次为 `2020-01`、`2021-03`、`2020-01`，When 渲染，Then 顺序为 `2021-03`、`2020-01`（第一条）、`2020-01`（第二条）；同月条目保持输入顺序。
3. **隐藏空栏目**：Given `projects` 为 `[]`、`summary` 为空白串，When 渲染，Then 不出现 `## 项目`、`## 摘要`，也不出现 `暂无`。
4. **仅邮箱联系方式**：Given 只有 `contact.email`，When 渲染，Then 顶部信息行就是该邮箱，没有多余的 `｜`。
5. **非法开始日期**：Given `experience[1].start` 为 `"2023年3月"`，When 校验或运行 CLI，Then 报错信息同时包含 `experience[1].start` 与 `YYYY-MM`。
6. **非法月份与截止日期**：Given `start` 为 `"2023-13"` 或 `end` 为 `"2023-06-01"`，When 校验，Then 报错（含字段路径与 `YYYY-MM`）；`end` 为 `"至今"` 合法。
7. **错误不覆盖**：Given 输入非法且输出文件已存在，When 运行 CLI，Then 退出码为 2、`stderr` 含 `experience[1].start` 与 `YYYY-MM`，且原输出文件内容未被修改。
8. **默认覆盖**：Given `resume.md` 已存在，When 只传 `--input` 运行 CLI，Then 退出码为 0、`resume.md` 被新内容覆盖，且不进行任何交互询问。
