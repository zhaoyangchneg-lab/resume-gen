# 软件设计说明书（resume_gen v0.1.0）

> 对应：**个人大作业 任务一「软件设计」**、**任务二「先确认需求规格和验收标准，再设计、编码和测试」**。
> 需求依据：[requirements.md](requirements.md)、GitHub Issue #1、`prompt_contract.md` 的 D1–D9。

## 1. 设计目标与约束

- 交付一个**运行时零第三方依赖**的 Python 3.12 命令行包：`python -m resume_gen --input <file> [--output <file>]`。
- 采用清晰的 `src` 布局与三层职责：**CLI（编排）→ loader（读取 + 校验）→ renderer（排序 + 渲染）**。
- **写前校验**：任何输入错误都必须先被完整收集并报告，然后才允许打开输出文件。
- 输出完全确定：同样的 JSON 得到完全相同的 Markdown；固定 UTF-8 / LF、末尾恰一个换行。
- 可按契约独立测试：核心逻辑与文件 I/O 通过 `main(argv)` 与模块函数直接测试。

## 2. 系统架构图

![resume_gen 架构与数据流](assets/architecture.png)

（上图为 `docs/assets/architecture.png`，源图由本仓库制作；对应的 Mermaid 描述与模块说明见下文。）

```mermaid
flowchart LR
    A["profile.json<br/>(UTF-8 JSON)"] --> B["cli.main(argv)<br/>argparse：--input / --output"]
    B --> C["loader.load_profile(path)<br/>读取 + json.loads"]
    C --> D["loader.validate_profile(obj)<br/>类型 / 日期 / highlights 校验<br/>收集全部 errors"]
    D -->|通过| E["renderer.render(profile)<br/>过滤空条目 → sort_by_start 稳定倒序 → 渲染"]
    D -->|ValidationError| X["stderr: resume_gen: 输入错误: …<br/>return 2 · 不写文件"]
    C -->|ValidationError| X
    E --> F["open(output, 'w', encoding='utf-8', newline='\n')<br/>默认 resume.md，存在则覆盖"]
    F --> G["Markdown 简历<br/>UTF-8 / LF"]
    F -->|OSError| X
```

**数据流**：`JSON 文件 → dict → 校验后的 dict → Markdown 文本 → 文件`。

**失败路径**：`load_profile` / `validate_profile` 抛 `ValidationError(errors)`；`cli.main` 捕获 `ValidationError` 与 `OSError`，逐条写 stderr，返回 2；在 `render` 完成之前不会打开输出文件，因此不会创建或覆盖输出。

## 3. 模块职责

| 模块 | 职责 | 关键接口 | 依赖 |
|---|---|---|---|
| `src/resume_gen/__init__.py` | 包标识与版本 | `__version__ = "0.1.0"` | 无 |
| `src/resume_gen/__main__.py` | 支持 `python -m resume_gen` | `raise SystemExit(main())`（在 `__name__ == "__main__"` 下） | `cli.main` |
| `src/resume_gen/cli.py` | 解析参数、编排流程、捕获异常、退出码、写文件 | `build_parser() -> ArgumentParser`；`main(argv: Sequence[str] \| None = None) -> int` | `loader`、`renderer`、`argparse`、`pathlib` |
| `src/resume_gen/loader.py` | 读取 JSON、统一空值判定、收集所有校验错误、构造错误信息 | `ValidationError(errors)`；`is_blank(v) -> bool`；`load_profile(path: Path) -> dict`；`validate_profile(profile: object) -> dict` | `json`、`re`、`pathlib` |
| `src/resume_gen/renderer.py` | 过滤空条目、按 `start` 稳定倒序、Markdown 渲染与格式细节 | `sort_by_start(entries: list[dict]) -> list[dict]`；`render(profile: dict) -> str` | `loader.is_blank` |

### 3.1 关键内部设计

- **`is_blank(v)`**：统一的“未填写”判断，`None`、空串 / 纯空白字符串、空数组、空对象均为真。顶层缺失数组、条目是否为空、是否输出栏目全部复用这一函数，避免各处规则漂移。
- **错误收集**：`validate_profile` 不遇错即停，而是遍历完顶层文本字段、联系方式、三个数组及每个条目后再一次性抛出；`ValidationError.errors` 中每条都是可直接打印的完整行。
- **空条目豁免**：`all(is_blank(v) for v in entry.values())` 为真的对象直接跳过，不要求 `start`；非空条目才校验日期。
- **稳定倒序**：`sorted(entries, key=lambda e: start, reverse=True)`。Python 的 Timsort 是稳定排序，`reverse=True` 仍保持相等键的原始相对顺序；返回新列表，不修改入参。
- **过滤 → 排序 → 渲染**：`render` 中每个集合先由 `_iter_entries` 过滤非对象 / 空条目，再 `sort_by_start`，最后逐条渲染；过滤后为空则该节不输出。
- **写前校验**：`cli.main` 依次调用 `load_profile → validate_profile → render`，全部成功后才 `args.output.open("w", encoding="utf-8", newline="\n")` 并写入。`newline="\n"` 避免 Windows 把 `\n` 翻译成 `\r\n`。
- **无内容结果**：`render` 在没有任何可输出块时返回 `""`，CLI 仍写出空字符串文件并返回 0（D3）。

