# 给 VS Code Copilot Agent 的开发指令：Markdown 简历生成器（resume_gen）

> 你是本项目的实现者。以下内容是对你的**执行指令**，请严格遵循。

## 0. 行为准则（必须遵守）

1. **按第 6 节的步骤顺序逐步实现**：每一步做完后**停止**，输出「本步改动文件清单 + 新增/修改要点 + 建议的复核方式」，等待人工检查确认后再进入下一步。
2. **不得执行 `git add` / `git commit` / `git push`**。每个步骤末尾只给出建议的提交信息（Conventional Commits），由人工自行提交。
3. **不得虚构执行结果**：未实际运行的命令不要声称通过。运行失败时，先输出失败日志原文，再修复，再重跑，并在回复中说明原因与修复方式（失败日志优先处理）。
4. 实现**只用 Python 3.12 标准库**；`pytest` 仅作为开发依赖出现在 `requirements.txt`。
5. 所有输出文件使用 UTF-8，行尾 `\n`，文件末尾保留恰好一个换行。
6. 不实现契约「Out」部分：PDF/HTML 导出、模板、头像、多语言、Web 界面。

## 1. 项目目标

命令行工具 `resume_gen`：读取单个 JSON 个人资料 → 生成排版整洁的 Markdown 简历 → 写入 `.md` 文件。空栏目整节隐藏；教育/工作/项目按 `start` 从新到旧稳定排序；日期非法时报错并非零退出，且**不写入、不覆盖**输出文件。

## 2. 目录结构（必须按此创建）

```
.
├── pyproject.toml
├── requirements.txt
├── README.md
├── prompt_contract.md
├── examples/
│   ├── profile_full.json          # 完整资料（正常样例）
│   ├── profile_minimal.json       # 仅 name + contact.email，教育/工作/项目为空数组（缺失样例）
│   └── profile_invalid_date.json  # experience[1].start = "2023年3月"（边界样例）
├── src/resume_gen/
│   ├── __init__.py                # 定义 __version__ = "0.1.0"
│   ├── __main__.py                # raise SystemExit(main())
│   ├── cli.py                     # argparse 入口 main(argv=None) -> int
│   ├── loader.py                  # 读取 + 校验
│   └── renderer.py                # 排序 + 渲染 Markdown
└── tests/
    ├── test_loader.py
    ├── test_renderer.py
    └── test_cli.py
```

`pyproject.toml` 要求：`[build-system]` 用 setuptools；`[project]` 中 `name = "resume-gen"`、`version = "0.1.0"`、`requires-python = ">=3.12"`、`dependencies = []`；`[tool.setuptools] package-dir = {"" = "src"}`；并加

```toml
[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]
```

`requirements.txt` 内容：`pytest>=8.0`（一行，可加注释说明仅开发依赖）。

## 3. 冻结的契约决策（写入 `prompt_contract.md`，实现必须一致）

未决事项按下列结论定稿，不得偏离：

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

## 4. 模块接口与行为规范

### 4.1 `loader.py`

```python
class ValidationError(Exception):
    def __init__(self, errors: list[str]): ...  # 保留 errors 属性

def load_profile(path: Path) -> dict: ...        # 读文件 + json.loads；失败抛 ValidationError
def validate_profile(profile: object) -> dict: ...  # 收集"所有"错误，非空则抛 ValidationError(errors)
```

`validate_profile` 检查项：
- 顶层必须是 JSON 对象。
- 顶层各字段类型：`name`/`title`/`summary` 必须是字符串或 `null`；`contact` 必须是对象或 `null`；`education`/`experience`/`projects` 必须是数组或 `null`（类型不符时错误路径形如 `contact`、`summary`，期望写 `字符串或 null`、`对象或 null`、`数组或 null`）。
- 各数组元素的日期校验，路径写法严格为 `education[0].start`、`experience[1].start`、`projects[0].end`。
- 空值判定统一由工具函数 `is_blank(v)` 实现：`None`、`""`、仅空白字符串、空数组、空字典 视为未填写。
- 顶层缺失的数组等同于空数组，缺失联系方式等同于空对象。

### 4.2 `renderer.py`

```python
def sort_by_start(entries: list[dict]) -> list[dict]: ...   # 稳定倒序
def render(profile: dict) -> str: ...
```

输出结构（小节顺序固定，空节整体不输出，且**不出现「暂无」字样**）：

