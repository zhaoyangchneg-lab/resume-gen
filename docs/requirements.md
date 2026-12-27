# 需求规格说明书与验收标准（resume_gen v0.1.0）

> 需求来源：FlowKit 阶段 1 的已确认需求契约（原文在 GitHub [Issue #1](https://github.com/zhaoyangchneg-lab/resume-gen/issues/1)），
> 以及开发前冻结在 [prompt_contract.md](../prompt_contract.md) 中的 D1–D9 决策。
> 原则：**先确认需求规格和验收标准，再设计、编码和测试；需求变化时更新规格。**

## 1. 背景与目标

求职者经常需要针对不同岗位维护简历。本项目提供一个命令行工具 `resume_gen`：读取一份 JSON 格式的个人资料，自动生成排版整洁、可直接提交的 Markdown 简历。重点不在业务复杂度，而在于把需求契约、版本管理、自动化测试与质量保障真实落地。

**一句话目标**：`JSON 个人资料 → 校验 → 稳定排序 / 渲染 → UTF-8 Markdown 文件`。

## 2. 范围

| 类别 | 内容 |
|---|---|
| **In（本期交付）** | 读取单个 JSON；隐藏空栏目；教育 / 工作 / 项目按 `start` 从新到旧稳定排序；严格 `YYYY-MM` 日期校验；输出统一格式的 Markdown；`--input` / `--output` 参数；出错时精确报告字段路径并非零退出且不写输出；默认静默覆盖 `resume.md` |
| **Out（明确不做）** | PDF / HTML 导出；样式模板；图片头像；多语言；多个输入文件合并；数据持久化（2026-12-27 应用户要求另增本地 Web 界面，见第 9 节变更记录） |

## 3. 用户与使用场景

- **用户**：需要在申请不同岗位时快速更新简历的个人用户，熟悉命令行即可。
- **主场景**：用户维护 `profile.json`，运行 `python -m resume_gen --input profile.json --output resume.md`，得到一份干净的 Markdown 简历。
- **缺失场景**：用户只填了姓名和邮箱，其余栏目为空 —— 对应栏目整节隐藏，不输出占位符“暂无”。
- **边界场景**：用户填了 `2023年3月`、`2023-13` 等非法日期 —— 工具报出具体条目与期望格式，不生成半成品、不覆盖已有简历。

## 4. 功能需求

| 编号 | 需求 | 说明 |
|---|---|---|
| FR-01 | 命令行入口 | `python -m resume_gen --input <file> [--output <file>]`；`--input` 必填；`--output` 默认 `resume.md`（当前目录）；不提供其它参数 |
| FR-02 | 读取 JSON | 读取 UTF-8（允许 BOM）JSON，顶层必须是对象；文件不存在、编码/语法错误、顶层非对象均走 stderr 并返回 2 |
| FR-03 | 类型校验 | 顶层 `name`/`title`/`summary` 为字符串或 `null`；`contact` 为对象或 `null`（仅识别 `email`/`phone`/`location` 且为字符串或 `null`）；`education`/`experience`/`projects` 为数组或 `null`，元素必须是对象 |
| FR-04 | 日期校验 | `start` 必须匹配 `^\d{4}-(0[1-9]\|1[0-2])$`；`end` 为空或同格式或精确字符串 `"至今"`；其它一律报错 |
| FR-05 | 条目与空值规则 | 条目内文本字段缺失只省略该字段；**完全为空**的条目（全部字段为 `null`/空串/纯空白/空数组/空对象）整条忽略且不校验；**非空条目**必须有合法 `start`；`highlights` 接受字符串数组或单个字符串，数组内 `null`/空串/纯空白项忽略 |
| FR-06 | 顶部信息 | `# {name}`（`name` 为空则省略）；顶部信息行按 `title, email, phone, location` 的顺序只取有值项，用 ` ｜ ` 连接 |
| FR-07 | 摘要与固定栏目 | 摘要原样输出（去除首尾空白）；固定节标题 `## 摘要`、`## 教育`、`## 工作经历`、`## 项目`；空节整节不输出，且不出现「暂无」 |
| FR-08 | 条目格式 | 教育：`### {school} · {degree} · {major}（{start} – {end}）`；工作：`### {company} · {role}（{start} – {end}）` + `- {highlight}`；项目：`### {name} · {role}（{start} – {end}）` + `- {highlight}`；缺失字段跳过，`end` 为空只写 `start`，`start` 与 `end` 之间用 ` – `（U+2013），括号用全角 `（）` |
| FR-09 | 稳定倒序 | 教育 / 工作 / 项目分别**先过滤空条目，再按 `start` 倒序稳定排序**；同月保持输入顺序；全部为空则该节不输出 |
| FR-10 | 写文件 | 校验与渲染全部完成后才打开输出文件；成功返回 0，写 UTF-8 / LF，非空结果末尾恰好一个 `\n`；没有任何可输出内容时写出空字符串文件并返回 0 |
| FR-11 | 默认覆盖 | 输出路径已存在时**直接覆盖**，无询问、无备份；仅传 `--input` 时覆盖当前目录的 `resume.md` |
| FR-12 | 错误契约 | stderr 每条一行：`resume_gen: 输入错误: <路径> = <值>，期望格式 <期望>`；可一次输出多条；任何输入类错误返回 2，且不创建、不覆盖输出文件 |

## 5. 输入数据规格

### 5.1 顶层字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | string \| null | 否 | 姓名；为空不输出 `# 姓名`，不报错 |
| `title` | string \| null | 否 | 求职意向 / 头衔，出现在信息行最前 |
| `contact` | object \| null | 否 | 仅识别 `email`、`phone`、`location`（均 string \| null）；其他键忽略 |
| `summary` | string \| null | 否 | 摘要正文，去除首尾空白；纯空白视为空 |
| `education` | array \| null | 否 | 教育经历条目数组，见 5.2 |
| `experience` | array \| null | 否 | 工作 / 实习经历条目数组，见 5.2 |
| `projects` | array \| null | 否 | 项目经历条目数组，见 5.2 |

未列出的顶层键按忽略处理。缺失的数组等同于空数组，缺失的 `contact` 等同于空对象。

### 5.2 条目字段

| 集合 | 字符串字段 | 日期字段 | 其它 |
|---|---|---|---|
| `education` | `school`、`degree`、`major` | `start`（必填）、`end`（可选） | 无 `highlights` 概念（忽略） |
| `experience` | `company`、`role` | `start`（必填）、`end`（可选） | `highlights`：字符串 / 字符串数组 / `null` |
| `projects` | `name`、`role` | `start`（必填）、`end`（可选） | `highlights`：字符串 / 字符串数组 / `null` |

示例（完整虚构样例见 `examples/profile_full.json`）：

```json
{
  "name": "张伟",
  "title": "后端工程师",
  "contact": {"email": "zhangwei@example.com", "phone": "138-0000-0000", "location": "上海"},
  "summary": "热爱工程实践的后端工程师，关注可测试、可维护的服务设计。",
  "education": [{"school": "华东师范大学", "degree": "本科", "major": "计算机科学与技术", "start": "2015-09", "end": "2019-06"}],
  "experience": [{"company": "云帆数据", "role": "高级后端工程师", "start": "2021-03", "end": "至今", "highlights": ["设计可观测性平台"]}],
  "projects": [{"name": "resume_gen", "role": "独立开发", "start": "2024-10", "end": "2024-11", "highlights": ["实现渲染与校验"]}]
}
```

### 5.3 输出样例（节选，实际输出见 README）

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

## 项目
### resume_gen · 独立开发（2024-10 – 2024-11）
- 实现 JSON 到 Markdown 的简历渲染与日期校验
```

## 6. 非功能需求

| 编号 | 需求 |
|---|---|
| NFR-01 | 运行时只依赖 Python 3.12 标准库；`pytest>=8.0` 仅为开发 / 测试依赖 |
| NFR-02 | 输出 UTF-8、LF 行尾、非空时末尾恰一个换行；结果具有确定性（相同输入得到相同输出） |
| NFR-03 | 不访问网络、不执行用户数据中的代码；仅做 JSON 解析与文本渲染 |
| NFR-04 | 校验与渲染分离、错误一次性收集，便于定位与测试；核心逻辑可离线单元测试 |
| NFR-05 | 可复现：同一份代码在本地与 GitHub Actions（Python 3.12）中运行结果一致 |

## 7. 已冻结的边界决策（D1–D9）

> 开发前在 `prompt_contract.md` 中定稿；完整原文与依据见该文件。它们是处理原始契约“未决事项”的最终口径。

| 编号 | 最终决策（摘要） |
|---|---|
| D1 | `start` 为 `YYYY-MM`（月份 01–12）；`end` 同格式或 `"至今"`，其它报错 |
| D2 | 排序键 `start` 倒序，稳定（同月按输入顺序） |
| D3 | `name` 为空不报错；全部为空时写空文件并退出 0 |
| D4 | `highlights` 接受字符串数组或单个字符串；其它类型报错；数组内空项忽略 |
| D5 | 条目必须为对象；完全为空条目整条忽略不校验；非空条目必须合法 `start`；其它字段缺失只省略；只有日期的条目仍输出标题行 |
| D6 | `contact` 只识别 `email`、`phone`、`location`，顺序固定；其它键忽略 |
| D7 | 错误输出格式固定，可多条一行一条；输入类错误退出码 2；成功 0 |
| D8 | 所有校验完成之后才渲染与写文件；任何错误不创建 / 不覆盖输出 |
| D9 | 节标题固定为 `## 摘要`、`## 教育`、`## 工作经历`、`## 项目` |

> 实现补充（不改变原契约，只收紧健壮性）：条目文本字段与 `contact` 中三个被识别的字段也做“字符串或 null”类型校验；`OSError`（如输出路径不可写）同样以退出码 2 结束。见代码评审的非阻塞建议。

## 8. 验收标准（Given-When-Then）与测试追踪

| # | Given（前置） | When（操作） | Then（期望） | 自动化用例 |
|---|---|---|---|---|
| AC-01 | 完整虚构样例 `examples/profile_full.json` | 执行 CLI 生成 Markdown | `# 张伟` → 信息行 → `## 摘要` → `## 教育` → `## 工作经历` → `## 项目` 的位置依次递增；首行是 `# 张伟`，第二行以“后端工程师”开头；文件以单个换行结尾 | `test_full_profile_section_order` |
| AC-02 | 三条工作经历 `start` 依次为 `2020-01`、`2021-03`、`2020-01`，用不同 `company` 区分 | 渲染并调用 `sort_by_start` | 顺序为 2021-03、2020-01（第一条）、2020-01（第二条）；同月保持输入顺序，不修改输入列表 | `test_stable_desc_sort` |
| AC-03 | `projects: []`、`summary: "   "` | 渲染 | 不含 `## 项目`、`## 摘要`、`暂无`；无任何可输出内容时结果为空字符串 | `test_hide_empty_sections` |
| AC-04 | 仅提供 `contact.email` | 渲染 | 顶部信息行就是该邮箱本身，没有多余 `｜`；无姓名时也是第一行 | `test_contact_single_email` |
| AC-05 | `experience[1].start = "2023年3月"` | `validate_profile` / 运行 CLI | 错误条目同时含 `experience[1].start` 与 `YYYY-MM`；CLI 退出码 2，stderr 有相同信息 | `test_invalid_start_report_path`、`test_cli_error_does_not_overwrite` |
| AC-06 | `start = "2023-13"`；`end = "2023-06-01"`；`end = "至今"` | 校验 | 前两者报错且含路径与 `YYYY-MM`；后者合法；多个错误同时上报 | `test_invalid_month_13` |
| AC-07 | 输出文件 `resume.md`（或指定 `--output`）已存在 | 不带 `--output` 运行 / 带非法输入运行 | 合法输入：退出码 0、静默覆盖为新内容、不调用 `input()`；非法输入：退出码 2、原文件内容逐字节不变、不会新建输出 | `test_cli_default_output_overwrites_silently`、`test_cli_error_does_not_overwrite` |

补充人工验收证据（2026-12-24 实测）：`start="2023-13"` 输出 `resume_gen: 输入错误: experience[1].start = "2023-13"，期望格式 YYYY-MM`；`end="2023-06-01"` 输出 `... education[0].end = "2023-06-01"，期望格式 YYYY-MM 或 至今`；输出文件 `CRLF count: 0`，末尾恰一个换行。详见 [testing.md](testing.md)。

## 9. 变更记录

| 日期 | 版本 | 变更 |
|---|---|---|
| 2026-12-24 | v1.0 | 需求想法 → 情景问答 → 需求契约，保存为 GitHub Issue #1 |
| 2026-12-24 | v1.1 | 开发前将未决事项冻结为 D1–D9，写入 `prompt_contract.md` 作为实现与测试的唯一口径；后续实现、评审、CI 均未改变功能范围 |
| 2026-12-27 | v1.2 | 应用户要求新增**本地 Web 界面** `python -m resume_gen.web`：提供编辑表单、实时预览、复制/下载与导入/导出；复用既有 `validate_profile` / `render`，**CLI 的 D1–D9 不受影响**。详见仓库根 `README.md` 的「网页界面」 |
