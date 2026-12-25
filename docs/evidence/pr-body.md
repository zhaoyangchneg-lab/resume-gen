## 概要

实现 Markdown 简历生成器（issue #1）：读取 JSON 个人资料，生成排版整洁的 Markdown 简历，空栏目自动隐藏，经历按时间倒序，支持导出 `.md`，可在命令行直接运行。

Closes #1

## 实现

- **输入与校验**：加载 JSON 简历，字段类型/格式错误时报告精确字段路径（如 `experience[1].start`），以退出码 2 中止；写入前完成校验，不覆盖已有输出文件。
- **渲染**：生成 Markdown 简历，空栏目整节隐藏（不输出"暂无"或空标题）；日期校验 `YYYY-MM`，`end` 允许"至今"；无内容时写出空文件并退出 0。
- **排序**：教育 / 工作 / 项目经历按 `start` 稳定倒序，同月保持输入顺序。
- **命令行**：支持 `--input` / `--output`，默认输出 `resume.md`；仅传 `--input` 时静默覆盖默认文件；输出 UTF-8、LF 行尾、末尾恰一个换行。
- **工程与文档**：Python 3.12 标准库；`src/resume_gen/{loader,renderer,cli,__main__}.py`；`examples/` 三个虚构样例；`README.md`；`prompt_contract.md`（D1–D9 冻结决策）；`pyproject.toml`、`requirements.txt`、`.github/workflows/ci.yml`。

改动范围：19 files changed, 1033 insertions(+), 1 deletion(-)，7 个 Conventional Commits。

## 测试

自动化测试 8 个用例，覆盖：JSON 加载与字段路径报错、空栏目隐藏、经历稳定倒序、日期格式与"至今"、非法输入不写入/不覆盖、CLI 参数与默认输出、空内容输出、行尾与末尾换行。

本地运行（Windows，Python 3.12.14，pytest 9.2.0，2026-12-24）：

- `python -m pytest -q` → **8 passed in 0.03s**（全部通过）

CI：已添加 GitHub Actions 工作流，本 PR 上 Actions 运行结果：**成功**（[Python tests run #51555447575](https://github.com/zhaoyangchneg-lab/resume-gen/actions/runs/51555447575)，test 作业 success，`8 passed in 0.04s`，Python 3.12.16 / ubuntu-latest）。

## 人工验收

以下为本地实测记录（同环境，2026-12-24）：

- [x] 完整样例 `exit=0`，栏目顺序 姓名 → 信息行 → 摘要 → 教育 → 工作经历 → 项目
- [x] 工作经历顺序：云帆数据(2021-03) → 星河科技(2020-01) → 晨光软件(2020-01)，同月保持输入顺序
- [x] 最小样例 `exit=0`，仅输出"# 李娜"与邮箱行，无"暂无"、无空节标题
- [x] 非法日期样例 `exit=2`，stderr：`resume_gen: 输入错误: experience[1].start = "2023年3月"，期望格式 YYYY-MM`；已有 `keep.md` 内容仍为 `KEEP`，未被覆盖
- [x] `start=2023-13` → `exit=2`，报 `experience[1].start` 与 `YYYY-MM`，输出文件未创建
- [x] `end=2023-06-01` → `exit=2`，报 `education[0].end` 与 `YYYY-MM 或 至今`
- [x] 仅传 `--input` 且当前目录已有 `resume.md` → 被静默覆盖，`exit=0`，无交互提示
- [x] 输出为 LF 行尾（CRLF count=0），末尾恰一个换行
- [x] GitHub Actions 工作流运行通过：[run #51555447575](https://github.com/zhaoyangchneg-lab/resume-gen/actions/runs/51555447575)：test 作业 success，8 passed in 0.04s
- [x] PR 合并后主分支回归测试：同步 main 后本地 `8 passed in 0.04s`；合并后 main push CI [run #51555704545](https://github.com/zhaoyangchneg-lab/resume-gen/actions/runs/51555704545) success。

## AI 工作与贡献比例

- **AI（约 75%）**：生成需求分析与需求契约、原型提示词、约 9k 字开发指令与 PR 文案；AI 编程助手按指令编写代码、测试与文档初稿。
- **人工 / 操作者（约 25%）**：选题与需求确认、环境搭建、逐步审查 diff、核对契约与测试断言、按 Conventional Commits 分步提交并推送。
- **说明**：本机未安装 Copilot 扩展，开发指令由当前 AI 助手执行；仓库不含任何密钥。以上比例为估算值。

## 审查记录

- [代码审查记录（操作者复核）](https://github.com/zhaoyangchneg-lab/resume-gen/pull/2#pullrequestreview-6494114773)：结论通过，无阻塞问题；2 条非阻塞建议（OSError 文案、补输出路径不可写用例）记入后续迭代。

## 备注

分支 `feat/issue-1` 已推送至 GitHub；GitHub Actions 在该 PR 上运行成功（见上）。已于 2026-12-24T09:28:30Z 以 **Create a merge commit** 合并（merge commit `730eb56fd6807365bc4451678636af3332abc014`），Issue #1 于 09:28:31Z 自动关闭（closed / completed）。合并后 main 的 push CI run #51555704545 为 success。