## 4. 数据结构与模块接口

### 4.1 输入模型（摘要，完整版见 [requirements.md](requirements.md)）

```json
{
  "name": "张伟",
  "title": "后端工程师",
  "contact": {"email": "a@b.com", "phone": "138...", "location": "上海"},
  "summary": "……",
  "education": [{"school": "X 大学", "degree": "本科", "major": "计算机", "start": "2015-09", "end": "2019-06"}],
  "experience": [{"company": "Y 公司", "role": "工程师", "start": "2021-03", "end": "至今", "highlights": ["……"]}],
  "projects": [{"name": "Z", "role": "开发", "start": "2020-01", "end": "2020-06", "highlights": ["……"]}]
}
```

### 4.2 `loader.py`

```python
class ValidationError(Exception):
    def __init__(self, errors: list[str]): ...   # self.errors 保存全部错误行

def is_blank(value: Any) -> bool: ...
def load_profile(path: Path) -> dict: ...       # 读文件（utf-8-sig）+ json.loads；失败转 ValidationError
def validate_profile(profile: object) -> dict: ...  # 顶层类型、contact、日期、highlights；收集全部错误
```

- `load_profile`：`Path.read_text(encoding="utf-8-sig")` → `json.loads`。`OSError` / `UnicodeDecodeError` / `JSONDecodeError` 均转为 `ValidationError`；JSON 顶层不是对象也抛 `ValidationError`（`<顶层> = …，期望格式 对象`）。
- `validate_profile`：只做检查并返回原对象（不修改输入）；如果 `errors` 非空则 `raise ValidationError(errors)`。
- 错误格式：`resume_gen: 输入错误: <路径> = <值>，期望格式 <期望>`；值用 `json.dumps(..., ensure_ascii=False)` 表示。

### 4.3 `renderer.py`

```python
def sort_by_start(entries: list[dict]) -> list[dict]: ...  # 稳定倒序，返回新列表
def render(profile: dict) -> str: ...                     # 返回 Markdown；完全为空返回 ""
```

渲染规则（与 `prompt_contract.md` 的 D1–D9、[requirements.md](requirements.md) 的 FR-06–FR-09 一一对应）：

1. `# {name}`（`name` 为空不输出）。
2. 顶部信息行：`title, email, phone, location` 中非空项以 ` ｜ `（U+FF5C 两侧各一空格）连接；与 `# name` 之间是单换行（无空行），与后续节之间空一行。
3. `## 摘要` + 摘要正文段落（去除首尾空白）。
4. `## 教育` / `## 工作经历` / `## 项目`：每节标题与第一条目之间单换行；条目之间空一行。
   - 教育标题：`### {school} · {degree} · {major}（{start} – {end}）`；
   - 工作标题：`### {company} · {role}（{start} – {end}）`，后接 `- {highlight}`；
   - 项目标题：`### {name} · {role}（{start} – {end}）`，后接 `- {highlight}`。
   - 标签只连接非空字段；`end` 为空时括号内只写 `start`；日期范围分隔符为 ` – `（U+2013 两侧空格）；括号为全角 `（）`。
   - 名称字段全部为空时标题退化为 `### （{start} – {end}）`（例：`### （2020-01 – 2020-12）`）。
5. 摘要、节与节之间以空行（`\n\n`）分隔；非空文档以单个 `\n` 结尾。

`highlights` 归一化：单个字符串视为 `[str]`；数组中的 `null`、空串、纯空白项被忽略；每项去除首尾空白后按输入顺序输出。

### 4.4 `cli.py`

```python
def build_parser() -> argparse.ArgumentParser: ...
def main(argv: Sequence[str] | None = None) -> int: ...
```

1. `argparse` 解析 `--input`（必填，`Path`）与 `--output`（默认 `Path("resume.md")`）。
2. `load_profile(args.input)` → `validate_profile(profile)` → `render(profile)`。
3. 成功：`with args.output.open("w", encoding="utf-8", newline="\n") as handle: handle.write(markdown)`，返回 0。
4. `ValidationError`：把 `errors` 逐条 `print(..., file=sys.stderr)`，返回 2，绝不打开输出文件。
5. `OSError`：打印错误到 stderr，返回 2。

## 5. 原型设计