1. `# {name}`（name 为空则不输出该行）。
2. 顶部信息行：`title` 与 `contact` 中有值项按 `title, email, phone, location` 顺序用 ` ｜ `（全角竖线 U+FF5C，两侧各一个空格）连接；全部为空则不输出该行。两项都没有时不输出任何空行残留。
3. `## 摘要` + 摘要正文段落（原样输出，去除首尾空白）。
4. `## 教育`：`### {school} · {degree} · {major}（{start} – {end}）`，其中缺失字段跳过，` · ` 只出现在有值的相邻字段之间；`end` 为空时括号内只写 `start`。条目内无 `highlights` 概念。
5. `## 工作经历`：`### {company} · {role}（{start} – {end}）`，下接 `- {highlight}` 列表（逐条，按输入顺序，忽略空白项）。
6. `## 项目`：`### {name} · {role}（{start} – {end}）`，下接 `- {highlight}` 列表。

格式细则：
- 日期范围用 ` – `（U+2013 两侧空格），括号用全角 `（）`。
- 每个条目之间空一行；`##` 节与上节之间空一行；列表紧跟标题下一行。
- 各 `education` / `experience` / `projects` 数组**先过滤空条目，再排序，再渲染**；数组过滤后为空则该节不输出。
- 若 `company` 与 `role` 都为空但条目非空（例如只有日期），标题退化为 `### （{start} – {end}）`。

### 4.3 `cli.py` / `__main__.py`

- `argparse`：`--input`（必填，`Path`）、`--output`（默认 `resume.md`，`Path`）。不提供其它参数。
- 流程：解析参数 → `load_profile` → `validate_profile` → `render` → 写文件（覆盖，无提示、无备份）→ 返回 0。
- 捕获 `ValidationError` 与 `OSError`：逐条打印到 `stderr`，返回 2，**不触碰输出文件**。
- `__main__.py`：`from .cli import main` + `raise SystemExit(main())`。

## 5. 测试要求（`pytest`，至少 7 个用例，覆盖 7 条验收标准）

必须写入以下用例（命名可微调，断言必须对应）：

`tests/test_renderer.py`
1. `test_full_profile_section_order`：完整资料渲染文本中，`# 张伟`、信息行、`## 摘要`、`## 教育`、`## 工作经历`、`## 项目` 的 `index()` 依次递增。
2. `test_stable_desc_sort`：三条工作经历 `start` 为 `2020-01`、`2021-03`、`2020-01`（用不同 `company` 区分），断言渲染后顺序为 2021-03、2020-01(第一条)、2020-01(第二条)；同时断言 `sort_by_start` 的返回 id/顺序。
3. `test_hide_empty_sections`：`projects: []`、`summary: "   "`，断言输出不含 `## 项目`、`## 摘要`、也不含 `暂无`。
4. `test_contact_single_email`：仅有 `contact.email`，断言顶部信息行等于该邮箱本身（无多余 `｜`）。

`tests/test_loader.py`
5. `test_invalid_start_report_path`：`experience[1].start = "2023年3月"`，`pytest.raises(ValidationError)`，断言 `errors` 中存在同时含 `experience[1].start` 与 `YYYY-MM` 的条目。
6. `test_invalid_month_13`：`"2023-13"` 行为同上（路径 + `YYYY-MM`）。另加一条断言：`end` 为 `"2023-06-01"` 也报错，`end` 为 `"至今"` 合法。

`tests/test_cli.py`
7. `test_cli_error_does_not_overwrite`：先用 `capsys` + `tmp_path` 运行 `main(["--input", 非法文件, "--output", 已存在文件])`，断言返回码 `2`、`stderr` 含 `experience[1].start` 与 `YYYY-MM`，且已存在文件内容**未被修改**（比较运行前后文本）。
8. `test_cli_default_output_overwrites_silently`：在 `tmp_path` 下 `monkeypatch.chdir`，先写一份 `resume.md`，只传 `--input`，断言返回码 0、`resume.md` 被覆盖为新内容、不发生任何交互（用 `monkeypatch.setattr("builtins.input", lambda *a: (_ for _ in ()).throw(AssertionError()))` 保证不询问）。

测试不得依赖网络、不得依赖当前工作目录外的东西；使用 `tmp_path`。

## 6. 实施步骤与提交信息（每步做完停止，待人工检查后由人工提交）

