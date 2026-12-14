---
name: maas-colors
description: |
  MaaS 控制台（maas-ui，Vue 3 + ant-design-vue）的文字颜色规范：四档文字色、状态色和链接色、每类模块用哪一档、改动范围、常见坑，以及检查和实测文字颜色的脚本。新建页面、改文字颜色、排查"这页的说明 / 表头 / 指标名和别的页颜色不一样"时使用。

  Triggers when user mentions:
  - "文字颜色" / "颜色规范" / "颜色不一致" / "灰色不统一"
  - "maas-text" / "text-secondary" / "text-tertiary" / "深色模式文字"
  - "text color tokens" in maas-ui
---

# MaaS 控制台文字颜色规范

文字颜色只用 **四档灰 + 三个状态色 + 一个链接色**，全部引用 CSS 变量，不写死色值。变量在浅色、深色模式和各套主题预设下自动切换，页面里不需要再写 `html.dark` 的文字颜色。

## 安装

把整个 `maas-colors` 文件夹放到下面任一位置（文件夹名必须是 `maas-colors`）：

- 只给 maas-ui 项目用：`maas-ui/.opencode/skills/maas-colors/`（Claude Code 用 `maas-ui/.claude/skills/maas-colors/`）
- 所有项目都能用：`~/.config/opencode/skills/maas-colors/`（Claude Code 用 `~/.claude/skills/maas-colors/`）

不用 AI 工具的同事直接读这份文档、跑 `scripts/` 里的两个脚本即可。

## 变量

定义在 `src/styles/tokens.css`，主题预设在 `theme-presets.css` 里覆盖前三档。

| 变量 | 浅色 | 深色 | 用途 |
|---|---|---|---|
| `--maas-text` | #0f172a | #f8fafc | 主文字 |
| `--maas-text-secondary` | #475569 | #e2e8f0 | 次要文字 |
| `--maas-text-tertiary` | #526174 | #94a3b8 | 辅助文字 |
| `--maas-text-note` | 约 #677485 | 约 #7e8aa0 | 统计卡数字下方的注释（由 tertiary 调浅一级得出） |
| `--maas-text-disabled` | #8a94a3 | #64748b | 占位符、禁用态 |
| `--maas-text-success` | #4d7c0f | #a3e635 | 成功、正常、健康 |
| `--maas-text-warning` | #a16207 | #d4a72c | 警告、降级 |
| `--maas-text-danger` | #dc2626 | #f87171 | 错误、失败、必填星号、校验提示 |
| `--maas-text-link` | #3f6212 | #d9f99d | 文字链接、链接样式按钮 |

## 每类模块用哪一档

| 角色 | 颜色 |
|---|---|
| 页面标题、卡片 / 分区 / 弹窗标题 | `--maas-text` |
| 正文、表格单元格、名称、数值、表单值、统计数字 | `--maas-text` |
| 选中的菜单项、选中的 Tab | `--maas-text`（或保留品牌选中样式） |
| 统计卡指标名（大数字上方的名称） | `--maas-text-secondary` |
| 表单 / 筛选字段名、设置项名称 | `--maas-text-secondary` |
| 未选中的侧边栏菜单项、面包屑当前项 | `--maas-text-secondary` |
| 页面副标题、卡片说明、提示、帮助文字 | `--maas-text-tertiary` |
| 表头 | `--maas-text-tertiary` |
| 时间戳、ID、单位、脚注、计数、图例 | `--maas-text-tertiary` |
| 空状态文字、未选中的 Tab / 分段项 | `--maas-text-tertiary` |
| 统计卡大数字下方的注释、对比值、单位（如"预估金额，实际金额以出账为准""较昨日 —"） | `--maas-text-note` |
| 侧边栏分组标题（控制台、接入与日志…） | `--maas-text-note` |
| 输入框占位符、禁用的按钮和选项 | `--maas-text-disabled` |
| 状态文字 | `--maas-text-success` / `-warning` / `-danger` |
| 文字链接 | `--maas-text-link` |

