# Android Vector Drawable 资源命名规则

本文档供 Agent / 大模型在生成或重命名 Vector Drawable 文件时参考。

## 基本约束

- 文件名**仅允许**：小写字母 `a-z`、数字 `0-9`、下划线 `_`
- **禁止**使用空格、连字符 `-`、大写字母或其他特殊字符
- 文件扩展名固定为 `.xml`

## 推荐命名格式

```
<prefix>_<name>.xml
```

常用前缀及适用场景：

| 前缀 | 适用场景 | 示例 |
|------|---------|------|
| `ic_` | 通用图标（最常用） | `ic_arrow_back.xml` |
| `ic_launcher_` | 启动器图标 | `ic_launcher_foreground.xml` |
| `ic_menu_` | 菜单 / Action Bar 图标 | `ic_menu_settings.xml` |
| `ic_tab_` | 底部导航 / Tab 图标 | `ic_tab_home.xml` |
| `ic_dialog_` | 对话框图标 | `ic_dialog_warning.xml` |
| `ic_stat_` | 通知栏图标 | `ic_stat_notification.xml` |
| `bg_` | 背景类矢量图 | `bg_gradient_card.xml` |
| `img_` | 插图 / 装饰性矢量图 | `img_empty_state.xml` |

## 完整命名示例

带颜色与尺寸后缀（可选，视项目约定而定）：

```
ic_<name>_<color>_<size>.xml
```

| 示例 | 说明 |
|------|------|
| `ic_arrow_back_black_24dp.xml` | 24dp 黑色返回箭头 |
| `ic_close_white_24dp.xml` | 24dp 白色关闭图标 |
| `ic_search_gray_48dp.xml` | 48dp 灰色搜索图标 |

> 若项目统一使用 tint 着色而非内嵌颜色，可省略 `_<color>` 部分，只保留 `ic_<name>.xml` 或 `ic_<name>_<size>.xml`。

## 输出路径

- 默认放入：`app/src/main/res/drawable/`
- 若项目存在多模块或自定义 res 路径，应放入对应模块的 `res/drawable/` 目录

## 优先级规则

1. **优先遵循项目已有命名风格** — 先扫描 `res/drawable/` 中已有文件，跟随其命名模式
2. 若项目无明确约定，使用上述推荐格式
3. 从 SVG 文件名推导时，将连字符 `-` 替换为下划线 `_`，大写转小写，移除非法字符

## 从 SVG 文件名转换示例

| 原始 SVG 文件名 | 转换后 Vector Drawable 文件名 |
|----------------|-------------------------------|
| `arrow-back.svg` | `ic_arrow_back.xml` |
| `Arrow Back.svg` | `ic_arrow_back.xml` |
| `ic_close_24dp.svg` | `ic_close_24dp.xml`（已符合规范，保留原名） |
| `HomeIcon.svg` | `ic_home.xml` |
| `bg-gradient.svg` | `bg_gradient.xml` |