| 步骤 | 内容 | 建议提交信息 |
|---|---|---|
| 1 | 创建 `pyproject.toml`、`requirements.txt`、空包骨架 `src/resume_gen/{__init__,__main__}.py`、`tests/`、`examples/` 三个样例 JSON、`README.md` 与 `prompt_contract.md` 的占位（写明第 3 节全部决策） | `chore: 初始化 resume_gen 项目骨架与依赖声明` |
| 2 | 实现 `loader.py`（读取、`is_blank`、类型与日期校验、错误路径收集）+ `tests/test_loader.py` 两个用例 | `feat: 加载并校验简历 JSON，报告精确字段路径` |
| 3 | 实现 `renderer.py` 的 `render`（渲染、空栏目隐藏、联系方式合并行）+ `tests/test_renderer.py` 的用例 1、3、4 | `feat: 渲染 Markdown 简历并隐藏空栏目` |
| 4 | 在 `renderer.py` 增加 `sort_by_start` 并接入 `render`（空条目过滤→排序→渲染）+ 用例 2 | `feat: 按 start 稳定倒序排列经历条目` |
| 5 | 实现 `cli.py` 与 `__main__.py`（参数、错误处理、退出码、写前校验）+ `tests/test_cli.py` 两个用例 | `fix: 输入非法时中止写入并保留已有输出文件` |
| 6 | 补齐全部测试并运行 `pytest -q`（若有失败，先修复并贴出日志）+ 完善 `README.md`（启动、测试、人工验收命令、目录说明） | `test: 覆盖全部验收标准并补充使用文档` |

可选第 7 步（若你改动或补强了错误信息格式/渲染细节）：`refactor: 统一错误信息格式与渲染辅助函数`。

## 7. 命令清单（写入 README 并在每步验证）

安装与启动（在项目根目录）：

```bash
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .                  # 可选；不安装时用 PYTHONPATH=src 前缀运行

python -m resume_gen --input examples/profile_full.json --output resume.md
tar -N '' 2>/dev/null || true      # 忽略
cat resume.md
```

不安装时的等价方式：

```bash
PYTHONPATH=src python -m resume_gen --input examples/profile_full.json --output resume.md
```

测试：

```bash
pytest -q
```

人工验收（逐条对应契约 7 项）：

```bash
# 验收 1：完整资料，栏目顺序
python -m resume_gen --input examples/profile_full.json --output /tmp/out1.md
cat /tmp/out1.md

# 验收 2：稳定倒序（examples/profile_full.json 的 experience 需含 2020-01 / 2021-03 / 2020-01 三条）
python -m resume_gen --input examples/profile_full.json --output /tmp/out2.md
grep -n '^### ' /tmp/out2.md

# 验收 3、4：隐藏空节 + 仅邮箱联系方式行
python -m resume_gen --input examples/profile_minimal.json --output /tmp/out3.md
cat /tmp/out3.md
grep -c '暂无' /tmp/out3.md && echo "不应出现暂无" || echo "OK"

# 验收 5、6：非法日期路径与月份，不覆盖已有文件
printf 'KEEP' > /tmp/keep.md
python -m resume_gen --input examples/profile_invalid_date.json --output /tmp/keep.md ; echo "exit=$?"
cat /tmp/keep.md        # 必须仍为 KEEP

# 验收 7：默认输出直接覆盖
cd /tmp && echo 'OLD' > resume.md && PYTHONPATH=$OLDPWD/src python -m resume_gen --input $OLDPWD/examples/profile_full.json ; echo "exit=$?" && head -1 resume.md
```

`examples/profile_full.json` 必须包含：`name`、`title`、`contact.email/phone/location`、非空 `summary`、1 条教育、3 条工作（`start` 依次为 `2020-01`、`2021-03`、`2020-01`，其中一条 `end` 为 `"至今"`，各含 `highlights`）、1 条项目。`examples/profile_minimal.json` 必须为 `{"name": "李娜", "contact": {"email": "lina@example.com"}, "summary": "   ", "education": [], "experience": [], "projects": []}`。`examples/profile_invalid_date.json` 基于完整样例，将 `experience[1].start` 改为 `"2023年3月"`。

## 8. 完成标准

只有同时满足以下条件才可宣布完成，并输出「已完成的步骤 / 实际运行的命令与结果 / 未决问题」三部分：

1. 上述 8 个测试全部通过（贴出 `pytest -q` 的真实输出）。
2. 第 7 节人工验收命令的实际输出符合 7 条验收标准（尤其验收 5/6 的 `exit=2` 与 `/tmp/keep.md` 仍为 `KEEP`）。
3. `prompt_contract.md` 与 `README.md` 已完整写入，`README.md` 含启动、测试、人工验收命令。
4. 已给出至少 5 条 Conventional Commits 建议信息（按第 6 节），且**未自行执行任何提交或推送**。
