# 软件测试、质量保障与验收报告

> 对应：**个人大作业 任务一「软件测试」「质量保障」**、**任务二「软件测试与质量保障」**；同时是**团队大作业 任务 3「自动化测试」**的证据。
> 测试对象：`resume_gen` v0.1.0（`feat/issue-1`，PR #2 合并后的 `main`）。
>
> **2026-12-27 追加**：新增本地 Web 界面与 `tests/test_web.py` 4 个用例，当前 `pytest -q` 为 `12 passed`。下面第 2–7 节保留 2026-12-24 CLI 版本的原始测试报告。

## 1. 测试策略

| 层次 | 内容 | 工具 / 位置 |
|---|---|---|
| 单元测试（校验） | `loader` 的日期格式、错误路径、`end` 规则、多错误收集 | `tests/test_loader.py`（2 个用例） |
| 单元测试（渲染） | 栏目顺序、空栏目隐藏、仅邮箱信息行、稳定倒序 | `tests/test_renderer.py`（4 个用例） |
| CLI 行为测试 | 退出码、stderr、非法输入不覆盖已有输出、默认静默覆盖、无交互 | `tests/test_cli.py`（2 个用例） |
| 人工功能验收 | 用正常、缺失、边界三组虚构样例逐项走契约的 7 条验收标准 | 见本文件第 4 节与 README |
| 持续集成 | PR 与 push main 时在 `ubuntu-latest` + Python 3.12 上自动安装依赖并跑 `python -m pytest -q` | `.github/workflows/ci.yml` |
| 代码审查 | 按 Issue #1 与 D1–D9 逐项核对实现、测试断言、文档、仓库卫生 | PR #2 审查记录（见第 6 节） |

**原则**：测试不访问网络、不依赖当前工作目录之外的资源；CLI 测试全部用 `pytest` 的 `tmp_path` 与 `monkeypatch.chdir`；不使用 `skip` / `xfail`，不通过删除断言让测试“通过”。

## 2. 测试环境

| 环境 | 版本 / 配置 |
|---|---|
| 本地系统 | Windows（Git 2.56.1.windows.2） |
| 本地 Python | 3.12.14（项目 `.venv`） |
| 本地 pytest | 9.2.0 |
| CI 运行器 | GitHub Actions `ubuntu-latest`，`actions/setup-python@v5` 提供 Python 3.12.16 |
| CI 安装 | `python -m pip install -r requirements.txt pytest` 实际安装 `pytest 9.2.0`、`pluggy 1.7.0`、`iniconfig 2.3.1`、`packaging 26.4`、`pygments 2.21.1` |
| 运行时依赖 | 无（Python 3.12 标准库）；`requirements.txt` 仅 `pytest>=8.0` 开发依赖 |

本地复现命令（在 `resume-gen/` 根目录）：

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## 3. 测试用例清单（8 个，全部通过）