几条硬规则：

- **按角色选颜色，不按"原来是什么灰"选**。同一角色在所有页面必须用同一个变量。
- **`--maas-text-note` 只给统计卡注释和侧边栏分组标题用**：它用 `color-mix` 从 tertiary 算出来（浅色模式混 12% 白，深色模式混 16% 底色），所以主题预设和深色模式会自动跟着变；白底上对比度约 4.6:1，仍可读。其他说明文字照旧用 tertiary。
- **页面里不要重新定义 `--maas-text-*`**：概览、我的用量以前在深色模式下把 tertiary 改成了 #b4b8bd，导致这两页的说明文字比别的页亮。已删除，检查脚本会把这种写法标成 `[override]`。
- **`--maas-text-disabled` 不能用在要读的文字上**：它在白底上对比度只有约 3:1，达不到小字的可读性标准（4.5:1）。页面副标题以前用的就是这个灰，已改成 tertiary。
- **不写 `#888`、`#999`、`#666`、`rgba(0,0,0,.45)`**：这些是 ant-design 默认风格的灰，不跟随深色模式和主题预设。
- **成功文字不用 `--maas-success`**：那是亮绿色，在白底上做文字太浅，文字用 `--maas-text-success`。

## 怎么写

```css
/* 好 */
.xxx-desc { color: var(--maas-text-tertiary); }
.xxx-stat-label { color: var(--maas-text-secondary); }
.xxx-error { color: var(--maas-text-danger); }

/* 不好 */
.xxx-desc { color: #888; }
.xxx-desc { color: var(--maas-muted, #8c8c8c); }   /* 旧变量名 + 兜底色 */
html.dark .xxx-desc { color: #94a3b8; }            /* 变量已经会切换，不需要 */
```

模板里的内联样式同理：`style="color: #999"` 改成 class，或至少改成 `style="color: var(--maas-text-tertiary)"`。

## 旧变量名

下面这些名字已经全部替换掉，`tokens.css` 里只留了兼容别名，新代码不要再用，检查脚本会标出来：

| 旧名 | 新名 |
|---|---|
| `--maas-ink` | `--maas-text` |
| `--maas-ink-strong` | `--maas-text-secondary` |
| `--maas-muted`、`--maas-ink-muted` | `--maas-text-tertiary` |
| `--maas-caption-text`、`--maas-ink-caption` | 可读文字用 `--maas-text-tertiary`，占位 / 禁用用 `--maas-text-disabled` |
| `--ui-text` / `--ui-text-strong` / `--ui-text-muted`（供应商页） | `--maas-text` / `-secondary` / `-tertiary` |

注意 `--maas-ink-strong` 名字里有 strong，实际是**次要**文字色，这也是以前各页用混的原因之一。

## 规范管什么、不管什么

**管**：控制台页面、组件、弹窗、抽屉里放在中性底色上的文字颜色（`color`、模板内联 `color`）。

**不管**（保持原样）：
- 背景、边框、填充、阴影的颜色
- 彩色底上的文字：主按钮、深色按钮、品牌色胶囊、头像字母、白字
- 自带浅色底的 Tag / 徽标 / 胶囊配色（琥珀、天蓝、玫红、青柠这类成对的文字色 + 底色）
- 品牌强调文字：选中态、品牌胶囊、高亮数字用的 `--maas-brand-text` / `--maas-brand-deep`
- 图表配置对象、代码块语法高亮
- 登录 / 注册等认证页、关于页、法律条款页、错误页、初始化页

## 常见坑

