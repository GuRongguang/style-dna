# Style-DNA

把一位作者的历史文章蒸馏成一个**只含语言层**的写作技能：用词、句法、分句节奏、标点、段内走法。产物不是语料库，是一个装好即用的技能。

本项目是 [`writing-dna-skill`](https://github.com/larashero3-dotcom/writing-dna-skill) 的派生版本，基于 commit `1335568` 改写。

> **目录现状**：根目录就是 `style-dna` 本体（默认版，工序为「先按文风写 → 最后去 AI 味」）。修改前的旧版与另外两个工序变体都已移入 `_backup/`，不再随根目录分发。

## 与原项目的区别

原项目蒸馏六个层次（语言、结构、选题、素材、认知框架、视觉），产物是一个语料库目录。本项目只保留第一层，产物改为独立技能。

| 项 | writing-dna-skill | Style-DNA |
| - | - | - |
| 分析层次 | L1-L6 六层 | 只做 L1 |
| 产物形态 | 语料库目录（raw/ + _meta/ + 5 份 md） | 独立技能 `style-<id>/` |
| 原文与元数据 | 保留 | 不保留，改按文体分块的连续文段 |
| 语感样本 | 每次写作前读 5 篇原文 | 每种文体若干段 220-300 字 + 1 段 450-500 字 |
| 整合文档 | Writing-DNA.md（≤4000 字总纲） | Writing-DNA.md（便携卡） |
| 度量 | 人工整理 | 脚本 `check_style.py` 出数，写作时反复跑 |
| 去 AI 味 | 同级的独立子技能 | 内嵌到产物 `references/less-ai-tone.md` |
| 语言 | 中英双语模板 | 只做中文 |

只做 L1 的理由：语言层可以统计、可以校验、可以摘样本；结构层与认知层依赖深度阅读和判断，结论主观，混在一起会拉低语言层的精度。

## 三个工序版本

同一套蒸馏流程，三种工序顺序。仓库只发布默认版；另外两个变体与修改前的旧版留在本机 `_backup/`，不入库。

| 版本 | 位置 | 产物里装不装 `less-ai-tone` | 写作顺序 |
| - | - | - | - |
| **`style-dna`**（默认） | 本仓库 | 装 | 定文体 → 按文风写并量偏差 → 最后清 AI 痕迹 |
| `style-dna-dehumanize` | 本地存档，不入库 | 不装 | 定文体 → 直接按文风写，只靠反面清单与测量回路收 |
| `style-dna-humanizefirst` | 本地存档，不入库 | 装 | 定文体 → 写干净稿 → 最后改成文风 |

存档的两份都是完整可安装的技能目录，需要时整目录拷到技能目录即可，但**不要与默认版同时启用**，三者的触发词高度重叠。`_backup/v0/` 是这些修改之前的原始版本，只作回溯用，不含指标卡与 `scripts/`。

## 目录

```text
style-dna/
├── SKILL.md                        主入口：5 步蒸馏流程 + 产物规范 + 验收
├── references/
│   ├── l1-rubric.md                句/分句口径、统计项、3 篇法则、置信度分档
│   └── skill-conventions.md        技能 frontmatter 规则、落地路径
├── scripts/
│   ├── check_style.py              句长/分句长/段长/标点/回避词，带目标比对
│   └── check_reference.py          reference.md 的分区配额校验
├── assets/                         生成产物时复制填空的骨架
│   ├── product-skill.md            产物 SKILL.md 骨架
│   ├── Style.md                    产物规则骨架（九节 + 指标卡）
│   ├── reference.md                产物语感样本骨架（含 C 区配额）
│   ├── Writing-DNA.md              产物便携卡骨架
│   └── less-ai-tone.md             去 AI 痕迹规则
├── LICENSE
└── NOTICE
```

仓库只含上表这一份技能：`SKILL.md`、`assets/`、`references/`、`scripts/`、`README.md`、`LICENSE`、`NOTICE`。维护用的构建链（骨架 + 生成脚本 + 生成结果）与 `_backup/` 都在本机，已列入 `.gitignore`，不进仓库。

## 安装

放到宿主的用户级技能目录：

- WorkBuddy / CodeBuddy：`~/.workbuddy/skills/style-dna/`
- Claude Code：`~/.claude/skills/style-dna/`

装好后需重开会话，技能列表才会刷新。

## 准备什么

用这个技能不需要写提示词模板，但需要你先备好语料。缺哪一项都会卡住，技能会先问再动手。

| 要给的 | 具体要求 | 缺了会怎样 |
| - | - | - |
| 原文 | 同一作者的文章，放进一个目录，纯文本 `.txt` / `.md`。PDF、图片、截图先转成文字，扫描件与截图里的字要剔除 | 无法统计，技能会停下来要文件 |
| 篇数与体裁 | 15 篇以上、3 种以上体裁、跨度 1 年以上，产物置信度才是「高」；5-14 篇为「中」；少于 5 篇只能标「低」；不足 3 篇会在回复开头声明「这不是风格模型，是单篇仿写参考」 | 篇数不够仍能出技能，但规则大量标 `（n=2，低）`，仿写效果明显变弱 |
| 作者 ID 与显示名 | 英文 ID 全小写、只用字母数字和连字符（目录名是 `style-<id>`）；中文原名或笔名写进技能描述 | 技能无法命名，无法安装 |
| 权利确认 | `reference.md` 会摘原文的句子与段落，需要你先确认有权处理与摘录 | 侵权风险由使用者承担 |
| 目标文体（可选） | 你打算用这个技能写什么：讲演、评论、公文、随笔。影响 `Style.md` 的适用文体表和 `reference.md` 的样本配额 | 技能按语料实际分布自行分块，可能没覆盖你要写的体裁 |

不建议提供的东西：文章的结构大纲、选题清单、观点摘要。本技能只做语言层，这些信息会被明确排除在外。

## 使用

说「把这些文章蒸馏成 XX 的语言风格技能」「做一个 XX 文风的 skill」，触发后走五步：

1. 确认作者英文 ID 与显示名
2. 按文体清点篇数，用 `check_style.py --corpus` 出句长与分句长
3. 写 `Style.md`（九节 + 指标卡，正文 600-3000 字，以 `assets/Style.md` 文件头为准），标注「基于 N 篇 + 置信度」
4. 摘 `reference.md`：A/B/D/E 按条数，C 区按文体分块选段
5. 生成 `style-<id>/` 并落地，跑验收

产物结构：

```text
style-<id>/
├── SKILL.md
├── Style.md
├── reference.md
├── Writing-DNA.md
├── scripts/
│   └── check_style.py
├── references/
│   └── less-ai-tone.md
├── LICENSE
└── NOTICE
```

## 产物怎么用

装载后的技能会先判断文体：请求落在蒸馏范围内就写，不在就先说明「没有这类样本、效果可能受限」，再选最接近的一档。写作时跑 `python scripts/check_style.py 稿子.md --style Style.md`，照偏差表改。

分句长优先于句长——句长能靠加逗号伪造，分句长伪造不了。

## 不做什么

- 不分析文章结构、选题逻辑、素材策略、认知框架、视觉风格
- 不保留原文语料与元数据
- 不冒充作者本人，不声称新稿由其撰写
- 不搬用原文的观点、事实、案例、数字

## 使用边界

- 分析对象若为付费文章、私密内容或非公开材料，请先确认你有处理和存储权限
- **注意蒸馏产物的著作权风险**：`style-<作者>/` 里的 `reference.md` 摘录的是作者原文的句子与段落，属于受著作权保护的表达，公开分发这类样本存在被认定为侵权的风险。风险高低取决于作者是否已授权、摘录占原文的比例、是否用于营利、是否影响原作市场，需自行评估并在必要时取得许可
- 输出用于公开发布时，建议标注这是风格参考写作，而非原作者作品

## 许可

本项目沿用原项目的 [PolyForm Noncommercial License 1.0.0](LICENSE)，**不是开源许可**，仅授权非商业用途。

- 允许：个人学习、研究、非商业项目中使用、修改和分发
- 需要另行授权：商业产品、付费服务、营利性组织的业务，包括集成到 Agent 产品
- 本许可不授予转授权权利，因此本仓库不能改为 MIT、Apache 等其他许可

`assets/less-ai-tone.md` 同步自原项目的 `skills/lieflat-less-ai-tone/`，适用同一许可。修改后再分发时，须随附 `LICENSE` 与 `NOTICE`。

商业授权见 [lieflat.work · Writing DNA](https://lieflat.work/skills/writing-dna/#pricing)。

```text
Required Notice: Copyright (c) 2026 larashero3-dotcom
Modifications Copyright (c) 2026 GuRongguang
```