| 编号 | 测试文件 :: 用例 | 验收标准 | 输入 / 场景 | 关键断言（实际写在测试代码中） | 结果 |
|---|---|---|---|---|---|
| TC-01 | `test_renderer.py::test_full_profile_section_order` | AC-01 | 完整虚构样例 `examples/profile_full.json` | `# 张伟`、信息行、`## 摘要`、`## 教育`、`## 工作经历`、`## 项目` 的 `index()` 依次递增；`startswith("# 张伟\n后端工程师")`；结尾单个换行；教育 / 工作标题格式与一条 highlight 存在 | Pass |
| TC-02 | `test_renderer.py::test_stable_desc_sort` | AC-02 | 三条工作经历 `start = 2020-01 / 2021-03 / 2020-01`，`company = 星河科技 / 云帆数据 / 晨光软件` | `sort_by_start` 返回的新列表 `id` 顺序为 `[原 entries[1], entries[0], entries[2]]`（2021-03 最前，两条 2020-01 保持输入顺序）；入参未被修改；渲染文本中 `云帆数据` < `星河科技` < `晨光软件` | Pass |
| TC-03 | `test_renderer.py::test_hide_empty_sections` | AC-03 | 复制完整样例后 `projects=[]`、`summary="   "`；以及完全空输入 | 输出不含 `## 项目`、不含 `## 摘要`、不含 `暂无`；`render({}) == ""`；姓名空白 + 空数组 + 空对象 + `None` 的组合仍为 `""` | Pass |
| TC-04 | `test_renderer.py::test_contact_single_email` | AC-04 | `{"name":"李娜","contact":{"email":"lina@example.com"}}`；无姓名仅邮箱 | 第 2 行为 `lina@example.com` 且不含全角竖线 `｜`；无姓名时整个输出就是 `lina@example.com\n` | Pass |
| TC-05 | `test_loader.py::test_invalid_start_report_path` | AC-05 | 完整样例的 `experience[1].start` 改为 `"2023年3月"` | `pytest.raises(ValidationError)`；`errors` 中存在同时含 `experience[1].start` 与 `YYYY-MM` 的条目；所有 error 以 `resume_gen: 输入错误: ` 开头 | Pass |
| TC-06 | `test_loader.py::test_invalid_month_13` | AC-06 | `start="2023-13"`；`education[0].end="2023-06-01"`；`end="至今"`；同时包含多个错误 | 前两者分别报含 `experience[1].start` / `education[0].end` 与 `YYYY-MM` 的错误；`"至今"` 通过并返回原对象；同一输入能同时收集两个字段错误 | Pass |
| TC-07 | `test_cli.py::test_cli_error_does_not_overwrite` | AC-05 / AC-07 | 非法 JSON 写临时输入；已有输出内容 `KEEP\n`；另测输出不存在 | `main([...]) == 2`；`capsys` 的 stderr 含 `experience[1].start` 与 `YYYY-MM`；已有输出文件逐字符仍为 `KEEP\n`；新输出路径不会被创建 | Pass |
| TC-08 | `test_cli.py::test_cli_default_output_overwrites_silently` | AC-07 | `monkeypatch.chdir(tmp_path)`；先写 `resume.md = "OLD CONTENT\n"`；仅传 `--input`；把 `builtins.input` 换成抛 `AssertionError` 的桩 | 返回 0；stdout 与 stderr 都为空；`resume.md` 被覆盖为 `render(full)` 的结果；不调用 `input` | Pass |

### 3.1 本地实际输出

安装完成后（2026-12-24，实现阶段）：

```text
$ .\.venv\Scripts\python.exe -m pytest -q
........                                                                 [100%]
8 passed in 0.03s
```

PR 合并后同步 `main` 的回归（2026-12-24）：

```text
$ .\.venv\Scripts\python.exe -m pytest -q
........                                                                 [100%]
8 passed in 0.04s
```

原始输出文件：`docs/evidence/pytest-local.txt`。

## 4. 人工功能验收（7 条 Given-When-Then，实际执行）

测试命令在 `resume-gen/` 根目录执行；`PYTHONPATH=src`（或已 `pip install -e .`）。