本项目是纯命令行工具，没有图形界面。取“**CLI 交互原型**”作为原型形式：行为与最终的 `python -m resume_gen` 一致；FlowKit 阶段 2 实际生成的产物是给 VS Code Copilot 的**原型提示词**（见 `docs/evidence/flowkit-final.json` 的 `prototype` 字段），其设想为单文件 `prototype.py` + 静态 `prototype.html` 展示三种样例。本次没有另行落成独立原型文件，设计与验收样例以下面的 CLI 形式为准。

### 5.1 命令原型

```text
$ python -m resume_gen --input examples/profile_full.json --output resume.md
（无 stdout 输出，退出码 0）
$ cat resume.md
```

### 5.2 输出原型（节选，来自实际运行）

```markdown
# 张伟
后端工程师 ｜ zhangwei@example.com ｜ 138-0000-0000 ｜ 上海

## 摘要
热爱工程实践的后端工程师，关注可测试、可维护的服务设计。

## 教育
### 华东师范大学 · 本科 · 计算机科学与技术（2015-09 – 2019-06）

## 工作经历
### 云帆数据 · 高级后端工程师（2021-03 – 至今）
- 设计可观测性平台，覆盖 20+ 核心服务
- 推动代码评审清单落地

### 星河科技 · 后端工程师（2020-01 – 2020-12）
- 负责订单服务重构，接口延迟下降 30%
- 搭建 pytest 自动化回归基线

### 晨光软件 · 开发实习生（2020-01 – 2020-06）
- 实现报表导出模块并补充单元测试

## 项目
### resume_gen · 独立开发（2024-10 – 2024-11）
- 实现 JSON 到 Markdown 的简历渲染与日期校验
- 用 pytest 覆盖全部验收标准
```

### 5.3 三种试用场景

| 场景 | 输入 | 预期 / 实际 |
|---|---|---|
| 正常 | `examples/profile_full.json` | exit 0；完整输出；工作经历输入顺序 `2020-01 / 2021-03 / 2020-01` → 渲染顺序 `2021-03 / 2020-01（星河）/ 2020-01（晨光）` |
| 缺失 | `examples/profile_minimal.json` | exit 0；仅两行 `# 李娜`、`lina@example.com`；无摘要 / 三个经历节，也不含“暂无” |
| 边界 | `examples/profile_invalid_date.json`（`experience[1].start = "2023年3月"`） | exit 2；stderr 指出 `experience[1].start` 与 `YYYY-MM`；已有输出文件保持 `KEEP` 未被覆盖 |

## 6. 设计取舍与风险控制

| 决策 | 理由 | 风险 / 对策 |
|---|---|---|
| 严格 `YYYY-MM`（D1） | 排序是字符串倒序，固定格式才能保证字典序 = 时间序 | 用户的非标准写法报错并指出字段；不静默猜测，避免顺序错误 |
| 空条目直接忽略（D5） | 表单式 JSON 常留空对象 | 完全为空不要求 `start`；非空却缺少日期则报错 |
| 单个 `highlights` 字符串宽容处理（D4） | 降低简单场景输入成本 | 其它类型明确报错，测试覆盖路径 |
| 写前全量校验（D8） | 简历文件可能是珍贵的手工成果，不能被半成品覆盖 | 只在全部成功后才打开输出；已有测试验证非法输入不改写文件 |
| 静默覆盖默认 `resume.md`（D9/FR-11） | 命令行批处理可预期，无需交互 | 可通过 `--output` 指定其他路径；README 明示覆盖行为 |
| stdlib only + `src` 布局 | 运行时零依赖、易装；结构清晰 | `pyproject.toml` 配置 `pythonpath = ["src"]`，README 提供 `pip install -e .` 与 `PYTHONPATH=src` 两种方式 |

## 7. 安全与隐私

- 不访问网络；只读取指定 JSON、写指定输出；不执行输入中的代码。
- 不记录 / 上传用户资料；示例均为虚构数据。
- 仓库不含任何凭据；GitHub 推送凭据由 Git Credential Manager 保存在系统凭据管理器。

## 8. 跟踪关系

- 需求与验收：Issue #1、[requirements.md](requirements.md)、`prompt_contract.md`
- 实现：`src/resume_gen/{loader,renderer,cli}.py`；2026-12-27 新增本地 Web 界面 `src/resume_gen/web.py` + `web_assets/{index.html,style.css,app.js,favicon.svg,sample_profile.json}`
- 测试：`tests/` 共 12 个用例（原 8 个 CLI 用例 + 新增 `tests/test_web.py` 4 个 Web/API 用例），详见 [testing.md](testing.md)、根 `README.md`
- 过程：FlowKit 最终导出 [evidence/flowkit-final.json](evidence/flowkit-final.json)
