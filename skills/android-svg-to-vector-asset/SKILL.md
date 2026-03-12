---
name: android-svg-to-vector-asset
description: 在 Android 项目中将 SVG 自动转为 Vector Drawable 并放入 res/drawable，命名遵循内置规范；在 Flutter 项目中保持 SVG 原样使用。当导入 SVG 图标、从 Figma 还原 UI 需要矢量资源、用户手动拖入或添加 SVG 文件到项目时触发。支持 Figma 设计还原与手动 SVG 导入两种场景。
---

# Android SVG 转 Vector Asset

## 使用场景

- **Figma 还原 UI**：与 implement-design 等 skill 配合，将设计稿中导出的 SVG / 图标放入 Android 工程
- **手动导入 SVG**：用户将 SVG 文件拖入或添加到项目目录时，自动转为 Vector Drawable

两种场景均执行下方同一套决策树。

## 前置条件

- 当前工作区（或用户指定的目录）为项目根目录或 Android 模块根目录
- 已有待导入的 SVG 文件（本地路径或 Figma 导出）

## 决策树（必须执行）

收到 SVG 或需要导入矢量资源时，**按顺序**执行以下检测：

### 第 1 步：检测项目类型

1. 查看项目根目录是否存在 `pubspec.yaml`
2. 若存在，读取内容检查是否包含 `flutter:` 或 `sdk: flutter`
   - **是** → 判定为 **Flutter 工程**，跳转「Flutter 分支」
3. 查看项目根目录或子目录是否存在 `build.gradle` / `build.gradle.kts`，且存在 `app/` 或 `res/` 目录结构
   - **是** → 判定为 **Android 工程**，跳转「Android 分支」
4. 两者均不满足 → 提示用户当前项目类型无法识别，请确认

### 第 2 步（Android 分支）：SVG 转 Vector Drawable

**重要：使用第三方 CLI 工具执行转换，禁止大模型手动拼接 Vector Drawable XML，以节省 token 并提高转换速度和准确性。**

1. **读取命名规范**：打开 [references/RESOURCE_NAMING.md](references/RESOURCE_NAMING.md)，按其中规则确定输出文件名
2. **确保工具可用**：检查 `s2v`（svg2vectordrawable）是否已安装
   ```bash
   which s2v || npm install -g svg2vectordrawable
   ```
3. **执行转换**：使用 `s2v` 将 SVG 转为 Vector Drawable XML
   - 单文件转换：
     ```bash
     s2v -i <input.svg> -o <output.xml>
     ```
   - 批量转换（目录）：
     ```bash
     s2v -f <svg_input_dir> -o <xml_output_dir>
     ```
4. **重命名并移动**：按 RESOURCE_NAMING 规则重命名生成的 XML 文件，移动到 `app/src/main/res/drawable/`（或项目实际 res 路径）
5. **验证**：确认生成的 XML 文件存在且非空

#### 转换流程示例

```bash
# 1. 安装工具（仅首次）
npm install -g svg2vectordrawable

# 2. 单个 SVG 转换并直接输出到 res/drawable
s2v -i arrow-back.svg -o app/src/main/res/drawable/ic_arrow_back.xml

# 3. 批量转换：先转到临时目录，再按规则重命名移入 drawable
s2v -f ./svgs/ -o ./tmp_vectors/
# 然后按 RESOURCE_NAMING.md 规则逐个重命名并 mv 到 res/drawable/
```

#### 备选工具

若 `s2v` 不可用或安装失败，可按以下优先级使用替代方案：

| 优先级 | 工具 | 安装 | 用法 |
|--------|------|------|------|
| 1 | `s2v` (svg2vectordrawable) | `npm i -g svg2vectordrawable` | `s2v -i in.svg -o out.xml` |
| 2 | `vd-tool` | `npm i -g vd-tool`（需 Java 8+） | `vd-tool -c -in in.svg -out outdir/` |
| 3 | Android Studio | 已内置 | 右键 → New → Vector Asset → Local file |

### 第 2 步（Flutter 分支）：保持 SVG 原样

1. **不转换**：保留 SVG 文件原始格式
2. 将 SVG 放入 `assets/` 目录（或项目约定的资源目录）
3. 若项目使用 `flutter_svg`，可直接用 `SvgPicture.asset()` 引用
4. 确保 `pubspec.yaml` 的 `assets:` 段已声明对应路径

## 命名规则

资源命名的完整规则见 [references/RESOURCE_NAMING.md](references/RESOURCE_NAMING.md)。

核心要点：
- 文件名仅允许 `a-z`、`0-9`、`_`，扩展名 `.xml`
- 通用图标以 `ic_` 为前缀
- 优先遵循项目已有的 drawable 命名风格
- SVG 文件名中的连字符转下划线，大写转小写

## 注意事项

- 复杂 SVG（含渐变、滤镜、文字、裁剪蒙版等高级特性）可能无法完美转为 Vector Drawable，需手动调整或简化 SVG
- Android 5.0（API 21）以下需通过 `vectorDrawables.useSupportLibrary = true` + AppCompat 支持
- 若 SVG 含多色且项目使用 tint 着色方案，转换后可手动将 fillColor 统一为占位色（如 `#000000`），由代码端 tint 控制