| 验收项 | 执行的命令 / 输入 | 期望 | 实际结果（2026-12-24） |
|---|---|---|---|
| AC-01 完整资料栏目顺序 | `python -m resume_gen --input examples/profile_full.json --output .../out1.md` | exit 0；姓名 → 信息行 → 摘要 → 教育 → 工作经历 → 项目 | exit 0；实际输出顺序正确，见 `design.md` 第 5.2 节实录 |
| AC-02 稳定倒序 | 同上完整样例，`grep '^### ' out2.md` | 2021-03 在前，两条 2020-01 按输入顺序 | 实际标题顺序：云帆数据（2021-03）→ 星河科技（2020-01）→ 晨光软件（2020-01）✅ |
| AC-03 隐藏空栏目 | `--input examples/profile_minimal.json` | 无 `## 摘要`、`## 项目`、无“暂无” | exit 0；输出仅 `# 李娜` 与 `lina@example.com`；“暂无”计数 0 ✅ |
| AC-04 仅邮箱信息行 | 最小样例 | 顶部信息行就是 `lina@example.com`，无多余 `｜` | 第 2 行即邮箱，无 `｜` ✅ |
| AC-05 非法开始日期 + 不覆盖 | `--input examples/profile_invalid_date.json --output keep.md`（`keep.md` 原为 `KEEP`） | exit 2；stderr 含 `experience[1].start` 与 `YYYY-MM`；文件内容不变 | exit 2；`resume_gen: 输入错误: experience[1].start = "2023年3月"，期望格式 YYYY-MM`；`keep.md` 仍为 `KEEP` ✅ |
| AC-06 非法月份 / 截止日期 | `start=2023-13`；`end=2023-06-01`；`end=至今` | 前两者 exit 2 并报字段路径；`至今` 合法 | `2023-13`：exit 2，报 `experience[1].start` 与 `YYYY-MM`，输出文件未创建；`2023-06-01`：exit 2，报 `education[0].end` 与 `YYYY-MM 或 至今` ✅ |
| AC-07 默认输出静默覆盖 | 在已有 `OLD` 的 `resume.md` 目录中仅传 `--input` 运行 | exit 0，被覆盖，无交互 | exit 0；第一行 `# 张伟`；无询问；文件大小 866 字节（完整样例结果）✅ |
| 格式补充 | 读取 `out1.md` 原始字节 | UTF-8 / LF，末尾单个换行 | `CRLF count: 0`，`LF count: 25`，`ends with single LF: True` ✅ |

## 5. 持续集成（CI）真实运行记录

工作流：`.github/workflows/ci.yml`，名称 `Python tests`。

```yaml
name: Python tests
on:
  pull_request:
    branches: [main]
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: python -m pip install -r requirements.txt pytest
      - run: python -m pytest -q
```