- **旧变量名不跟主题预设**：主题预设以前只覆盖 `--maas-text` 这一套，用 `--maas-ink-*` 的页面切换主题后颜色不变。现在统一成 `--maas-text-*` 就没这个问题了。
- **`html.dark` 里写死的灰**：深色模式的文字色已经由变量处理，页面里再写一遍 `html.dark .x { color: #94a3b8 }`，以后改变量值时这里不会跟着变。
- **ant-design 的默认颜色**：表格、表单标签、Tabs、Empty 等组件自带颜色。共享规则在 `global.css`，页面里不要再覆盖成别的灰。
- **ant-design 自带的标签和表头颜色**：表单标签默认是主文字色，表头默认是标题色。`global.css` 里用 `.app-content .ant-form-item .ant-form-item-label > label`（次要色）和 `.app-content .ant-table-wrapper .ant-table-thead > tr > th`（辅助色）统一压住。注意有的页面直接用 `a-form-item` 没包 `a-form`，所以选择器挂在 `.ant-form-item` 上。
- **ant-design 主题配置**：`App.vue` 的 `themeConfig` 里 `colorText*` 四个值要和 `tokens.css` 保持一致，否则输入框占位符、禁用项这些 ant 内部文字会和页面上的不一样（深色模式占位符之前就是 #b4b8bd，比辅助文字还亮）。
- **状态色写在 TS 里**：资源池的用量等级颜色在 `src/lib/resource-pool.ts`。`LEVEL_COLORS` 只给进度条和圆环填充用，数字文字用 `LEVEL_TEXT_COLORS`（指向状态文字变量）。其他页面在 TS 里给文字配色时也一样，文字用 `var(--maas-text-*)`。
- **兜底色**：`var(--maas-text-tertiary, #8c8c8c)` 里的兜底色没有意义还会误导，直接去掉。

## 检查脚本

### 1. 代码扫描：找出写死的文字颜色和旧变量名

```bash
uv run scripts/check_colors.py /path/to/maas-ui
uv run scripts/check_colors.py /path/to/maas-ui --path src/views/KeysView.vue
```

按类型列出：
- `[literal]` 样式里 `color:` 写死的色值
- `[inline]` 模板内联 `style` 里写死的颜色
- `[dark]` `html.dark` 规则里重复设置的中性灰
- `[legacy]` 旧变量名
- `[override]` 页面或组件里重新定义了 `--maas-text-*`

同一条规则里设置了背景色的（彩色底上的文字）、选择器里带 tag / badge / pill / chip / tone / tooltip 的配色会自动跳过。确实需要写死颜色的地方（比如始终是深色底的代码查看器），在规则里加一行注释说明原因，脚本就会跳过：

```css
.code-scroll { color: #d4d4d4; /* color-exempt: always-dark code viewer */ }
```
退出码 0 表示全部合规，1 表示还有。

### 2. 浏览器实测：看页面上实际渲染的文字颜色

在 http://localhost:3001 打开任意页面，把 `scripts/measure-colors.js` 的全部内容粘到浏览器开发者工具（Console）里回车，会打印两张表：

1. 页面上所有文字颜色及对应的变量名。不属于四档的灰色标 ✗，彩色文字（品牌、状态、Tag）只列出不标错
2. 角色检查：页面标题、副标题、卡片标题、表头、统计卡指标名和数值、表单字段名，每个角色应该只有一行 ✓

按钮、胶囊、气泡、渐变卡片这类彩色或深色底上的文字会自动跳过。不合规的文字会用洋红色虚线框出来，`window.__maasColorClear()` 清除。**浅色和深色模式各测一遍**。

## 协作流程

1. 发现某页颜色不对：先用 `measure-colors.js` 实测（浅色、深色各一次），把页面路径和角色检查表发给对方。
2. 按"每类模块用哪一档"确定角色，再选变量。拿不准用 secondary 还是 tertiary 时：是"这个值叫什么"（字段名、指标名）用 secondary，是"补充说明"（提示、时间、单位）用 tertiary。
3. 改页面自己的 scoped style；`global.css` 等共享样式改动前先确认影响到哪些页面。
4. 改完再实测一遍，并在 maas-ui 目录跑 `npx vue-tsc --noEmit` 和 `npx vitest run`。
5. 需要整体调深或调浅：只改 `tokens.css`（和主题预设）里的变量值，不要逐页改。
