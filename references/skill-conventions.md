# 技能制作规范（产物用）

生成 `style-<id>` 时按本文件校验收尾。只保留下面的条目，其余"最佳实践"不必遵守。

## 一、frontmatter

必填两项，其余可选：

```yaml
---
name: style-<id>
description: 一行，说明能力与触发条件
agent_created: true
---
```

规则：

- 首行必须是 `---`，前后各一行，不能有空行或注释
- **换行必须是 LF**。Windows 上存成 CRLF 后，部分校验器的 `^---\n` 正则匹配失败，会报 `Invalid frontmatter format`
- `name` 用正则 `^[a-z0-9-]+$`：小写字母、数字、连字符。不得以 `-` 开头或结尾，不得出现 `--`
- `name` 与目录名必须完全一致（有的校验器不检查，但有两个产品读的是目录名，不一致时会话里显示成另一个名字）

## 二、description 怎么写

- **单行写完，不用 `>-` 折叠**。部分宿主只取 frontmatter 首行，多行块会被截断成半句
- 第三人称："用……写作"、"当用户要求……时使用"，不写"你可以用这个技能"
- 一句话里同时包含：能做什么 + 什么情况下触发。触发条件写到用户原话级别，如"改成 XX 的语感"
- 不含 `<` `>`，校验器会直接判失败（HTML 标签和箭头都算）
- 长度控制在 300 字内。超了会被宿主按字符预算截断，触发词要放前半句
- 三个版本并存时，description 要写清工序差异（"先去 AI 味"还是"最后去 AI 味"），否则三个技能会互相抢触发

## 三、agent_created 字段

本机（WorkBuddy）需要它：没有这一行，`skill_manage` 会拒绝修改或删除该技能，提示 `was not created by the model`。

但 Anthropic 系校验器（`quick_validate.py` 的 `ALLOWED_PROPERTIES`）只允许 `name`、`description`、`license`、`allowed-tools`、`metadata`、`compatibility`，多写 `agent_created` 会报：

```text
Unexpected key(s) in SKILL.md frontmatter: agent_created
Allowed properties are: name, description, license, allowed-tools, metadata, compatibility
```

**处理步骤**：把该行删掉即可，不影响运行。删掉后失去的是自助管理能力，不是技能功能。

这是两个宿主的标准不一致，不是写错了。迁移前删一行，不要改写字段名（写成 `agent-created` 在本机无效）。

## 四、目录与文件

固定这几个文件，不增不减：

```text
style-<id>/
├── SKILL.md
├── style.md
├── reference.md
├── Writing-DNA.md
├── scripts/
│   └── check_style.py
├── LICENSE
└── NOTICE
```

装 `less-ai-tone` 的版本另加 `references/less-ai-tone.md`；不装的版本不要留空的 `references/` 目录。

- `SKILL.md` 是唯一入口，别在目录里加 README、CHANGELOG、示例目录
- 产物内引用一律写相对路径：`style.md`、`reference.md`、`scripts/check_style.py`、`references/less-ai-tone.md`
- 不写 `../` 越出技能目录的路径
- `LICENSE` 与 `NOTICE` 是许可义务，不是可选项。`NOTICE` 必须含 `Required Notice:` 开头的行

## 五、正文写法

用祈使句，不用第二人称。写"先读 style.md"，不写"你应该先读 style.md"。

四段必须有：

1. 何时使用（含不适用的情形与文体判断）
2. 步骤或必读清单
3. 边界与常见失误
4. 自检项

自检项必须可执行：数得出来、跑得出来、搜得出来。写"抽 5 句判断占比"不算可执行。

正文控制在 5000 字以内。展开的细则才放 `references/`。

## 六、跨 harness 差异

| 项 | WorkBuddy / CodeBuddy | Claude Code | 写法建议 |
| - | - | - | - |
| 技能目录 | `~/.workbuddy/skills/` | `~/.claude/skills/` | 写入前问用户，或默认前者并说明 |
| frontmatter 严格度 | 宽松，无字段白名单 | 严格，有白名单 | 只写 name + description 最安全 |
| `agent_created` | 必需（自助管理用） | 不支持 | 迁移时删该行 |
| 换行 | 都能读 | 校验器不容 CRLF | 统一 LF |
| 资源目录语义 | `references/` `assets/` `scripts/` | 同 | 不使用 `templates/` 等自定义层 |
| 脚本执行 | 可跑 `python` | 同 | 脚本只用标准库，不装依赖 |

## 七、落地

默认写到当前宿主的用户级技能目录：

- WorkBuddy / CodeBuddy：`~/.workbuddy/skills/style-<id>/`
- Claude Code：`~/.claude/skills/style-<id>/`

不确定宿主时先问用户，不要猜。目录已存在时不要静默覆盖，先比对旧 `style.md` 与新稿再决定。

写入后当前会话的技能列表不会热更新，要提示用户重开会话才会出现。

## 八、交付前自检

- [ ] 首行是 `---`，文件为 LF 换行
- [ ] `name` 与目录名一致，全小写、无 `--`、首尾无 `-`
- [ ] `description` 单行、第三人称、含触发条件、无 `<>`
- [ ] `{{id}}`、`{{作者名}}` 占位符已全部替换，文件里搜不到 `{{`
- [ ] 文件齐全，`scripts/check_style.py` 在位并能跑出结果
- [ ] `LICENSE` 与 `NOTICE` 在位，`NOTICE` 两行齐全
- [ ] 三处内部引用都能打开
- [ ] 正文含四段：何时使用（含文体判断） / 必读或步骤 / 边界 / 自检
