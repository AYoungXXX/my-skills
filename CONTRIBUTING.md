# 贡献指南

## 如何添加新 Skill

### 1. 创建目录

在 `skills/` 下创建新目录，名称使用小写字母和连字符：

```bash
mkdir -p skills/your-skill-name
```

### 2. 编写 SKILL.md

`SKILL.md` 是唯一必须的文件，格式如下：

```yaml
---
name: your-skill-name
description: 用第三人称描述 skill 的功能和触发时机。包含 WHAT（做什么）和 WHEN（什么时候用）。
---
```

**YAML frontmatter 规范：**

| 字段 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 唯一标识，小写字母+连字符，最长 64 字符 |
| `description` | 是 | 功能描述，用于 Agent 的 skill 发现和触发 |

**Body 部分应包含：**

- 使用场景说明
- 前置条件 / 依赖
- 详细操作步骤
- 注意事项

### 3. 添加辅助文件（可选）

```
skills/your-skill-name/
├── SKILL.md              # 必须
├── scripts/              # 辅助脚本
│   └── helper.py
├── references/           # 参考文档
│   └── api-reference.md
└── assets/               # 静态资源
    └── template.json
```

### 4. 编写技巧

- **description** 是触发 skill 的关键，需包含明确的触发词和使用场景
- SKILL.md body 控制在 500 行以内，复杂内容拆分到 `references/` 目录
- 使用渐进式信息披露：核心指令放 SKILL.md，详细参考放 `references/`
- 脚本放 `scripts/` 目录，确保有可执行权限和使用说明

### 5. 更新 README

在 `README.md` 的 Skills 列表中添加你的新 skill。

## 命名规范

- 目录名：小写字母 + 连字符（如 `chrome-webpage-scraper`）
- `name` 字段与目录名保持一致
- 避免过于宽泛的名称，要能体现 skill 的具体功能

## 本地测试

将 skill 目录软链接或复制到 `~/.cursor/skills/` 即可在 Cursor 中测试：

```bash
ln -s $(pwd)/skills/your-skill-name ~/.cursor/skills/your-skill-name
```

## 提交规范

- 每个 PR 只添加或修改一个 skill
- 提交信息格式：`feat: add <skill-name> skill` 或 `fix: update <skill-name>`
- 确保 SKILL.md 格式正确（YAML frontmatter + Markdown body）
