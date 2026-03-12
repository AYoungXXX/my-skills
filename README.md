# My Skills

个人 Agent Skills 合集，兼容 [Agent Skills](https://agentskills.io/) 规范，支持 Cursor、Claude Code、Codex、OpenCode 等 40+ 种编码 Agent。

## 安装

```bash
# GitHub 短路径（替换为你的用户名）
npx skills add your-username/my-skills

# 完整 URL
npx skills add https://github.com/your-username/my-skills

# 安装特定 skill
npx skills add your-username/my-skills --skill android-svg-to-vector-asset

# 全局安装
npx skills add your-username/my-skills -g

# 安装到指定 Agent
npx skills add your-username/my-skills --agent cursor
```

## 包含的 Skills

| Skill | 说明 |
|-------|------|
| [android-svg-to-vector-asset](skills/android-svg-to-vector-asset/) | 在 Android 项目中将导入的 SVG 自动转为 Vector Drawable，Flutter 项目保持 SVG 原样；支持 Figma 还原 UI 与手动拖入 SVG 两种场景 |

## Skill 目录结构

每个 skill 是 `skills/` 下的一个独立目录：

```
skills/
└── your-skill-name/
    ├── SKILL.md          # skill 主文件（必须）
    ├── scripts/          # 辅助脚本（可选）
    ├── references/       # 参考文档（可选）
    └── assets/           # 静态资源（可选）
```

`SKILL.md` 需要包含 YAML frontmatter：

```yaml
---
name: your-skill-name
description: 简要说明 skill 的功能和触发时机
---
```

## 创建新 Skill

```bash
# 方式一：使用 CLI 初始化
cd skills
npx skills init my-new-skill

# 方式二：手动创建
mkdir -p skills/my-new-skill
# 编辑 skills/my-new-skill/SKILL.md
```

详细指南请参考 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 协议

[MIT](LICENSE)