| 事件 | Run ID（离线/线上） | 触发提交 | 状态 | 关键结果 |
|---|---|---|---|---|
| `pull_request`（PR #2 打开/更新，历史，离线保留） | `51555447575` | `d867315`（feat/issue-1 头） | **completed / success**（2026-12-24T09:27:16Z） | Job `test` success；步骤 `Run python -m pytest -q` success，`8 passed in 0.04s`；Python 3.12.16 |
| `push`（PR #2 合并后的 main，历史，离线保留） | `51555704545` | `730eb56`（merge commit） | **completed / success** | Job `test` success；5 个运行步骤全部 success |
| `push`（2026-12-25 重建仓库后的 main，当前线上） | [51735410529](https://github.com/zhaoyangchneg-lab/resume-gen/actions/runs/51735410529) | `43e31f5` | **completed / success** | Job `test` success；工作流 `.github/workflows/ci.yml` 自动运行通过 |

PR 运行的 pytest 步骤原始输出（来自 GitHub Actions 日志下载，已去掉时间戳/ANSI）：

```text
##[group]Run python -m pytest -q
python -m pytest -q
...
........                                                                 [100%]
8 passed in 0.04s
```

日志与状态证据：`docs/evidence/pytest-ci-pr.txt`、`docs/evidence/github-final-state.json`；本地保留的完整日志包在 `flowkit-trial/ci-logs/`（不属于仓库发布内容）。

**自动化规则**：PR 重新推送提交会重新触发 PR 工作流；合并到 main 会触发 main 工作流。只有在最新 CI 通过后才允许合并（本次实际：PR success → 人工审查 → merge commit → main success）。

## 6. 代码审查、缺陷与处理结果

### 6.1 代码审查

审查对象：`feat/issue-1` @ `d867315`（相对 `main` 的 7 个提交、19 个文件）。
审查记录：原 GitHub Review id `6494114773`（事件 `COMMENTED`；原 PR 页面已随仓库重建失效，不再保留旧链接）。离线原文见 `docs/evidence/code-review.md`。

审查结论：**通过，无阻塞问题**。逐项核对：

- [x] `loader.py`：顶层类型、日期 D1、空条目豁免 D5、`highlights` D4、多错误收集、错误路径精确到 `experience[1].start`；
- [x] `renderer.py`：栏目顺序、空节隐藏、信息行分隔符 U+FF5C、日期范围 U+2013、全角括号、三组经历稳定倒序、纯日期条目标题退化；
- [x] `cli.py`：写前校验 D8、退出码 0/2、默认静默覆盖、不进行交互；
- [x] `tests/`：8 个用例对应 7 条验收标准，无 skip/xfail，无删断言；
- [x] 文档与仓库卫生：README / prompt_contract、`.gitattributes` LF、`.gitignore`、无密钥；
- [x] 偏差已披露：无效 `tar -N ''` 行已剔除；无 Copilot 扩展，实际由当前 AI 助手按同一指令实施并由操作者审核提交。

完整审查正文：`docs/evidence/code-review.md`。

### 6.2 非阻塞建议（处理结果：记入后续迭代，不阻塞本次合并）

| 编号 | 审查意见 | 严重度 | 处理结果 |
|---|---|---|---|
| RV-01 | `cli.py` 捕获 `OSError` 时也打印「输入错误」前缀；若实际是输出路径不可写，文案可更精确为「输出错误」 | 非阻塞（语义/可读性） | 记录在审查与 `docs/evidence/code-review.md`，留待后续迭代；本次不改以避免引入与契约无关的变更 |
| RV-02 | 后续可补一个 CLI 用例覆盖“输出路径不可写” | 非阻塞（覆盖增强） | 同上记入后续 |

### 6.3 过程中的异常 / 缺陷与验证

| 编号 | 现象 | 性质 | 处理与验证 |
|---|---|---|---|
| INC-01 | FlowKit 服务器约 16:44—16:53 不可达：点击「生成原型提示词」页面提示 `Failed to fetch`，curl 返回空响应 | 外部工具可用性（非产品缺陷） | 未伪造结果；等待网站恢复（HTTP 200）后重试成功生成原型提示词；此前已导出的阶段记录保存在 `flowkit-trial/` |
| INC-02 | AI 生成的开发指令第 7 节含无关命令 `tar -N '' 2>/dev/null \|\| true  # 忽略` | AI 输出噪声（幻觉类） | 不执行、不写入 README；以 `prompt_contract.md` D1–D9 与 Issue #1 验收标准为唯一实现依据，测试锁定行为；在反思与审查中记录 |
| INC-03 | Windows 上 Git 默认 `autocrlf` 可能把源码换成 CRLF | 环境风险 | 仓库 `.gitattributes` 强制 LF，仓库级 `core.autocrlf=false`；输出文件实际 `CRLF count: 0`，末尾单个换行 |
| INC-04 | Git 推送时本机 DNS 解析偶发超时 | 环境网络 | 仓库级 `http.curloptResolve` 指定可达 IP 后 `git fetch/push` 成功；不影响仓库内容与 CI |
| INC-05 | 修改 FlowKit 仓库字段会按工具设计重置阶段完成标记 | 工具行为 | 按流程逐阶段重新确认（勾选人工确认并点击确认）；最终导出 `done0…done4=true` |

**缺陷结论**：产品代码与契约相关的缺陷为 0 个阻塞项；2 条非阻塞审查建议作为后续改进记录；INC-01/03/04 是工具 / 环境问题，均已处理；INC-02 是 AI 生成文本的问题，未进入产品代码或交付命令。

## 7. 验收结论

| 维度 | 结论 |
|---|---|
| 功能完整性 | 7 条 GWT 验收标准、11 条功能需求均实现；正常 / 缺失 / 边界样例通过 |
| 自动化测试 | 8 个 pytest 用例全部通过（本地 0.03s—0.04s；CI 0.04s） |
| CI / 质量门禁 | PR 与 main push 两次 GitHub Actions 运行均 success |
| 代码审查 | 通过，无阻塞问题；2 条建议有记录和后续处理安排 |
| 需求闭环 | `Closes #1` 随 PR #2 合并自动关闭 Issue #1（closed / completed） |
| 交付可用性 | main 上可运行；README 提供安装、启动、测试与人工验收命令 |
